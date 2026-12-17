from types import SimpleNamespace
from uuid import UUID

import pytest

from educentral.core.errors import AppError
from educentral.services.role_service import RoleService


@pytest.fixture
def service():
    instance = RoleService.__new__(RoleService)
    instance.repo = SimpleNamespace(
        catalog=lambda: [
            SimpleNamespace(code="grades.read", delegable=True),
            SimpleNamespace(code="roles.manage", delegable=False),
        ],
    )
    instance.effective = {("grades.read", "group"), ("roles.manage", "institution")}
    return instance


def test_delegates_permission_with_the_same_scope(service):
    service._check_grants({("grades.read", "group")})


@pytest.mark.parametrize("grant", [("grades.read", "institution"), ("roles.manage", "institution")])
def test_does_not_delegate_wider_or_restricted_permission(service, grant):
    with pytest.raises(AppError) as error:
        service._check_grants({grant})
    assert error.value.status_code == 403


def test_rejects_unknown_permission(service):
    with pytest.raises(AppError) as error:
        service._check_grants({("missing.permission", "group")})
    assert error.value.status_code == 422
    assert error.value.code == "UNKNOWN_PERMISSION"


def test_refuses_to_modify_system_role():
    instance = RoleService.__new__(RoleService)
    instance.repo = SimpleNamespace(
        get_role_for_update=lambda _: SimpleNamespace(is_system=True),
    )
    with pytest.raises(AppError) as error:
        instance._editable(UUID(int=1))
    assert error.value.status_code == 403
    assert error.value.code == "ROLE_FORBIDDEN"
