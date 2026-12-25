"""CP02 with synthetic API data. Requires Playwright, Chrome and a running Vite."""
from os import getenv
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

base = getenv("EDU_URL", "http://127.0.0.1:5173")
institution, actor, member_id = (str(uuid4()) for _ in range(3))
permissions = [
    dict(code=code, description=name, delegable=delegable)
    for code, name, delegable in [
        ("attendance.read", "Consultar registros de asistencia", True),
        ("attendance.write", "Registrar asistencia de clase", True),
        ("institution.read", "Consultar datos de la institución", True),
        ("roles.manage", "Gestionar roles y permisos", False),
        ("users.manage", "Gestionar usuarios", False),
    ]
]
grants = [dict(permission_code=p["code"], scope="institution") for p in permissions]
roles = [
    dict(id=str(uuid4()), is_system=True, status="active", name="Administrador", grants=grants),
    dict(id=str(uuid4()), is_system=True, status="active", name="Docente", grants=grants[:2]),
]
member = dict(id=member_id, user_id=str(uuid4()), status="active", full_name="Laura Vega",
              email="laura@example.org", role_ids=[roles[1]["id"]])
token = "a"*32
writes = []


def intercept(route):
    request = route.request
    path = request.url.split("/api/v1/")[-1].split("?")[0]
    if request.method != "GET":
        assert request.headers.get("x-csrf-token") == token
        writes.append((request.method, path))
    if path == "auth/me":
        return route.fulfill(json=dict(user_id=actor, full_name="Ana Pérez",
            active_institution_id=institution, institutions=[dict(id=institution, name="Colegio Demo Norte")],
            effective_grants=grants, csrf_token=token))
    if path == "permissions":
        return route.fulfill(json=permissions)
    if path == "roles":
        if request.method == "GET":
            return route.fulfill(json=roles)
        roles.append(dict(id=str(uuid4()), is_system=False, status="active", **request.post_data_json))
        return route.fulfill(status=201, json=roles[-1])
    if path == "users":
        return route.fulfill(json=dict(items=[member], total=1, limit=50, offset=0))
    if path == f"users/{member_id}":
        return route.fulfill(json=member)
    if path == f"users/{member_id}/roles":
        member.update(request.post_data_json)
        return route.fulfill(json=member)
    if path == 'roles/'+roles[-1]['id']:
        roles[-1].update(request.post_data_json)
        return route.fulfill(json=roles[-1])
    if path == 'roles/'+roles[-1]['id']+'/deactivate':
        roles[-1]["status"] = "inactive"
        return route.fulfill(json=roles[-1])
    route.abort()


def capture(page, name):
    for width in (1440, 1024, 768, 375):
        page.set_viewport_size(dict(width=width, height=900))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, width)
        if directory := getenv("EDU_SHOTS"):
            page.screenshot(path=Path(directory)/f"{name}-{width}.png", full_page=True)


with sync_playwright() as p:
    chrome = getenv("EDU_CHROME")
    browser = (
        p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch(channel="chrome")
    )
    page = browser.new_page()
    page.set_default_timeout(4000)
    page.route("**/api/v1/**", intercept)
    page.goto(base+"/admin/roles")
    expect(page.get_by_text("Docente", exact=True)).to_be_visible()
    page.get_by_role("link", name="Crear rol").click()
    page.get_by_label("Nombre del rol").fill("Consulta académica")
    page.get_by_role("checkbox", name="Consultar registros de asistencia · Grupo").check()
    capture(page, "matriz")
    page.get_by_role("button", name="Crear rol").click()
    expect(page.get_by_text("Consulta académica", exact=True)).to_be_visible()
    expect(page.get_by_text("Rol creado", exact=False)).to_be_visible()
    assert roles[-1]["grants"] == [dict(permission_code="attendance.read", scope="group")]
    capture(page, "roles")
    page.get_by_role("link", name="Editar").click()
    page.get_by_label("Nombre del rol").fill("Consulta de asistencia")
    page.get_by_role("button", name="Guardar cambios").click()
    expect(page.get_by_text("Consulta de asistencia", exact=True)).to_be_visible()
    page.get_by_text("Gestionar roles de usuarios", exact=False).click()
    page.get_by_role("button", name="Laura Vega", exact=False).click()
    page.get_by_role("checkbox", name="Consulta de asistencia").check()
    page.get_by_role("button", name="Guardar roles").click()
    expect(page.get_by_text("Roles actualizados.")).to_be_visible()
    assert member["role_ids"] == [roles[1]["id"], roles[-1]["id"]]
    page.goto(base+"/admin/roles")
    deactivate = page.get_by_role("button", name="Desactivar", exact=True)
    deactivate.click()
    page.keyboard.press("Escape")
    expect(deactivate).to_be_focused()
    deactivate.click()
    page.get_by_role("button", name="Desactivar rol").click()
    expect(page.locator(".badge.inactive")).to_be_visible()
    expect(deactivate).to_have_count(0)
    assert writes == [("POST","roles"),("PUT","roles/"+roles[-1]["id"]),
                      ("PUT",f"users/{member_id}/roles"),("POST","roles/"+roles[-1]["id"]+"/deactivate")]
    browser.close()
    print("CP02 simulado OK")
