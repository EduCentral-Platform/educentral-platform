from uuid import UUID

from pydantic import ValidationError

from educentral.api.schemas.students import Enrollment, Student
from educentral.core.errors import AppError
from educentral.repositories.students import StudentRepository


class Roster:
    def __init__(self, repository: StudentRepository):
        self.repository = repository

    def list_students(self, limit, offset):
        return self.repository.list_students(limit, offset)

    def enrollments(self, sid, gid, at, limit, offset):
        return self.repository.enrollments(sid, gid, at, limit, offset)

    def details(self, sid: UUID):
        return self.repository.details(sid)

    def write_student(self, data: Student, sid: UUID | None = None):
        if sid:
            self.repository.student(sid, lock=True)
            if data.status != "active":
                self.repository.withdraw(sid)
        return self.repository.write_student(sid, data.model_dump())

    def deactivate(self, sid: UUID):
        self.repository.student(sid, lock=True)
        self.repository.withdraw(sid)
        self.repository.deactivate(sid)

    def write_enrollment(self, sid: UUID, data: Enrollment, eid: UUID | None = None):
        if self.repository.student(sid, lock=True)["status"] != "active":
            raise AppError(status_code=409, code="INACTIVE", message="Estudiante inactivo.")
        self.repository.check_group(data.group_id)
        return self.repository.write_enrollment(sid, eid, data.model_dump())

    def update_student(self, sid, patch):
        row = self.repository.student(sid, lock=True)
        return self.write_student(merge(Student, row, patch), sid)

    def update_enrollment(self, eid, patch):
        sid = self.repository.enrollment(eid)["student_id"]
        self.repository.student(sid, lock=True)
        row = self.repository.enrollment(eid)
        if patch.status != "active":
            if (
                patch.model_fields_set - {"status", "end_date"}
                or (patch.end_date and patch.end_date < row["start_date"])
                or (patch.status == "completed" and not patch.end_date)
            ):
                raise invalid()
            return self.repository.close(sid, eid, patch.status, patch.end_date)
        return self.write_enrollment(sid, merge(Enrollment, row, patch), eid)


def invalid():
    return AppError(
        status_code=422, code="INVALID_UPDATE", message="Revisa los campos y las fechas."
    )


def merge(schema, row, patch):
    if not patch.model_fields_set:
        raise invalid()
    values = {**row, **patch.model_dump(exclude_unset=True)}
    try:
        return schema.model_validate({key: values[key] for key in schema.model_fields})
    except ValidationError as error:
        raise invalid() from error
