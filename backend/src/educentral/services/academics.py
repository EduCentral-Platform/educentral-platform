"""Servicio de aplicación de configuración académica (HU-005 / EDU-18)."""

from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from educentral.api.schemas.academics import (
    AcademicYear,
    AcademicYearCreate,
    AcademicYearList,
    AcademicYearPatch,
    GradeLevel,
    GradeLevelCreate,
    GradeLevelList,
    GradeLevelPatch,
    Group,
    GroupCreate,
    GroupList,
    GroupPatch,
    Period,
    PeriodCreate,
    PeriodList,
    PeriodOpen,
    PeriodPatch,
    Subject,
    SubjectCreate,
    SubjectList,
    SubjectPatch,
    format_weight,
)
from educentral.core.errors import AppError
from educentral.domain.auth import SessionProfile
from educentral.models.academics import AcademicPeriod
from educentral.models.academics import AcademicYear as AcademicYearModel
from educentral.models.academics import GradeLevel as GradeLevelModel
from educentral.models.academics import Group as GroupModel
from educentral.models.academics import Subject as SubjectModel
from educentral.repositories.academics import AcademicRepository

CATALOG_READ = ("catalog.read", "institution")
CATALOG_MANAGE = ("catalog.manage", "institution")
PERIOD_MANAGE = ("period.manage", "institution")


def _forbidden() -> AppError:
    return AppError(
        status_code=403,
        code="FORBIDDEN",
        message="La operación supera tus permisos.",
    )


def _not_found() -> AppError:
    return AppError(
        status_code=404,
        code="NOT_FOUND",
        message="El recurso no está disponible.",
    )


def _duplicate(message: str) -> AppError:
    return AppError(status_code=409, code="DUPLICATE", message=message)


def _reference_conflict(message: str) -> AppError:
    return AppError(status_code=409, code="REFERENCE_CONFLICT", message=message)


def _period_state_conflict(message: str) -> AppError:
    return AppError(status_code=409, code="PERIOD_STATE_CONFLICT", message=message)


def _version_conflict(current_version: int) -> AppError:
    return AppError(
        status_code=409,
        code="VERSION_CONFLICT",
        message="La configuración fue modificada por otro usuario. Recarga e intenta de nuevo.",
        details={"current_version": current_version},
    )


def _invalid_input(message: str, field: str) -> AppError:
    return AppError(
        status_code=422,
        code="INVALID_INPUT",
        message=message,
        details={"field": field},
    )


def _sqlstate(exc: IntegrityError) -> str | None:
    return getattr(exc.orig, "sqlstate", None)


def _integrity_error(
    exc: IntegrityError,
    *,
    duplicate: str,
    overlap: str | None = None,
) -> AppError | None:
    state = _sqlstate(exc)
    if state == "23505":
        return _duplicate(duplicate)
    if state == "23P01":
        return _reference_conflict(overlap or "Las fechas se solapan con un registro existente.")
    if state == "23503":
        return _reference_conflict(
            "La referencia ya no está disponible o pertenece a otra institución."
        )
    if state == "23514":
        return _invalid_input("Los datos no cumplen las reglas del catálogo académico.", "records")
    return None


