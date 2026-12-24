"""Run python frontend/e2e/interface.py login|catalog|grades against local EDU_URL.

Serve the selected feature branch with Vite. All API traffic is synthetic.
EDU_CHROME optionally points to a Chromium executable.
"""

from argparse import ArgumentParser
from os import getenv
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright


def exercise(browser, base, flow, width):
    actor, first, second, item = (str(uuid4()) for _ in range(4))
    token = uuid4().hex
    grants = {
        "login": ["users.manage"],
        "catalog": ["catalog.read", "catalog.manage"],
        "grades": ["grades.read", "grades.write", "grading.read", "catalog.read"],
    }
    paths = {
        "login": "/login",
        "catalog": "/admin/configuracion-academica",
        "grades": "/docente/notas",
    }
    page = browser.new_page(viewport={"width": width, "height": 850}, service_workers="block")
    page.set_default_timeout(8000)
    failures, writes = [], []
    page.on("pageerror", lambda error: failures.append(str(error)))
    institution = first
    signed_in = flow != "login"
    value = None

    def intercept(route):
        nonlocal signed_in, value
        request = route.request
        url = urlsplit(request.url)
        if not request.url.startswith(base + "/"):
            return route.abort()
        if not url.path.startswith("/api/"):
            return route.continue_()
        path = url.path.removeprefix("/api/v1/")
        profile = {
            "user_id": actor,
            "active_institution_id": institution,
            "full_name": "Demo",
            "institutions": [{"id": first, "name": "Demo A"}, {"id": second, "name": "Demo B"}],
            "csrf_token": token,
            "effective_grants": [
                {"permission_code": code, "scope": "institution"}
                for code in grants[flow]
                if institution == first
            ],
        }
        if request.method != "GET":
            if request.headers.get("x-csrf-token") != token:
                failures.append("CSRF")
            writes.append(path)
        if path == "auth/csrf":
            return route.fulfill(json={"csrf_token": token})
        if path == "auth/login":
            if len(writes) == 1:
                return route.fulfill(status=401, json={"code": "INVALID_CREDENTIALS"})
            signed_in = True
            return route.fulfill(json=profile)
        if path == "auth/me":
            return route.fulfill(
                status=200 if signed_in else 401, json=profile if signed_in else {}
            )
        if institution != first or "institution_id" in url.query:
            failures.append(path)
            return route.fulfill(status=403, json={})
        row = {"id": item, "name": "Grupo de prueba", "status": "active"}
        if path == "users":
            row.update(user_id=actor, full_name="Cuenta A", email="a@example.invalid", role_ids=[])
        elif path == "grade-levels":
            row.update(order_index=1)
        elif path == "grading-schemes":
            row.update(
                period_id=first,
                assignment_id=actor,
                scale={"min_value": "0", "max_value": "5"},
                components=[{"id": second, "name": "Taller", "required": True}],
            )
        elif path == f"periods/{first}":
            return route.fulfill(json={"status": "open"})
        elif path == f"grading-schemes/{item}/grades":
            if request.method == "PUT":
                record = {"component_id": second, "enrollment_id": actor, "value": "0"}
                if request.post_data_json != {"expected_version": 1, "records": [record]}:
                    failures.append("grade payload")
                value = "0"
                return route.fulfill(json={"scheme_id": item, "version": 2, "affected_count": 1})
            row = {"component_id": second, "enrollment_id": actor, "value": value}
        else:
            failures.append(path)
            return route.fulfill(status=404, json={})
        return route.fulfill(
            json={
                "items": [row],
                "limit": 50,
                "offset": 0,
                "total": 1,
                "scheme_id": item,
                "version": 1 if value is None else 2,
            }
        )

    page.route("**/*", intercept)
    page.goto(base + paths[flow])

    def capture():
        if folder := getenv("EDU_SHOTS"):
            page.screenshot(path=Path(folder) / f"{flow}-{width}.png", full_page=True)

    if flow == "login":
        expect(page.get_by_label("Correo institucional")).to_be_visible()
        capture()
        page.get_by_label("Correo institucional").fill("a@example.invalid")
        page.get_by_label("Contraseña", exact=True).fill(uuid4().hex)
        submit = page.locator('button[type="submit"]')
        submit.click()
        expect(page.get_by_text("Datos incorrectos.", exact=False)).to_be_visible()
        submit.click()
        expect(page.get_by_text("Cuenta A", exact=True)).to_be_visible()
        assert len(writes) == 2
    elif flow == "catalog":
        expect(page.get_by_text("Grupo de prueba", exact=True)).to_be_visible()
        capture()
        page.get_by_text("+ Crear").click()
        page.get_by_text("Guardar").click()
        expect(page.get_by_text("Escribe un nombre.")).to_be_visible()
        assert not writes
    else:
        page.locator("select").select_option(item)
        grade = page.get_by_placeholder("Faltante")
        expect(grade).to_have_value("")
        grade.fill("6")
        save = page.get_by_text("Guardar notas")
        save.click()
        expect(page.get_by_role("alert")).to_be_visible()
        assert not writes
        grade.fill("0")
        save.click()
        expect(page.get_by_text("Notas guardadas: 1")).to_be_visible()
        assert len(writes) == 1
        capture()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    institution = second
    page.reload()
    denied = "Sin acceso a los catálogos" if flow == "catalog" else "Acceso restringido"
    expect(page.get_by_text(denied, exact=False)).to_be_visible()
    expect(page.get_by_text("Cuenta A", exact=True)).to_have_count(0)
    assert not failures, failures
    page.close()


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("flow", choices=["login", "catalog", "grades"])
    flow = parser.parse_args().flow
    base = getenv("EDU_URL", "http://127.0.0.1:5173").rstrip("/")
    if urlsplit(base).hostname not in {"localhost", "127.0.0.1"}:
        raise SystemExit("Solo se admite Vite local")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=getenv("EDU_CHROME"))
        for width in (360, 1280):
            exercise(browser, base, flow, width)
            print(flow, width, "OK")
        browser.close()
