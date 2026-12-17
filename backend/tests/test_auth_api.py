"""Pruebas de contrato HTTP para HU-001 (CP01, CP24 y cambio de institución)."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from educentral.api.deps import get_audit_service, get_auth_service
from educentral.config import Settings
from educentral.core.rate_limit import LoginRateLimiter
from educentral.core.security import hash_password
from educentral.domain.audit import AuditEventInput, AuditEventRecord, AuditFilters
from educentral.domain.auth import EffectiveGrant, InstitutionSummary
from educentral.main import create_app
from educentral.services.audit_service import AuditService
from educentral.services.auth_service import AuthService


@dataclass
class _FakeUser:
    id: UUID
    email: str
    full_name: str
    password_hash: str
    status: str = "active"


@dataclass
class _FakeSession:
    token_hash: bytes
    user_id: UUID
    active_institution_id: UUID | None
    csrf_hash: bytes
    created_at: datetime
    expires_at: datetime
    revoked_at: datetime | None = None


class _FakeDb:
    def commit(self) -> None:
        return None


class _InMemoryAuthRepository:
    """Repositorio en memoria para validar el contrato HTTP sin depender de DB externa."""

    def __init__(self) -> None:
        self.inst_a = InstitutionSummary(id=uuid4(), name="Colegio Demo Norte")
        self.inst_b = InstitutionSummary(id=uuid4(), name="Colegio Demo Sur")
        self.inst_c = InstitutionSummary(id=uuid4(), name="Colegio Ajeno")

        self.password = "EduCentral.Demo2026!"
        pw_hash = hash_password(self.password)

        self.active_user = _FakeUser(
            id=uuid4(),
            email="admin@demo.educentral.edu.co",
            full_name="Laura Demo",
            password_hash=pw_hash,
            status="active",
        )
        self.inactive_user = _FakeUser(
            id=uuid4(),
            email="inactivo@demo.educentral.edu.co",
            full_name="Sofía Inactiva",
            password_hash=pw_hash,
            status="inactive",
        )
        self.locked_user = _FakeUser(
            id=uuid4(),
            email="bloqueado@demo.educentral.edu.co",
            full_name="Mateo Bloqueado",
            password_hash=pw_hash,
            status="locked",
        )
        self.users = {u.id: u for u in (self.active_user, self.inactive_user, self.locked_user)}
        self.memberships: dict[UUID, list[InstitutionSummary]] = {
            self.active_user.id: [self.inst_a, self.inst_b],
            self.inactive_user.id: [self.inst_a],
            self.locked_user.id: [self.inst_a],
        }
        self.grants: dict[tuple[UUID, UUID], tuple[EffectiveGrant, ...]] = {
            (self.active_user.id, self.inst_a.id): (
                EffectiveGrant("institution.read", "institution"),
                EffectiveGrant("users.manage", "institution"),
            ),
            (self.active_user.id, self.inst_b.id): (
                EffectiveGrant("attendance.read", "assignment"),
            ),
        }
        self.sessions: dict[bytes, _FakeSession] = {}

    def get_user_by_email(self, email: str) -> _FakeUser | None:
        normalized = email.strip().lower()
        for user in self.users.values():
            if user.email.lower() == normalized:
                return user
        return None

    def get_user_by_id(self, user_id: UUID) -> _FakeUser | None:
        return self.users.get(user_id)

    def update_password_hash(self, user: _FakeUser, new_hash: str) -> None:
        user.password_hash = new_hash

    def list_active_institutions_for_user(self, user_id: UUID) -> tuple[InstitutionSummary, ...]:
        return tuple(self.memberships.get(user_id, ()))

    def get_active_membership(
        self,
        *,
        user_id: UUID,
        institution_id: UUID,
    ) -> InstitutionSummary | None:
        for inst in self.memberships.get(user_id, ()):
            if inst.id == institution_id:
                return inst
        return None

    def list_effective_grants(
        self,
        *,
        user_id: UUID,
        institution_id: UUID,
    ) -> tuple[EffectiveGrant, ...]:
        return self.grants.get((user_id, institution_id), ())

    def create_session(
        self,
        *,
        token_hash: bytes,
        user_id: UUID,
        active_institution_id: UUID | None,
        csrf_hash: bytes,
        created_at: datetime,
        expires_at: datetime,
    ) -> _FakeSession:
        row = _FakeSession(
            token_hash=token_hash,
            user_id=user_id,
            active_institution_id=active_institution_id,
            csrf_hash=csrf_hash,
            created_at=created_at,
            expires_at=expires_at,
        )
        self.sessions[token_hash] = row
        return row

    def get_session_by_token_hash(self, token_hash: bytes) -> _FakeSession | None:
        return self.sessions.get(token_hash)

    def revoke_session(self, session_row: _FakeSession, *, revoked_at: datetime) -> None:
        session_row.revoked_at = revoked_at


@pytest.fixture
def auth_env() -> tuple[TestClient, _InMemoryAuthRepository, Settings]:
    repo = _InMemoryAuthRepository()
    test_settings = Settings(
        app_env="test",
        session_secret="test-secret-key-for-hu001-contract-tests",
        cookie_secure=False,
        login_rate_limit_max_attempts=3,
        login_rate_limit_window_seconds=120,
    )
    limiter = LoginRateLimiter(
        max_attempts=test_settings.login_rate_limit_max_attempts,
        window_seconds=test_settings.login_rate_limit_window_seconds,
    )
    app = create_app(test_settings)

    def override_service() -> AuthService:
        service = AuthService(
            db=_FakeDb(),  # type: ignore[arg-type]
            settings=test_settings,
            rate_limiter=limiter,
        )
        service._repo = repo  # type: ignore[assignment]
        return service

    class _InMemoryAuditRepo:
        def __init__(self) -> None:
            self.events: list[AuditEventRecord] = []

        def append(self, entry: AuditEventInput, *, commit: bool = False) -> AuditEventRecord:
            record = AuditEventRecord(
                id=uuid4(),
                institution_id=entry.institution_id,
                actor_user_id=entry.actor_user_id,
                action=entry.action,
                entity_type=entry.entity_type,
                entity_id=entry.entity_id,
                result=entry.result,
                request_id=entry.request_id,
                metadata=entry.metadata,
                created_at=datetime.now(UTC),
            )
            self.events.append(record)
            return record

        def list_events(
            self,
            *,
            institution_id: UUID,
            filters: AuditFilters,
        ) -> tuple[tuple[AuditEventRecord, ...], int]:
            return (), 0

    audit_service = AuditService(db=None, repository=_InMemoryAuditRepo())
    app.dependency_overrides[get_auth_service] = override_service
    app.dependency_overrides[get_audit_service] = lambda: audit_service
    client = TestClient(app)
    return client, repo, test_settings


def _get_preauth_csrf(client: TestClient) -> str:
    resp = client.get("/api/v1/auth/csrf")
    assert resp.status_code == 200
    token = resp.json()["csrf_token"]
    assert isinstance(token, str) and len(token) >= 32
    return token


def test_cp01_valid_login_me_and_logout(
    auth_env: tuple[TestClient, _InMemoryAuthRepository, Settings],
) -> None:
    client, repo, cfg = auth_env
    csrf = _get_preauth_csrf(client)

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "ADMIN@demo.educentral.edu.co", "password": repo.password},
        headers={"X-CSRF-Token": csrf},
    )
    assert login_resp.status_code == 200
    body = login_resp.json()
    assert body["user_id"] == str(repo.active_user.id)
    assert body["active_institution_id"] == str(repo.inst_a.id)
    assert body["permission_codes"] == ["institution.read", "users.manage"]
    assert len(body["csrf_token"]) >= 32

    set_cookie_headers = login_resp.headers.get_list("set-cookie")
    session_cookie_header = next(
        h for h in set_cookie_headers if f"{cfg.session_cookie_name}=" in h
    )
    assert "HttpOnly" in session_cookie_header
    assert "SameSite=lax" in session_cookie_header.lower().replace("samesite", "SameSite")
    assert "Path=/" in session_cookie_header

    me_resp = client.get("/api/v1/auth/me")
    assert me_resp.status_code == 200
    assert me_resp.json()["user_id"] == str(repo.active_user.id)
    session_csrf = me_resp.json()["csrf_token"]

    logout_resp = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": session_csrf})
    assert logout_resp.status_code == 204

    after_logout = client.get("/api/v1/auth/me")
    assert after_logout.status_code == 401
    assert after_logout.json()["code"] == "AUTH_REQUIRED"
    assert after_logout.json()["request_id"]


def test_cp01_invalid_credentials_and_inactive_accounts_return_generic_error(
    auth_env: tuple[TestClient, _InMemoryAuthRepository, Settings],
) -> None:
    client, repo, _ = auth_env
    csrf = _get_preauth_csrf(client)

    cases = [
        ("admin@demo.educentral.edu.co", "clave-incorrecta"),
        ("noexiste@demo.educentral.edu.co", repo.password),
        ("inactivo@demo.educentral.edu.co", repo.password),
        ("bloqueado@demo.educentral.edu.co", repo.password),
    ]
    for email, password in cases:
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
            headers={"X-CSRF-Token": csrf},
        )
        assert resp.status_code == 401
        payload = resp.json()
        assert payload["code"] == "AUTH_INVALID"
        assert payload["message"] == "Las credenciales no son válidas."
        assert payload["details"] == {}
        assert payload["request_id"].startswith("req_")


def test_cp24_csrf_required_on_login_and_logout(
    auth_env: tuple[TestClient, _InMemoryAuthRepository, Settings],
) -> None:
    client, repo, _ = auth_env

    # Login sin cookie preauth ni header CSRF -> 403 CSRF_INVALID
    no_csrf = client.post(
        "/api/v1/auth/login",
        json={"email": repo.active_user.email, "password": repo.password},
    )
    assert no_csrf.status_code == 403
    assert no_csrf.json()["code"] == "CSRF_INVALID"

    # Login válido para probar logout sin CSRF
    csrf = _get_preauth_csrf(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": repo.active_user.email, "password": repo.password},
        headers={"X-CSRF-Token": csrf},
    )
    assert login_resp.status_code == 200

    bad_logout = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": "x" * 40})
    assert bad_logout.status_code == 403
    assert bad_logout.json()["code"] == "CSRF_INVALID"


def test_cp24_expired_session_rejected(
    auth_env: tuple[TestClient, _InMemoryAuthRepository, Settings],
) -> None:
    client, repo, _ = auth_env
    csrf = _get_preauth_csrf(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": repo.active_user.email, "password": repo.password},
        headers={"X-CSRF-Token": csrf},
    )
    assert login_resp.status_code == 200

    # Forzar expiración en el repositorio
    for row in repo.sessions.values():
        row.expires_at = datetime.now(UTC) - timedelta(seconds=10)

    me_resp = client.get("/api/v1/auth/me")
    assert me_resp.status_code == 401
    assert me_resp.json()["code"] == "AUTH_REQUIRED"


def test_cp24_login_rate_limit_returns_429_and_retry_after(
    auth_env: tuple[TestClient, _InMemoryAuthRepository, Settings],
) -> None:
    client, repo, _ = auth_env
    csrf = _get_preauth_csrf(client)

    for _ in range(3):
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": repo.active_user.email, "password": "wrong"},
            headers={"X-CSRF-Token": csrf},
        )
        assert resp.status_code == 401

    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": repo.active_user.email, "password": repo.password},
        headers={"X-CSRF-Token": csrf},
    )
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "RATE_LIMITED"
    assert int(blocked.headers["Retry-After"]) >= 1


def test_switch_institution_rotates_session_and_blocks_foreign_institution(
    auth_env: tuple[TestClient, _InMemoryAuthRepository, Settings],
) -> None:
    client, repo, cfg = auth_env
    csrf = _get_preauth_csrf(client)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": repo.active_user.email, "password": repo.password},
        headers={"X-CSRF-Token": csrf},
    )
    assert login_resp.status_code == 200
    old_cookie = client.cookies.get(cfg.session_cookie_name)
    old_csrf = login_resp.json()["csrf_token"]

    # Institución ajena -> 404 NOT_FOUND
    foreign = client.post(
        "/api/v1/auth/switch-institution",
        json={"institution_id": str(repo.inst_c.id)},
        headers={"X-CSRF-Token": old_csrf},
    )
    assert foreign.status_code == 404
    assert foreign.json()["code"] == "NOT_FOUND"

    # Cambio válido -> 200, rota sesión y CSRF
    switched = client.post(
        "/api/v1/auth/switch-institution",
        json={"institution_id": str(repo.inst_b.id)},
        headers={"X-CSRF-Token": old_csrf},
    )
    assert switched.status_code == 200
    assert switched.json()["active_institution_id"] == str(repo.inst_b.id)
    assert switched.json()["permission_codes"] == ["attendance.read"]
    assert switched.json()["csrf_token"] != old_csrf
    assert client.cookies.get(cfg.session_cookie_name) != old_cookie
