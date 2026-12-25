from datetime import date
from secrets import compare_digest
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from educentral.api.deps import CSRF_HEADER_NAME, get_auth_service, get_db
from educentral.api.schemas.students import (
    Enrollment,
    EnrollmentCreate,
    EnrollmentPatch,
    Student,
    StudentPatch,
)
from educentral.core.errors import AppError
from educentral.database import set_tenant_context
from educentral.domain.auth import EffectiveGrant
from educentral.repositories.students import StudentRepository
from educentral.services.auth_service import AuthService
from educentral.services.students import Roster

router = APIRouter(tags=["Estudiantes"])


def roster(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    auth: Annotated[AuthService, Depends(get_auth_service)],
):
    token = request.cookies.get(request.app.state.settings.session_cookie_name)
    profile = auth.get_me(session_token=token)
    tenant = profile.active_institution_id
    resource = "students" if "/students" in request.scope["route"].path else "enrollments"
    action = "read" if request.method == "GET" else "manage"
    grants = profile.effective_grants
    required = {f"{resource}.{action}"}
    if resource == "students" and (action == "read" or request.method in ("DELETE", "PATCH")):
        required.add(f"enrollments.{action}")
    if not tenant or any(EffectiveGrant(code, "institution") not in grants for code in required):
        raise AppError(status_code=403, code="FORBIDDEN", message="Sin permiso institucional.")
    if request.method != "GET" and not compare_digest(
        profile.csrf_token.encode(), request.headers.get(CSRF_HEADER_NAME, "").encode()
    ):
        raise AppError(status_code=403, code="CSRF_INVALID", message="CSRF inválido.")
    set_tenant_context(db, tenant)
    return Roster(StudentRepository(db, tenant))


Service = Annotated[Roster, Depends(roster)]


@router.get("/students")
def students(service: Service, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    return service.list_students(limit, offset)


@router.post("/students", status_code=201)
def create_student(data: Student, service: Service):
    return service.write_student(data)


@router.get("/students/{sid}")
def detail(sid: UUID, service: Service):
    return service.repository.student(sid)


@router.get("/students/{sid}/roster")
def roster_detail(sid: UUID, service: Service):
    return service.details(sid)


@router.patch("/students/{sid}")
def update_student(sid: UUID, data: StudentPatch, service: Service):
    return service.update_student(sid, data)


@router.delete("/students/{sid}", status_code=204)
def deactivate(sid: UUID, service: Service):
    service.deactivate(sid)


@router.get("/enrollments")
def enrollments(
    service: Service,
    student_id: UUID | None = None,
    group_id: UUID | None = None,
    at: date | None = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    return service.enrollments(student_id, group_id, at, limit, offset)


@router.get("/enrollments/{eid}")
def enrollment(eid: UUID, service: Service):
    return service.repository.enrollment(eid)


@router.post("/enrollments", status_code=201)
def enroll(data: EnrollmentCreate, service: Service):
    return service.write_enrollment(
        data.student_id, Enrollment(**data.model_dump(exclude={"student_id"}))
    )


@router.patch("/enrollments/{eid}")
def change(eid: UUID, data: EnrollmentPatch, service: Service):
    return service.update_enrollment(eid, data)
