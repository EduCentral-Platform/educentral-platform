"""Primitivas criptográficas: Argon2id, tokens opacos, SHA-256 y derivación CSRF."""

import base64
import hashlib
import hmac
import secrets

from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

_PASSWORD_HASHER = PasswordHasher(type=Type.ID)
_DUMMY_PASSWORD_HASH = _PASSWORD_HASHER.hash("educentral-dummy-password-for-timing-mitigation")


def hash_password(password: str) -> str:
    """Genera un hash Argon2id seguro para la contraseña dada."""

    return _PASSWORD_HASHER.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Verifica una contraseña contra un hash Argon2id en tiempo constante."""

    try:
        return bool(_PASSWORD_HASHER.verify(password_hash, password))
    except (VerifyMismatchError, InvalidHashError, VerificationError):
        return False


def verify_dummy_password(password: str) -> None:
    """Ejecuta una verificación Argon2id dummy para mitigar enumeración de usuarios por tiempo."""

    try:
        _PASSWORD_HASHER.verify(_DUMMY_PASSWORD_HASH, password)
    except (VerifyMismatchError, InvalidHashError, VerificationError):
        return


def needs_password_rehash(password_hash: str) -> bool:
    """Indica si el hash debe actualizarse con parámetros Argon2id vigentes."""

    return _PASSWORD_HASHER.check_needs_rehash(password_hash)


def generate_opaque_token() -> str:
    """Genera un token opaco aleatorio URL-safe de 256 bits (>= 32 caracteres)."""

    return secrets.token_urlsafe(32)


def hash_token(token: str) -> bytes:
    """Calcula el digest SHA-256 de 32 bytes para almacenamiento en PostgreSQL."""

    return hashlib.sha256(token.encode("utf-8")).digest()


def constant_time_equals(left: bytes | str, right: bytes | str) -> bool:
    """Compara dos valores de forma resistente a ataques de temporización."""

    return hmac.compare_digest(left, right)


def _derive_hmac_token(secret: str, purpose: bytes, material: bytes) -> str:
    digest = hmac.new(secret.encode("utf-8"), purpose + material, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def derive_session_csrf_token(token_hash: bytes, secret: str) -> str:
    """Deriva el token CSRF ligado al hash de sesión (43 chars URL-safe)."""

    return _derive_hmac_token(secret, b"educentral:session-csrf:", token_hash)


def derive_preauth_csrf_token(preauth_cookie: str, secret: str) -> str:
    """Deriva el token CSRF pre-autenticación ligado a la cookie preauth."""

    return _derive_hmac_token(secret, b"educentral:preauth-csrf:", hash_token(preauth_cookie))
