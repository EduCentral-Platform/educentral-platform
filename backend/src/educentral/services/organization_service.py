"""Servicio de aplicación para institución, marca/logo, sedes y jornadas (EDU-15)."""

from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from educentral.api.schemas.organization import (
    CampusCreateRequest,
    CampusListResponse,
    CampusPatchRequest,
    CampusResponse,
    InstitutionPatchRequest,
    InstitutionResponse,
    ShiftCreateRequest,
    ShiftListResponse,
    ShiftPatchRequest,
    ShiftResponse,
)
from educentral.core.errors import AppError
from educentral.core.logo_storage import (
    LogoStorageProtocol,
    validate_and_reencode_logo,
)
from educentral.domain.auth import SessionProfile
from educentral.models.organization import Campus, Shift
from educentral.repositories.organization_repository import OrganizationRepository

INSTITUTION_READ = ("institution.read", "institution")
INSTITUTION_MANAGE = ("institution.manage", "institution")


def _forbidden() -> AppError:
    return AppError(status_code=403, code="FORBIDDEN", message="La operación supera tus permisos.")


def _not_found() -> AppError:
    return AppError(status_code=404, code="NOT_FOUND", message="El recurso no está disponible.")


def _duplicate(message: str) -> AppError:
    return AppError(status_code=409, code="DUPLICATE", message=message)


def _version_conflict() -> AppError:
    return AppError(
        status_code=409,
        code="VERSION_CONFLICT",
        message="La configuración fue modificada por otro usuario. Recarga e intenta de nuevo.",
    )


def _sqlstate(exc: IntegrityError) -> str | None:
    return getattr(exc.orig, "sqlstate", None)


