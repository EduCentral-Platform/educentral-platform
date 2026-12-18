"""EDU-65. Run from the backend environment against a fresh local edu65_test database."""

import os
from uuid import uuid4

from educentral.database import SessionLocal, set_tenant_context
from educentral.db import seed
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import text

base = "http://127.0.0.1:5173"
api = base + "/api/v1"
north, south = seed.INSTITUTION_NORTE_ID, seed.INSTITUTION_SUR_ID
password = os.environ["SEED_DEMO_PASSWORD"]
suffix = "@demo.educentral.edu.co"
events = {}


def prepare():
    if os.environ.get("APP_ENV") != "test":
        raise RuntimeError("Requires APP_ENV=test")
    with SessionLocal() as db:
        url = db.get_bind().url
        if url.host != "127.0.0.1" or url.database != "edu65_test":
            raise RuntimeError("Requires disposable local edu65_test")
        if db.scalar(
            text("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname=current_user")
        ):
            raise RuntimeError("Use an unprivileged database role")
        if db.scalar(text("SELECT count(*) FROM users")):
            raise RuntimeError("Requires a fresh migrated database")
        seed.DEMO_ACCOUNTS += (
            seed.SeedAccount(
                "admin.sur" + suffix,
                "Admin Sur",
                "active",
                ((south, "active", "admin"),),
            ),
            seed.SeedAccount(
                "docente.norte" + suffix,
                "Docente Norte",
                "active",
                ((north, "active", "teacher"),),
            ),
        )
        seed.seed_identity_demo(db)


def call(page, method, path, status=200, data=None, action=None, csrf=True):
    rid = str(uuid4())
    headers = {"X-Request-Id": rid}
    if csrf and method != "GET":
        headers["X-CSRF-Token"] = page.request.get(api + "/auth/me").json()["csrf_token"]
    response = page.request.fetch(api + path, method=method, headers=headers, data=data)
    assert response.status == status, (method, path, status, response.status)
    if action:
        events[rid] = (action, "success" if status < 400 else "denied")
    if status >= 400:
        assert all(
            s not in response.text() for s in (suffix, password, "QA65-", "csrf_token", "Traceback")
        )
    return response.json() if response.body() else None


def login(browser, name, allowed):
    page = browser.new_page()
    page.goto(base + "/login")
    page.locator("[name=email]").fill(name + suffix)
    page.locator("[name=password]").fill(password)
    with page.expect_response(api + "/auth/login") as login_response:
        page.locator("button[type=submit]").click()
    assert login_response.value.status == 200
    events[login_response.value.headers["x-request-id"]] = ("auth.login", "success")
    page.wait_for_url(base + "/")
    check_panel(page, allowed)
    return page


def check_panel(page, allowed):
    expect(page.get_by_text("Cerrar sesión", exact=True)).to_be_visible()
    assert ("roles.manage" in call(page, "GET", "/auth/me")["permission_codes"]) == allowed
    expect(page.get_by_text("Cargar roles", exact=True)).to_have_count(int(allowed))


