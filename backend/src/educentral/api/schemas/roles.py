from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, StringConstraints


class Grant(BaseModel):
    permission_code: str
    scope: Literal["institution", "assignment", "group", "own"]


class RoleInput(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    grants: list[Grant]


class RoleView(RoleInput):
    id: UUID
    is_system: bool
    status: str


class PermissionView(BaseModel):
    code: str
    description: str
    delegable: bool