class OrganizationService:
    """Orquesta permisos institucionales, validaciones y persistencia de EDU-15."""

    def __init__(
        self,
        *,
        db: Session,
        actor: SessionProfile,
        logo_storage: LogoStorageProtocol,
        max_upload_bytes: int,
    ) -> None:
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
        self._repo = OrganizationRepository(db, self._institution_id)
        self._logo_storage = logo_storage
        self._max_upload_bytes = max_upload_bytes

    def _require_read(self) -> None:
        if INSTITUTION_READ not in self._grants and INSTITUTION_MANAGE not in self._grants:
            raise _forbidden()

    def _require_manage(self) -> None:
        if INSTITUTION_MANAGE not in self._grants:
            raise _forbidden()

    def get_institution(self) -> InstitutionResponse:
        self._require_read()
        inst = self._repo.get_institution()
        if inst is None:
            raise _not_found()
        return InstitutionResponse.from_model(inst)

    def update_institution(self, payload: InstitutionPatchRequest) -> InstitutionResponse:
        self._require_manage()
        inst = self._repo.get_institution(for_update=True)
        if inst is None:
            raise _not_found()
        if inst.version != payload.expected_version:
            raise _version_conflict()

        for field_name in ("name", "legal_name", "nit", "timezone", "primary_color"):
            if field_name in payload.model_fields_set:
                setattr(inst, field_name, getattr(payload, field_name))
        inst.version += 1

        try:
            self._db.flush()
            result = InstitutionResponse.from_model(inst)
            self._db.commit()
        except IntegrityError as exc:
            self._db.rollback()
            if _sqlstate(exc) == "23505":
                raise _duplicate("Ya existe una institución con ese NIT.") from exc
            raise
        return result

    def upload_logo(self, *, raw_bytes: bytes, expected_version: int) -> InstitutionResponse:
        self._require_manage()
        processed = validate_and_reencode_logo(raw_bytes, max_bytes=self._max_upload_bytes)

        inst = self._repo.get_institution(for_update=True)
        if inst is None:
            raise _not_found()
        if inst.version != expected_version:
            raise _version_conflict()

        previous_ref = inst.logo_ref
        new_ref = self._logo_storage.save(self._institution_id, processed)
        try:
            inst.logo_ref = new_ref
            inst.version += 1
            self._db.flush()
            result = InstitutionResponse.from_model(inst)
            self._db.commit()
        except Exception:
            self._db.rollback()
            self._logo_storage.delete(self._institution_id, new_ref)
            raise

        if previous_ref and previous_ref != new_ref:
            self._logo_storage.delete(self._institution_id, previous_ref)
        return result

    def get_logo(self) -> tuple[bytes, str]:
        self._require_read()
        inst = self._repo.get_institution()
        if inst is None or not inst.logo_ref:
            raise _not_found()
        loaded = self._logo_storage.load(self._institution_id, inst.logo_ref)
        if loaded is None:
            raise _not_found()
        return loaded

    def list_campuses(
        self,
        *,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> CampusListResponse:
        self._require_read()
        rows, total = self._repo.list_campuses(status=status, limit=limit, offset=offset)
        return CampusListResponse(
            items=[CampusResponse.from_model(row) for row in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def create_campus(self, payload: CampusCreateRequest) -> CampusResponse:
        self._require_manage()
        campus = Campus(
            institution_id=self._institution_id,
            name=payload.name,
            address=payload.address,
            status="active",
        )
        try:
            self._repo.add_campus(campus)
            result = CampusResponse.from_model(campus)
            self._db.commit()
        except IntegrityError as exc:
            self._db.rollback()
            if _sqlstate(exc) == "23505":
                raise _duplicate("Ya existe una sede con ese nombre en la institución.") from exc
            raise
        return result

    def get_campus(self, campus_id: UUID) -> CampusResponse:
        self._require_read()
        campus = self._repo.get_campus(campus_id)
        if campus is None:
            raise _not_found()
        return CampusResponse.from_model(campus)

    def update_campus(self, campus_id: UUID, payload: CampusPatchRequest) -> CampusResponse:
        self._require_manage()
        campus = self._repo.get_campus(campus_id, for_update=True)
        if campus is None:
            raise _not_found()

        for field_name in ("name", "address", "status"):
            if field_name in payload.model_fields_set:
                setattr(campus, field_name, getattr(payload, field_name))

        try:
            self._db.flush()
            result = CampusResponse.from_model(campus)
            self._db.commit()
        except IntegrityError as exc:
            self._db.rollback()
            if _sqlstate(exc) == "23505":
                raise _duplicate("Ya existe una sede con ese nombre en la institución.") from exc
            raise
        return result

    def deactivate_campus(self, campus_id: UUID) -> None:
        self._require_manage()
        campus = self._repo.get_campus(campus_id, for_update=True)
        if campus is None:
            raise _not_found()
        campus.status = "inactive"
        self._db.commit()

    def list_shifts(
        self,
        *,
        campus_id: UUID | None = None,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> ShiftListResponse:
        self._require_read()
        rows, total = self._repo.list_shifts(
            campus_id=campus_id,
            status=status,
            limit=limit,
            offset=offset,
        )
        return ShiftListResponse(
            items=[ShiftResponse.from_model(row) for row in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def create_shift(self, payload: ShiftCreateRequest) -> ShiftResponse:
        self._require_manage()
        campus = self._repo.get_campus(payload.campus_id)
        if campus is None:
            raise _not_found()
        if campus.status != "active":
            raise AppError(
                status_code=409,
                code="REFERENCE_CONFLICT",
                message="No se pueden crear jornadas en una sede inactiva.",
            )

        shift = Shift(
            institution_id=self._institution_id,
            campus_id=campus.id,
            name=payload.name,
            start_time=payload.start_time,
            end_time=payload.end_time,
            status="active",
        )
        try:
            self._repo.add_shift(shift)
            result = ShiftResponse.from_model(shift)
            self._db.commit()
        except IntegrityError as exc:
            self._db.rollback()
            if _sqlstate(exc) == "23505":
                raise _duplicate("Ya existe una jornada con ese nombre en la sede.") from exc
            raise
        return result

    def get_shift(self, shift_id: UUID) -> ShiftResponse:
        self._require_read()
        shift = self._repo.get_shift(shift_id)
        if shift is None:
            raise _not_found()
        return ShiftResponse.from_model(shift)

    def update_shift(self, shift_id: UUID, payload: ShiftPatchRequest) -> ShiftResponse:
        self._require_manage()
        shift = self._repo.get_shift(shift_id, for_update=True)
        if shift is None:
            raise _not_found()

        new_start = payload.start_time if payload.start_time is not None else shift.start_time
        new_end = payload.end_time if payload.end_time is not None else shift.end_time
        if new_end <= new_start:
            raise AppError(
                status_code=422,
                code="INVALID_INPUT",
                message="La hora de fin debe ser mayor que la hora de inicio.",
                details={"field": "end_time"},
            )

        for field_name in ("name", "start_time", "end_time", "status"):
            if field_name in payload.model_fields_set:
                setattr(shift, field_name, getattr(payload, field_name))

        try:
            self._db.flush()
            result = ShiftResponse.from_model(shift)
            self._db.commit()
        except IntegrityError as exc:
            self._db.rollback()
            if _sqlstate(exc) == "23505":
                raise _duplicate("Ya existe una jornada con ese nombre en la sede.") from exc
            raise
        return result

    def deactivate_shift(self, shift_id: UUID) -> None:
        self._require_manage()
        shift = self._repo.get_shift(shift_id, for_update=True)
        if shift is None:
            raise _not_found()
        shift.status = "inactive"
        self._db.commit()
