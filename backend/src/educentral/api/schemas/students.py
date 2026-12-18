from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints, model_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]


Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class Student(BaseModel):
    model_config = ConfigDict(extra="forbid")
    birth_date: date | None = None
    external_id: Identifier
    first_name: Name
    last_name: Name
    status: Literal["active", "inactive", "graduated"] = "active"


class Enrollment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    group_id: UUID
    start_date: date
    end_date: date | None = None

    @model_validator(mode="after")
    def valid_range(self):
        if self.end_date and self.end_date < self.start_date:
            raise ValueError("La fecha final debe ser igual o posterior al inicio.")
        return self


class StudentPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    first_name: Name | None = None
    last_name: Name | None = None
    birth_date: date | None = None
    external_id: Identifier | None = None
    status: Literal["active", "inactive", "graduated"] | None = None


class EnrollmentCreate(Enrollment):
    student_id: UUID


class EnrollmentPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    group_id: UUID | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: Literal["active", "withdrawn", "completed"] = "active"
