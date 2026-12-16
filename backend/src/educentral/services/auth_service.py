"""Servicio de aplicación para autenticación, sesión opaca, CSRF y cambio de institución."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from educentral.config import Settings
from educentral.core.errors import AppError
from educentral.core.rate_limit import LoginRateLimiter
from educentral.core.security import (
    constant_time_equals,
    derive_preauth_csrf_token,
    derive_session_csrf_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    needs_password_rehash,
    verify_dummy_password,
    verify_password,
)
from educentral.domain.auth import (
    IssuedPreauthCsrf,
    IssuedSession,
    SessionProfile,
    extract_unique_permission_codes,
    is_account_active,
    is_session_live,
    select_initial_institution_id,
)
from educentral.models import AuthSession, User
from educentral.repositories.auth_repository import AuthRepository


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _auth_invalid_error() -> AppError:
    return AppError(
        status_code=401,
        code="AUTH_INVALID",
        message="Las credenciales no son válidas.",
    )


def _auth_required_error() -> AppError:
    return AppError(
        status_code=401,
        code="AUTH_REQUIRED",
        message="Se requiere una sesión válida.",
    )


def _csrf_invalid_error() -> AppError:
    return AppError(
        status_code=403,
        code="CSRF_INVALID",
        message="La validación CSRF falló.",
    )


class AuthService:
    """Orquesta el ciclo de vida completo de sesiones opacas y validación CSRF."""

    def __init__(
        self,
        *,
        db: Session,
        settings: Settings,
        rate_limiter: LoginRateLimiter,
    ) -> None:
        self._db = db
        self._repo = AuthRepository(db)
        self._settings = settings
        self._rate_limiter = rate_limiter

    def _build_profile(
        self,
        *,
        user: User,
        active_institution_id: UUID | None,
        csrf_token: str,
    ) -> SessionProfile:
        institutions = self._repo.list_active_institutions_for_user(user.id)
        if active_institution_id is not None:
            grants = self._repo.list_effective_grants(
                user_id=user.id,
                institution_id=active_institution_id,
            )
        else:
            grants = ()

        return SessionProfile(
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
            active_institution_id=active_institution_id,
            institutions=institutions,
            permission_codes=extract_unique_permission_codes(grants),
            csrf_token=csrf_token,
            effective_grants=grants,
        )

    def _resolve_live_session(self, session_token: str | None) -> tuple[AuthSession, User]:
        if not session_token:
            raise _auth_required_error()

        session_row = self._repo.get_session_by_token_hash(hash_token(session_token))
        now = _utc_now()
        if session_row is None or not is_session_live(
            expires_at=session_row.expires_at,
            revoked_at=session_row.revoked_at,
            now=now,
        ):
            raise _auth_required_error()

        user = self._repo.get_user_by_id(session_row.user_id)
        if user is None or not is_account_active(user.status):
            self._repo.revoke_session(session_row, revoked_at=now)
            self._db.commit()
            raise _auth_required_error()

        if session_row.active_institution_id is not None:
            membership = self._repo.get_active_membership(
                user_id=user.id,
                institution_id=session_row.active_institution_id,
            )
            if membership is None:
                self._repo.revoke_session(session_row, revoked_at=now)
                self._db.commit()
                raise _auth_required_error()

        return session_row, user

    def _validate_session_csrf(self, session_row: AuthSession, csrf_header: str | None) -> None:
        if not csrf_header or len(csrf_header) < 32:
            raise _csrf_invalid_error()
        provided_hash = hash_token(csrf_header)
        if not constant_time_equals(provided_hash, session_row.csrf_hash):
            raise _csrf_invalid_error()

    def _validate_preauth_csrf(
        self,
        *,
        preauth_cookie: str | None,
        csrf_header: str | None,
    ) -> None:
        if not preauth_cookie or not csrf_header or len(csrf_header) < 32:
            raise _csrf_invalid_error()
        expected = derive_preauth_csrf_token(
            preauth_cookie,
            self._settings.effective_session_secret,
        )
        if not constant_time_equals(csrf_header, expected):
            raise _csrf_invalid_error()

    def issue_csrf(self, *, session_token: str | None) -> IssuedPreauthCsrf:
        """Devuelve el token CSRF de sesión activa o emite cookie pre-auth + token."""

        secret = self._settings.effective_session_secret
        if session_token:
            session_row = self._repo.get_session_by_token_hash(hash_token(session_token))
            now = _utc_now()
            if session_row is not None and is_session_live(
                expires_at=session_row.expires_at,
                revoked_at=session_row.revoked_at,
                now=now,
            ):
                user = self._repo.get_user_by_id(session_row.user_id)
                if user is not None and is_account_active(user.status):
                    csrf_token = derive_session_csrf_token(session_row.token_hash, secret)
                    if constant_time_equals(hash_token(csrf_token), session_row.csrf_hash):
                        return IssuedPreauthCsrf(csrf_token=csrf_token, preauth_cookie=None)

        preauth_cookie = generate_opaque_token()
        csrf_token = derive_preauth_csrf_token(preauth_cookie, secret)
        return IssuedPreauthCsrf(csrf_token=csrf_token, preauth_cookie=preauth_cookie)

    def login(
        self,
        *,
        email: str,
        password: str,
        csrf_header: str | None,
        preauth_cookie: str | None,
        client_ip: str,
    ) -> IssuedSession:
        """Autentica con Argon2id, valida estado de cuenta y emite sesión opaca."""

        self._validate_preauth_csrf(preauth_cookie=preauth_cookie, csrf_header=csrf_header)

        retry_after = self._rate_limiter.check(client_ip, email)
        if retry_after is not None:
            raise AppError(
                status_code=429,
                code="RATE_LIMITED",
                message="Intenta nuevamente más tarde.",
                headers={"Retry-After": str(retry_after)},
            )

        user = self._repo.get_user_by_email(email)
        if user is None:
            verify_dummy_password(password)
            self._rate_limiter.record_failure(client_ip, email)
            raise _auth_invalid_error()

        if not verify_password(user.password_hash, password):
            self._rate_limiter.record_failure(client_ip, email)
            raise _auth_invalid_error()

        if not is_account_active(user.status):
            self._rate_limiter.record_failure(client_ip, email)
            raise _auth_invalid_error()

        institutions = self._repo.list_active_institutions_for_user(user.id)
        if not institutions:
            self._rate_limiter.record_failure(client_ip, email)
            raise _auth_invalid_error()

        if needs_password_rehash(user.password_hash):
            self._repo.update_password_hash(user, hash_password(password))

        now = _utc_now()
        expires_at = now + timedelta(seconds=self._settings.session_ttl_seconds)
        session_token = generate_opaque_token()
        token_digest = hash_token(session_token)
        csrf_token = derive_session_csrf_token(
            token_digest,
            self._settings.effective_session_secret,
        )
        csrf_digest = hash_token(csrf_token)
        active_institution_id = select_initial_institution_id(institutions)

        self._repo.create_session(
            token_hash=token_digest,
            user_id=user.id,
            active_institution_id=active_institution_id,
            csrf_hash=csrf_digest,
            created_at=now,
            expires_at=expires_at,
        )
        profile = self._build_profile(
            user=user,
            active_institution_id=active_institution_id,
            csrf_token=csrf_token,
        )
        self._db.commit()
        self._rate_limiter.reset(client_ip, email)

        return IssuedSession(session_token=session_token, profile=profile)

    def get_me(self, *, session_token: str | None) -> SessionProfile:
        """Devuelve el perfil, institución activa y permisos efectivos de la sesión."""

        session_row, user = self._resolve_live_session(session_token)
        csrf_token = derive_session_csrf_token(
            session_row.token_hash,
            self._settings.effective_session_secret,
        )
        return self._build_profile(
            user=user,
            active_institution_id=session_row.active_institution_id,
            csrf_token=csrf_token,
        )

    def logout(self, *, session_token: str | None, csrf_header: str | None) -> None:
        """Revoca la sesión activa en base de datos."""

        session_row, _ = self._resolve_live_session(session_token)
        self._validate_session_csrf(session_row, csrf_header)
        self._repo.revoke_session(session_row, revoked_at=_utc_now())
        self._db.commit()

    def switch_institution(
        self,
        *,
        session_token: str | None,
        csrf_header: str | None,
        institution_id: UUID,
    ) -> IssuedSession:
        """Cambia el contexto institucional y rota sesión + token CSRF."""

        session_row, user = self._resolve_live_session(session_token)
        self._validate_session_csrf(session_row, csrf_header)

        membership = self._repo.get_active_membership(
            user_id=user.id,
            institution_id=institution_id,
        )
        if membership is None:
            raise AppError(
                status_code=404,
                code="NOT_FOUND",
                message="El recurso no está disponible.",
            )

        now = _utc_now()
        self._repo.revoke_session(session_row, revoked_at=now)

        new_session_token = generate_opaque_token()
        new_token_digest = hash_token(new_session_token)
        new_csrf_token = derive_session_csrf_token(
            new_token_digest,
            self._settings.effective_session_secret,
        )
        new_csrf_digest = hash_token(new_csrf_token)

        self._repo.create_session(
            token_hash=new_token_digest,
            user_id=user.id,
            active_institution_id=institution_id,
            csrf_hash=new_csrf_digest,
            created_at=now,
            expires_at=now + timedelta(seconds=self._settings.session_ttl_seconds),
        )
        profile = self._build_profile(
            user=user,
            active_institution_id=institution_id,
            csrf_token=new_csrf_token,
        )
        self._db.commit()

        return IssuedSession(session_token=new_session_token, profile=profile)
