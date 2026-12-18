"""Servicio de aplicación para consulta y exportación CSV de informes (HU-016)."""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from educentral.core.errors import AppError
from educentral.domain.auth import SessionProfile
from educentral.domain.reports import (
    MAX_EXPORT_ROWS,
    REPORTS_EXPORT_PERMISSION,
    REPORTS_READ_PERMISSION,
    AcademicReportRow,
    ReportFilters,
    ReportScopeSet,
    render_academic_report_csv,
    resolve_export_scopes,
    resolve_read_scopes,
)
from educentral.repositories.reports_repository import (
    AcademicReportRepository,
    AcademicReportRepositoryProtocol,
    ExportAuditRecord,
)


@dataclass(frozen=True)
class AcademicReportPage:
    """Página de filas del informe académico."""

    items: tuple[AcademicReportRow, ...]
    limit: int
    offset: int
    total: int


def _forbidden() -> AppError:
    return AppError(
        status_code=403,
        code="FORBIDDEN",
        message="La operación supera tus permisos.",
    )


class ReportsService:
    """Orquesta autorización por alcance, paginación, CSV seguro y auditoría."""

    def __init__(
        self,
        *,
        db: Session | None,
        actor: SessionProfile,
        repository: AcademicReportRepositoryProtocol | None = None,
    ) -> None:
        if actor.active_institution_id is None:
            raise AppError(
                status_code=403,
                code="INSTITUTION_REQUIRED",
                message="Selecciona una institución activa.",
            )

        self._actor = actor
        self._institution_id = actor.active_institution_id
        self._read_scopes_raw = {
            g.scope for g in actor.effective_grants if g.permission_code == REPORTS_READ_PERMISSION
        }
        self._export_scopes_raw = {
            g.scope
            for g in actor.effective_grants
            if g.permission_code == REPORTS_EXPORT_PERMISSION
        }

        if repository is not None:
            self._repo: AcademicReportRepositoryProtocol = repository
        else:
            if db is None:
                raise ValueError("Se requiere una sesión DB o un repositorio explícito.")
            self._repo = AcademicReportRepository(db, self._institution_id)

    def _resolve_membership_if_needed(self, scopes: ReportScopeSet):
        if scopes.institution:
            return None
        return self._repo.get_active_membership_id(user_id=self._actor.user_id)

    def get_academic_report(
        self,
        *,
        filters: ReportFilters,
        limit: int = 50,
        offset: int = 0,
    ) -> AcademicReportPage:
        """Devuelve el informe académico paginado según ``reports.read``."""

        scopes = resolve_read_scopes(self._read_scopes_raw)
        if not scopes.has_any:
            raise _forbidden()

        membership_id = self._resolve_membership_if_needed(scopes)
        if not scopes.institution and membership_id is None:
            return AcademicReportPage(items=(), limit=limit, offset=offset, total=0)

        items, total = self._repo.list_rows(
            scopes=scopes,
            membership_id=membership_id,
            filters=filters,
            limit=limit,
            offset=offset,
        )
        return AcademicReportPage(items=items, limit=limit, offset=offset, total=total)

    def export_academic_report_csv(
        self,
        *,
        filters: ReportFilters,
        request_id: str,
        max_rows: int = MAX_EXPORT_ROWS,
    ) -> str:
        """Genera el CSV UTF-8 neutralizado y audita la entrega (``report.export``).

        Exige **ambos** permisos ``reports.read`` y ``reports.export`` con al menos
        un alcance efectivo en común.
        """

        scopes = resolve_export_scopes(
            read_scopes=self._read_scopes_raw,
            export_scopes=self._export_scopes_raw,
        )
        if not scopes.has_any:
            raise _forbidden()

        membership_id = self._resolve_membership_if_needed(scopes)
        if not scopes.institution and membership_id is None:
            rows: tuple[AcademicReportRow, ...] = ()
        else:
            rows, _ = self._repo.list_rows(
                scopes=scopes,
                membership_id=membership_id,
                filters=filters,
                limit=max_rows,
                offset=0,
            )

        csv_payload = render_academic_report_csv(rows)
        self._repo.record_export_audit(
            ExportAuditRecord(
                institution_id=self._institution_id,
                actor_user_id=self._actor.user_id,
                request_id=request_id,
                row_count=len(rows),
                filters=filters.to_audit_dict(),
            )
        )
        return csv_payload