def run(browser):
    anon = browser.new_page()
    for path in ("/roles", "/audit-events"):
        call(anon, "GET", path, 401)
    anon.close()
    a = login(browser, "admin.norte", True)
    b = login(browser, "admin.sur", True)
    teacher = login(browser, "docente.multi", False)
    limited = login(browser, "docente.norte", False)
    limited.goto(base + "/admin/usuarios")
    expect(
        limited.get_by_text("No tienes permiso para gestionar usuarios en esta institución.")
    ).to_be_visible()
    check_panel(limited, False)
    for path in ("/roles", "/permissions", "/audit-events"):
        call(limited, "GET", path, 403)
    student = {
        "external_id": str(uuid4()),
        "first_name": "Ana",
        "last_name": "Demo",
        "status": "active",
    }
    record = call(b, "POST", "/students", 201, student)
    path = "/students/" + record["id"]
    original = call(b, "GET", path)
    assert record["id"] not in str(call(a, "GET", "/students"))
    for method in ("GET", "DELETE"):
        error = call(a, method, path, 404)
        assert all(
            value not in str(error) for value in (record["id"], student["external_id"], "Ana")
        )
    assert call(b, "GET", path) == original
    print("OK CP06 estudiante ajeno", flush=True)
    switch = "/auth/switch-institution"
    call(
        limited,
        "POST",
        switch,
        404,
        {"institution_id": str(south)},
        "auth.switch_institution",
    )
    assert call(limited, "GET", "/auth/me")["active_institution_id"] == str(north)
    limited.close()
    print("OK 401, 403, URL y cambio denegado", flush=True)
    with SessionLocal() as db:
        set_tenant_context(db, north)
        assert (
            db.execute(
                text("""
            INSERT INTO role_permissions (institution_id,role_id,permission_code,scope)
            SELECT institution_id,id,'audit.read','own' FROM roles
            WHERE institution_id=:id AND system_code='teacher'
        """),
                {"id": north},
            ).rowcount
            == 1
        )
        db.commit()
    for target in (south, north):
        call(
            teacher,
            "POST",
            switch,
            200,
            {"institution_id": str(target)},
            "auth.switch_institution",
        )
        teacher.reload()
        check_panel(teacher, False)
        assert call(teacher, "GET", "/auth/me")["active_institution_id"] == str(target)
        call(teacher, "GET", "/roles", 403)
        if target == south:
            call(teacher, "GET", "/audit-events", 403)
        else:
            profile = call(teacher, "GET", "/auth/me")
            own = call(teacher, "GET", "/audit-events")
            assert own["items"] and own["total"] == len(own["items"])
            assert all(row["actor_user_id"] == profile["user_id"] for row in own["items"])
    teacher.close()
    for owner, other in ((a, b), (b, a)):
        data = {
            "name": "QA65-" + uuid4().hex[:8],
            "grants": [{"permission_code": "institution.read", "scope": "institution"}],
        }
        call(owner, "POST", "/roles", 403, data, csrf=False)
        role = call(owner, "POST", "/roles", 201, data, "role.create")
        rid = role["id"]
        path = "/roles/" + rid
        owner.get_by_text("Cargar roles", exact=True).click()
        expect(owner.get_by_text(data["name"])).to_be_visible()
        assert rid not in str(call(other, "GET", "/roles"))
        data["name"] += "-edit"
        call(other, "PUT", path, 404, data)
        call(other, "POST", path + "/deactivate", 404)
        assert role in call(owner, "GET", "/roles")
        call(owner, "PUT", path, 200, data, "role.update")
        call(owner, "POST", path + "/deactivate", 200, action="role.deactivate")
        query = "/audit-events?entity_id=" + rid
        hidden = call(other, "GET", query)
        assert hidden["items"] == [] and hidden["total"] == 0
        visible = call(owner, "GET", query)
        assert visible["total"] == 3 and "metadata" not in str(visible)
    print("OK aislamiento bidireccional, CSRF y auditoría", flush=True)
    with SessionLocal() as db:
        set_tenant_context(db, north)
        assert (
            db.execute(
                text(
                    "DELETE FROM role_permissions WHERE institution_id=:id "
                    "AND permission_code='roles.manage'"
                ),
                {"id": north},
            ).rowcount
            == 1
        )
        db.commit()
    call(a, "GET", "/roles", 403)
    a.reload()
    check_panel(a, False)
    call(b, "GET", "/roles")
    call(b, "POST", "/auth/logout", 204, action="auth.logout")
    call(b, "GET", "/auth/me", 401)
    for inst in (north, south):
        with SessionLocal() as db:
            set_tenant_context(db, inst)
            for row in db.execute(text("SELECT * FROM audit_log")).mappings():
                assert row["institution_id"] == inst
                assert all(
                    x not in str(row)
                    for x in (password, suffix, "csrf_token", "educentral_session")
                )
                if row["request_id"] in events:
                    assert row["actor_user_id"] and row["created_at"]
                    assert events.pop(row["request_id"]) == (
                        row["action"],
                        row["result"],
                    )
    assert not events, list(events.values())
    print("OK revocación, logout y correlación")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    prepare()
    with sync_playwright() as pw:
        run(pw.chromium.launch())
