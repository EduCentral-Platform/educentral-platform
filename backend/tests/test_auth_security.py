"""Pruebas unitarias de criptografía, CSRF y rate limit (HU-001 / RNF04)."""

from educentral.core.rate_limit import LoginRateLimiter
from educentral.core.security import (
    constant_time_equals,
    derive_preauth_csrf_token,
    derive_session_csrf_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_dummy_password,
    verify_password,
)


def test_argon2id_hash_and_verify() -> None:
    hashed = hash_password("ClaveSegura.2026!")

    assert hashed.startswith("$argon2id$")
    assert verify_password(hashed, "ClaveSegura.2026!") is True
    assert verify_password(hashed, "otra-clave") is False
    assert verify_password("hash-invalido", "ClaveSegura.2026!") is False


def test_dummy_password_verification_does_not_raise() -> None:
    verify_dummy_password("cualquier-clave")


def test_opaque_token_and_sha256_digest() -> None:
    token_a = generate_opaque_token()
    token_b = generate_opaque_token()

    assert len(token_a) >= 32
    assert token_a != token_b
    digest = hash_token(token_a)
    assert len(digest) == 32
    assert constant_time_equals(digest, hash_token(token_a)) is True
    assert constant_time_equals(digest, hash_token(token_b)) is False


def test_csrf_derivation_is_deterministic_and_bound_to_secret() -> None:
    token_digest = hash_token(generate_opaque_token())
    csrf_1 = derive_session_csrf_token(token_digest, "secret-a")
    csrf_2 = derive_session_csrf_token(token_digest, "secret-a")
    csrf_other = derive_session_csrf_token(token_digest, "secret-b")

    assert len(csrf_1) >= 32
    assert csrf_1 == csrf_2
    assert csrf_1 != csrf_other

    preauth = generate_opaque_token()
    pre_csrf = derive_preauth_csrf_token(preauth, "secret-a")
    assert len(pre_csrf) >= 32
    assert pre_csrf == derive_preauth_csrf_token(preauth, "secret-a")


def test_login_rate_limiter_blocks_and_resets() -> None:
    limiter = LoginRateLimiter(max_attempts=3, window_seconds=60)
    ip = "198.51.100.10"
    email = "usuario@demo.educentral.edu.co"

    for _ in range(3):
        assert limiter.check(ip, email) is None
        limiter.record_failure(ip, email)

    retry_after = limiter.check(ip, email)
    assert retry_after is not None
    assert 1 <= retry_after <= 60

    limiter.reset(ip, email)
    assert limiter.check(ip, email) is None