class AcademicService:
    """Orquesta permisos, reglas de dominio y persistencia de catálogos académicos."""

    def __init__(self, *, db: Session, actor: SessionProfile) -> None:
        if actor.active_institution_id is None:
            raise AppError(
                status_code=403,
                code="INSTITUTION_REQUIRED",
                message="Selecciona una institución activa.",
            )
        self._db = db
        self._actor = actor
        self._institution_id = actor.active_institution_id
        self._grants = {(g.permission_code, g.scope) for g in actor.effective_grants}
        self._repo = AcademicRepository(db, self._institution_id)

    def _require(self, grant: tuple[str, str]) -> None:
        if grant not in self._grants:
            raise _forbidden()

    def _commit(self, *, duplicate: str, overlap: str | None = None) -> None:
        try:
            self._db.flush()
            self._db.commit()
        except IntegrityError as exc:
            self._db.rollback()
            error = _integrity_error(exc, duplicate=duplicate, overlap=overlap)
            if error is not None:
                raise error from exc
            raise

    # Años académicos -----------------------------------------------------

    def list_academic_years(self, *, limit: int, offset: int) -> AcademicYearList:
        self._require(CATALOG_READ)
        rows, total = self._repo.list_academic_years(limit=limit, offset=offset)
        return AcademicYearList(
            items=[AcademicYear.from_model(row) for row in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def get_academic_year(self, year_id: UUID) -> AcademicYear:
        self._require(CATALOG_READ)
        row = self._repo.get_academic_year(year_id)
        if row is None:
            raise _not_found()
        return AcademicYear.from_model(row)

    def create_academic_year(self, payload: AcademicYearCreate) -> AcademicYear:
        self._require(CATALOG_MANAGE)
        row = AcademicYearModel(
            institution_id=self._institution_id,
            year=payload.year,
            start_date=payload.start_date,
            end_date=payload.end_date,
            status="active",
        )
        self._repo.add(row)
        self._commit(
            duplicate="Ya existe un año académico con ese número.",
            overlap="Las fechas se solapan con otro año académico.",
        )
        return AcademicYear.from_model(row)

    def update_academic_year(self, year_id: UUID, payload: AcademicYearPatch) -> AcademicYear:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_academic_year(year_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status != "active":
            raise _reference_conflict("El año académico está inactivo.")
        start_date = (
            payload.start_date if "start_date" in payload.model_fields_set else row.start_date
        )
        end_date = payload.end_date if "end_date" in payload.model_fields_set else row.end_date
        if end_date < start_date:
            raise _invalid_input("La fecha final debe ser igual o posterior al inicio.", "end_date")
        if self._repo.count_periods_outside_year(year_id, start_date, end_date):
            raise _reference_conflict(
                "El nuevo rango no cubre los periodos existentes del año académico."
            )
        row.start_date = start_date
        row.end_date = end_date
        self._repo.add(row)
        self._commit(
            duplicate="Ya existe un año académico con ese número.",
            overlap="Las fechas se solapan con otro año académico.",
        )
        return AcademicYear.from_model(row)

    def deactivate_academic_year(self, year_id: UUID) -> None:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_academic_year(year_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status == "inactive":
            return
        if self._repo.count_active_groups_for_year(year_id):
            raise _reference_conflict("El año académico tiene grupos activos asociados.")
        if self._repo.count_non_inactive_periods_for_year(year_id):
            raise _reference_conflict("El año académico tiene periodos vigentes asociados.")
        row.status = "inactive"
        self._repo.add(row)
        self._db.commit()

    # Grados --------------------------------------------------------------

    def list_grade_levels(self, *, limit: int, offset: int) -> GradeLevelList:
        self._require(CATALOG_READ)
        rows, total = self._repo.list_grade_levels(limit=limit, offset=offset)
        return GradeLevelList(
            items=[GradeLevel.from_model(row) for row in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def get_grade_level(self, grade_id: UUID) -> GradeLevel:
        self._require(CATALOG_READ)
        row = self._repo.get_grade_level(grade_id)
        if row is None:
            raise _not_found()
        return GradeLevel.from_model(row)

    def create_grade_level(self, payload: GradeLevelCreate) -> GradeLevel:
        self._require(CATALOG_MANAGE)
        row = GradeLevelModel(
            institution_id=self._institution_id,
            name=payload.name,
            order_index=payload.order_index,
            status="active",
        )
        self._repo.add(row)
        self._commit(duplicate="Ya existe un grado con ese nombre en la institución.")
        return GradeLevel.from_model(row)

    def update_grade_level(self, grade_id: UUID, payload: GradeLevelPatch) -> GradeLevel:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_grade_level(grade_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status != "active":
            raise _reference_conflict("El grado está inactivo.")
        if "name" in payload.model_fields_set:
            row.name = payload.name
        if "order_index" in payload.model_fields_set:
            row.order_index = payload.order_index
        self._repo.add(row)
        self._commit(duplicate="Ya existe un grado con ese nombre en la institución.")
        return GradeLevel.from_model(row)

    def deactivate_grade_level(self, grade_id: UUID) -> None:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_grade_level(grade_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status == "inactive":
            return
        if self._repo.count_active_groups_for_grade(grade_id):
            raise _reference_conflict("El grado tiene grupos activos asociados.")
        row.status = "inactive"
        self._repo.add(row)
        self._db.commit()

    # Grupos --------------------------------------------------------------

    def list_groups(
        self,
        *,
        academic_year_id: UUID | None = None,
        shift_id: UUID | None = None,
        campus_id: UUID | None = None,
        limit: int,
        offset: int,
    ) -> GroupList:
        self._require(CATALOG_READ)
        rows, total = self._repo.list_groups(
            academic_year_id=academic_year_id,
            shift_id=shift_id,
            campus_id=campus_id,
            limit=limit,
            offset=offset,
        )
        return GroupList(
            items=[Group.from_model(row) for row in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def get_group(self, group_id: UUID) -> Group:
        self._require(CATALOG_READ)
        row = self._repo.get_group(group_id)
        if row is None:
            raise _not_found()
        return Group.from_model(row)

    def create_group(self, payload: GroupCreate) -> Group:
        self._require(CATALOG_MANAGE)
        year = self._repo.get_academic_year(payload.academic_year_id)
        if year is None:
            raise _not_found()
        if year.status != "active":
            raise _reference_conflict("El año académico está inactivo.")
        grade = self._repo.get_grade_level(payload.grade_level_id)
        if grade is None:
            raise _not_found()
        if grade.status != "active":
            raise _reference_conflict("El grado está inactivo.")
        shift = self._repo.get_shift(payload.shift_id)
        if shift is None:
            raise _not_found()
        if shift.status != "active":
            raise _reference_conflict("La jornada está inactiva.")
        campus = self._repo.get_campus(shift.campus_id)
        if campus is None:
            raise _not_found()
        if campus.status != "active":
            raise _reference_conflict("La sede de la jornada está inactiva.")
        row = GroupModel(
            institution_id=self._institution_id,
            academic_year_id=payload.academic_year_id,
            shift_id=payload.shift_id,
            grade_level_id=payload.grade_level_id,
            name=payload.name,
            status="active",
        )
        self._repo.add(row)
        self._commit(
            duplicate="Ya existe un grupo con ese nombre en el año académico y la jornada."
        )
        return Group.from_model(row)

    def update_group(self, group_id: UUID, payload: GroupPatch) -> Group:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_group(group_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status != "active":
            raise _reference_conflict("El grupo está inactivo.")
        row.name = payload.name
        self._repo.add(row)
        self._commit(
            duplicate="Ya existe un grupo con ese nombre en el año académico y la jornada."
        )
        return Group.from_model(row)

    def deactivate_group(self, group_id: UUID) -> None:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_group(group_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status == "inactive":
            return
        if self._repo.count_active_enrollments_for_group(group_id):
            raise _reference_conflict(
                "El grupo tiene matrículas activas asociadas; ciérralas antes de desactivarlo."
            )
        row.status = "inactive"
        self._repo.add(row)
        self._db.commit()

    # Materias ------------------------------------------------------------

    def list_subjects(self, *, limit: int, offset: int) -> SubjectList:
        self._require(CATALOG_READ)
        rows, total = self._repo.list_subjects(limit=limit, offset=offset)
        return SubjectList(
            items=[Subject.from_model(row) for row in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def get_subject(self, subject_id: UUID) -> Subject:
        self._require(CATALOG_READ)
        row = self._repo.get_subject(subject_id)
        if row is None:
            raise _not_found()
        return Subject.from_model(row)

    def create_subject(self, payload: SubjectCreate) -> Subject:
        self._require(CATALOG_MANAGE)
        row = SubjectModel(
            institution_id=self._institution_id,
            name=payload.name,
            code=payload.code,
            status="active",
        )
        self._repo.add(row)
        self._commit(duplicate="Ya existe una materia con ese código en la institución.")
        return Subject.from_model(row)

    def update_subject(self, subject_id: UUID, payload: SubjectPatch) -> Subject:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_subject(subject_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status != "active":
            raise _reference_conflict("La materia está inactiva.")
        row.name = payload.name
        self._repo.add(row)
        self._db.commit()
        return Subject.from_model(row)

    def deactivate_subject(self, subject_id: UUID) -> None:
        self._require(CATALOG_MANAGE)
        row = self._repo.get_subject(subject_id, for_update=True)
        if row is None:
            raise _not_found()
        if row.status == "inactive":
            return
        row.status = "inactive"
        self._repo.add(row)
        self._db.commit()

    # Periodos ------------------------------------------------------------

    def list_periods(
        self,
        *,
        academic_year_id: UUID | None = None,
        status: str | None = None,
        limit: int,
        offset: int,
    ) -> PeriodList:
        self._require(CATALOG_READ)
        rows, total = self._repo.list_periods(
            academic_year_id=academic_year_id,
            status=status,
            limit=limit,
            offset=offset,
        )
        return PeriodList(
            items=[Period.from_model(row) for row in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def get_period(self, period_id: UUID) -> Period:
        self._require(CATALOG_READ)
        row = self._repo.get_period(period_id)
        if row is None:
            raise _not_found()
        return Period.from_model(row)

    def create_period(self, payload: PeriodCreate) -> Period:
        self._require(PERIOD_MANAGE)
        year = self._repo.get_academic_year(payload.academic_year_id, for_update=True)
        if year is None:
            raise _not_found()
        if year.status != "active":
            raise _reference_conflict("El año académico está inactivo.")
        if payload.start_date < year.start_date:
            raise _invalid_input(
                "El periodo debe iniciar dentro del rango del año académico.", "start_date"
            )
        if payload.end_date > year.end_date:
            raise _invalid_input(
                "El periodo debe finalizar dentro del rango del año académico.", "end_date"
            )
        row = AcademicPeriod(
            institution_id=self._institution_id,
            academic_year_id=payload.academic_year_id,
            name=payload.name,
            start_date=payload.start_date,
            end_date=payload.end_date,
            weight_percent=Decimal(payload.weight_percent),
            status="planned",
            version=1,
        )
        self._repo.add(row)
        self._commit(
            duplicate="Ya existe un periodo con ese nombre en el año académico.",
            overlap="Las fechas del periodo se solapan con otro periodo del año académico.",
        )
        return Period.from_model(row)

    def _locked_period(self, period_id: UUID) -> tuple[AcademicPeriod, AcademicYearModel]:
        existing = self._repo.get_period(period_id)
        if existing is None:
            raise _not_found()
        year = self._repo.get_academic_year(existing.academic_year_id, for_update=True)
        if year is None:
            raise _not_found()
        row = self._repo.get_period(period_id, for_update=True)
        if row is None:
            raise _not_found()
        return row, year

    def update_period(self, period_id: UUID, payload: PeriodPatch) -> Period:
        self._require(PERIOD_MANAGE)
        row, year = self._locked_period(period_id)
        if row.version != payload.expected_version:
            raise _version_conflict(row.version)
        if row.status != "planned":
            raise _period_state_conflict("Solo pueden editarse periodos en estado planificado.")
        if year.status != "active":
            raise _reference_conflict("El año académico está inactivo.")
        start_date: date = (
            payload.start_date if "start_date" in payload.model_fields_set else row.start_date
        )
        end_date: date = (
            payload.end_date if "end_date" in payload.model_fields_set else row.end_date
        )
        if end_date < start_date:
            raise _invalid_input("La fecha final debe ser igual o posterior al inicio.", "end_date")
        if start_date < year.start_date:
            raise _invalid_input(
                "El periodo debe iniciar dentro del rango del año académico.", "start_date"
            )
        if end_date > year.end_date:
            raise _invalid_input(
                "El periodo debe finalizar dentro del rango del año académico.", "end_date"
            )
        if "name" in payload.model_fields_set:
            row.name = payload.name
        row.start_date = start_date
        row.end_date = end_date
        if "weight_percent" in payload.model_fields_set:
            row.weight_percent = Decimal(payload.weight_percent)
        row.version += 1
        self._repo.add(row)
        self._commit(
            duplicate="Ya existe un periodo con ese nombre en el año académico.",
            overlap="Las fechas del periodo se solapan con otro periodo del año académico.",
        )
        return Period.from_model(row)

    def deactivate_period(self, period_id: UUID) -> None:
        self._require(PERIOD_MANAGE)
        row, _year = self._locked_period(period_id)
        if row.status == "inactive":
            return
        if row.status != "planned":
            raise _period_state_conflict("Solo pueden desactivarse periodos en estado planificado.")
        row.status = "inactive"
        row.version += 1
        self._repo.add(row)
        self._db.commit()

    def open_period(self, period_id: UUID, payload: PeriodOpen) -> Period:
        self._require(PERIOD_MANAGE)
        row, year = self._locked_period(period_id)
        if row.version != payload.expected_version:
            raise _version_conflict(row.version)
        if row.status != "planned":
            raise _period_state_conflict("Solo puede abrirse un periodo en estado planificado.")
        if year.status != "active":
            raise _reference_conflict("El año académico está inactivo.")

        periods = self._repo.list_periods_for_year(row.academic_year_id)
        observed = sum(
            (period.weight_percent for period in periods if period.status != "inactive"),
            Decimal("0"),
        ).quantize(Decimal("0.01"))
        expected = Decimal("100.00")
        if observed != expected:
            raise AppError(
                status_code=422,
                code="INVALID_WEIGHT_SUM",
                message="Los pesos de los periodos vigentes deben sumar 100 %.",
                details={
                    "expected": format_weight(expected),
                    "observed": format_weight(observed),
                },
            )

        row.status = "open"
        row.version += 1
        self._repo.add(row)
        self._db.commit()
        return Period.from_model(row)
