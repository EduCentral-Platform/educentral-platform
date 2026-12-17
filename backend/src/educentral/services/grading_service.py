"""Servicio de aplicación para consultar resultados ponderados (HU-013 / EDU-27)."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.orm import Session

from educentral.core.errors import AppError
from educentral.domain.auth import SessionProfile
from educentral.domain.grading import (
    DateWindow,
    EnrollmentGradeResult,
    calculate_enrollment_result,
    compute_eligibility_window,
)
from educentral.repositories.grading_repository import (
    GradingReadRepository,
    GradingRepository,
    SchemeContext,
)

GRADES_READ_PERMISSION = "grades.read"
ALLOWED_READ_SCOPES = frozenset({"institution", "assignment", "group"})


@dataclass(frozen=True)
class SchemeResultsPage:
    """Página calculada de resultados ponderados para un esquema."""

    scheme_id: UUID
    version: int
    precision: int
    items: tuple[EnrollmentGradeResult, ...]
    limit: int
    offset: int
    total: int


def _not_found_error() -> AppError:
    return AppError(
        status_code=404,
        code="NOT_FOUND",
        message="El recurso no está disponible.",
    )


class GradingService:
    """Orquesta autorización por alcance, carga en bloque y cálculo con Decimal."""

    def __init__(
        self,
        *,
        db: Session | None,
        actor: SessionProfile,
        repository: GradingReadRepository | None = None,
    ) -> None:
        if actor.active_institution_id is None:
            raise AppError(
                status_code=403,
                code="INSTITUTION_REQUIRED",
                message="Selecciona una institución activa.",
            )

        self._actor = actor
        self._scopes = {
            grant.scope
            for grant in actor.effective_grants
            if grant.permission_code == GRADES_READ_PERMISSION
            and grant.scope in ALLOWED_READ_SCOPES
        }
        if not self._scopes:
            raise AppError(
                status_code=403,
                code="FORBIDDEN",
                message="La operación supera tus permisos.",
            )

        if repository is not None:
            self._repo: GradingReadRepository = repository
        else:
            if db is None:
                raise ValueError("Se requiere una sesión DB o un repositorio explícito.")
            self._repo = GradingRepository(db, actor.active_institution_id)

    def _ensure_can_access_scheme(
        self,
        scheme: SchemeContext,
        window: DateWindow | None,
    ) -> None:
        """Verifica que el esquema pertenezca al alcance efectivo del usuario.

        Se responde ``404 NOT_FOUND`` cuando el recurso está fuera del alcance para no
        filtrar existencia de IDs ajenos (EDU-10 §Aislamiento).
        """

        if "institution" in self._scopes:
            return

        membership_id = self._repo.get_active_membership_id(user_id=self._actor.user_id)
        if membership_id is None:
            raise _not_found_error()

        if "assignment" in self._scopes and scheme.teacher_membership_id == membership_id:
            return

        if (
            "group" in self._scopes
            and window is not None
            and self._repo.is_group_director_in_window(
                membership_id=membership_id,
                group_id=scheme.group_id,
                window=window,
            )
        ):
            return

        raise _not_found_error()

    def get_scheme_results(
        self,
        *,
        scheme_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> SchemeResultsPage:
        """Calcula los resultados paginados de un esquema de calificación."""

        scheme = self._repo.get_scheme_context(scheme_id)
        if scheme is None:
            raise _not_found_error()

        window = compute_eligibility_window(
            period_start=scheme.period_start,
            period_end=scheme.period_end,
            assignment_start=scheme.assignment_start,
            assignment_end=scheme.assignment_end,
        )
        self._ensure_can_access_scheme(scheme, window)

        if window is None:
            return SchemeResultsPage(
                scheme_id=scheme.scheme_id,
                version=scheme.version,
                precision=scheme.precision,
                items=(),
                limit=limit,
                offset=offset,
                total=0,
            )

        enrollment_ids, total = self._repo.list_eligible_enrollment_ids(
            group_id=scheme.group_id,
            window=window,
            limit=limit,
            offset=offset,
        )
        if not enrollment_ids:
            return SchemeResultsPage(
                scheme_id=scheme.scheme_id,
                version=scheme.version,
                precision=scheme.precision,
                items=(),
                limit=limit,
                offset=offset,
                total=total,
            )

        components = self._repo.list_components(scheme.scheme_id)
        grades_by_enrollment = self._repo.get_grades_for_enrollments(
            component_ids=[component.id for component in components],
            enrollment_ids=enrollment_ids,
        )

        results = tuple(
            calculate_enrollment_result(
                enrollment_id=enrollment_id,
                components=components,
                grades_by_component=grades_by_enrollment.get(enrollment_id, {}),
                precision=scheme.precision,
            )
            for enrollment_id in enrollment_ids
        )

        return SchemeResultsPage(
            scheme_id=scheme.scheme_id,
            version=scheme.version,
            precision=scheme.precision,
            items=results,
            limit=limit,
            offset=offset,
            total=total,
        )
