"""Run with Playwright for Python, Chrome and Vite. All API calls are intercepted."""
from pathlib import Path
from uuid import uuid4
import os
from playwright.sync_api import sync_playwright, expect

base = os.environ.get("EDU_URL", "http://127.0.0.1:5173")
session, user, institution = [str(uuid4()) for _ in range(3)]
url = f"{base}/docente/sesiones/{session}/asistencia/revision"
rows = [
    dict(enrollment_id=str(uuid4()), student_name=name, status=status, note=None)
    for name, status in zip(
        ["Camila Torres", "Daniel Ruiz", "Sara López", "Juan Pérez", "Ana García"],
        [None, "late", "present", "absent", "justified"],
    )
]
grants = ["attendance.read", "attendance.confirm", "attendance.correct", "sessions.read", "audit.read"]
state = dict(version=1, status="scheduled")
sent = []
keys = []
timestamp = "2026-12-14T12:00:00Z"


def intercept(route):
    request = route.request
    endpoint = request.url.split("?")[0].split("/")[-1]
    if endpoint == "me":
        return route.fulfill(json=dict(
            user_id=user, full_name="Laura Vega", active_institution_id=institution,
            institutions=[dict(id=institution, name="Colegio")], csrf_token="z"*32,
            effective_grants=[dict(permission_code=g, scope="institution") for g in grants],
        ))
    if endpoint == "attendance":
        return route.fulfill(json=dict(session_id=session, items=rows, total=len(rows), limit=100, offset=0, **state))
    if endpoint == session:
        return route.fulfill(json=dict(id=session, session_date="2026-12-14", block=2,
                                       confirmed_at=timestamp if sent else None, **state))
    if endpoint in ("confirm", "corrections"):
        assert request.method == "POST"
        assert request.headers["idempotency-key"] and request.headers["x-csrf-token"] == "z"*32
        body = request.post_data_json
        assert body["expected_version"] == state["version"]
        if endpoint == "confirm":
            keys.append(request.headers["idempotency-key"])
            if len(keys) == 1:
                state["version"] += 1
                return route.fulfill(status=409, json=dict(code="VERSION_CONFLICT"))
            if len(keys) == 2:
                return route.abort()
        if endpoint == "corrections":
            assert body["reason"] == "Error al pasar lista"
            assert body["records"][0]["enrollment_id"] == rows[1]["enrollment_id"]
            rows[1]["status"] = body["records"][0]["status"]
        sent.append(endpoint)
        state.update(version=state["version"]+1, status="completed")
        return route.fulfill(json=dict(session_id=session, confirmed_at=timestamp, affected_count=1, **state))
    if endpoint == "audit-events":
        assert f"entity_id={session}" in request.url
        event = dict(id=str(uuid4()), actor_user_id=user, entity_id=session, created_at=timestamp,
                     action="attendance.correct", result="success")
        return route.fulfill(json=dict(items=[event], total=1, limit=100, offset=0))
    route.abort()


def capture(page, name):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if directory := os.environ.get("EDU_SHOTS"):
        page.screenshot(path=Path(directory)/f"{name}.png", full_page=name != 'correction')


with sync_playwright() as p:
    chrome = os.getenv("EDU_CHROME")
    browser = (
        p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch(channel="chrome")
    )
    tab = browser.new_page()
    tab.route("**/api/v1/**", intercept)
    tab.goto(url)
    confirm = tab.get_by_role("button", name="Confirmar asistencia").first
    expect(confirm).to_be_disabled()
    expect(tab.get_by_text("Falta marcar", exact=False)).to_be_visible()
    rows[0]["status"] = "present"
    tab.reload()
    expect(confirm).to_be_enabled()
    for width in (1440, 1024, 768, 375):
        tab.set_viewport_size(dict(width=width, height=850))
        capture(tab, str(width))
    confirm.click()
    dialog = tab.get_by_role("dialog")
    dialog.get_by_text("Confirmar asistencia").last.click()
    expect(tab.get_by_text("La sesión cambió", exact=False)).to_be_visible()
    expect(confirm).to_be_enabled()
    confirm.click()
    submit = dialog.get_by_role("button", name="Confirmar asistencia")
    submit.click()
    expect(dialog.get_by_role("alert")).to_be_visible()
    submit.click()
    edit = tab.get_by_role("button", name="Corregir asistencia de Daniel Ruiz")
    expect(edit).to_be_enabled()
    edit.click()
    tab.keyboard.press("Escape")
    expect(edit).to_be_focused()
    edit.click()
    tab.get_by_label("Nuevo estado").select_option("present")
    reason = tab.get_by_label("Motivo de la corrección")
    reason.fill("   ")
    dialog.get_by_text("Guardar corrección").click()
    expect(reason).to_be_focused()
    reason.fill("Error al pasar lista")
    capture(tab, "correction")
    dialog.get_by_text("Guardar corrección").click()
    expect(tab.get_by_text("Corrección guardada.")).to_be_visible()
    expect(tab.get_by_role("listitem").filter(has_text="Daniel Ruiz")).to_contain_text("Presente")
    tab.get_by_text("Ver historial").click()
    expect(tab.get_by_text("attendance.correct", exact=False)).to_be_visible()
    assert keys[0] != keys[1] == keys[2]
    assert sent == ["confirm", "corrections"]
    grants.remove("attendance.correct")
    grants.remove("audit.read")
    tab.reload()
    expect(tab.get_by_role("heading", name="Asistencia confirmada")).to_be_visible()
    expect(tab.get_by_text("Corregir")).to_have_count(0)
    expect(tab.get_by_text("Ver historial")).to_have_count(0)
    expect(confirm).to_have_count(0)
    browser.close()
    print("CP08, CP09, CP10 (mock) OK")
