"""Modelos SQLAlchemy de EduCentral."""

from educentral.models.academics import (
    AcademicPeriod,
    AcademicYear,
    Enrollment,
    GradeLevel,
    Group,
    GroupDirector,
    Student,
    Subject,
    TeachingAssignment,
)
from educentral.models.base import Base
from educentral.models.grading import (
    GradeRecord,
    GradeScale,
    GradingComponent,
    GradingScheme,
)
from educentral.models.identity import (
    AuthSession,
    Institution,
    Membership,
    MembershipRole,
    Permission,
    Role,
    RolePermission,
    User,
)
from educentral.models.organization import Campus, Shift

__all__ = [
    "AcademicPeriod",
    "AcademicYear",
    "AuthSession",
    "Base",
    "Campus",
    "Enrollment",
    "GradeLevel",
    "GradeRecord",
    "GradeScale",
    "GradingComponent",
    "GradingScheme",
    "Group",
    "GroupDirector",
    "Institution",
    "Membership",
    "MembershipRole",
    "Permission",
    "Role",
    "RolePermission",
    "Shift",
    "Student",
    "Subject",
    "TeachingAssignment",
    "User",
]
