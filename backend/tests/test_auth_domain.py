"""Pruebas unitarias de reglas puras de dominio de autenticación."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from educentral.domain.auth import (
    EffectiveGrant,
    InstitutionSummary,
    extract_unique_permission_codes,
    is_account_active,
    is_session_live,
    select_initial_institution_id,
)


def test_is_account_active() -> None:
    assert is_account_active("active") is True
    assert is_account_active("inactive") is False
    assert is_account_active("locked") is False


def test_is_session_live() -> None:
    now = datetime.now(UTC)
    assert is_session_live(expires_at=now + timedelta(minutes=5), revoked_at=None, now=now) is True
    assert is_session_live(expires_at=now - timedelta(seconds=1), revoked_at=None, now=now) is False
    assert (
        is_session_live(
            expires_at=now + timedelta(minutes=5),
            revoked_at=now - timedelta(seconds=1),
            now=now,
        )
        is False
    )


def test_select_initial_institution_id() -> None:
    first = InstitutionSummary(id=uuid4(), name="Colegio A")
    second = InstitutionSummary(id=uuid4(), name="Colegio B")

    assert select_initial_institution_id(()) is None
    assert select_initial_institution_id((first, second)) == first.id


def test_extract_unique_permission_codes_is_sorted_and_deduplicated() -> None:
    grants = (
        EffectiveGrant(permission_code="attendance.write", scope="assignment"),
        EffectiveGrant(permission_code="attendance.read", scope="assignment"),
        EffectiveGrant(permission_code="attendance.read", scope="institution"),
    )

    assert extract_unique_permission_codes(grants) == ("attendance.read", "attendance.write")
