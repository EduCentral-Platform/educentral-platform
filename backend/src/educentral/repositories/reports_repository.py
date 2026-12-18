"""Repositorio SQL parametrizado de informes académicos y auditoría CSV (EDU-30).

Consulta directamente el esquema canónico de ``static/edu10/modelo-oltp.sql``
aplicando aislamiento multiinstitucional (``set_tenant_context`` + filtro explícito
por ``institution_id``) y control de alcance en SQL (``institution``, ``group``,
``assignment``). No depende de migraciones propias para evitar colisiones con las
ramas de datos de ``EDU-21``, ``EDU-27`` y asistencia.
"""

import json
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Protocol
from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from educentral.database import set_tenant_context
from educentral.domain.reports import (
    AcademicReportRow,
    ReportFilters,
    ReportScopeSet,
)
from educentral.models.identity import Membership

REQUIRED_REPORT_TABLES: tuple[str, ...] = (
    "academic_periods",
    "groups",
    "shifts",
    "students",
    "enrollments",
    "teaching_assignments",
    "group_directors",
    "grade_scales",
    "grading_schemes",
    "grading_components",
    "grade_records",
    "class_sessions",
    "attendance_records",
)

_REPORT_BASE_CTE = """
WITH scoped_pairs AS (
    SELECT
        e.institution_id,
        e.id AS enrollment_id,
        ta.id AS assignment_id,
        ap.id AS period_id,
        st.last_name,
        st.first_name,
        e.start_date AS enrollment_start_date,
        ap.start_date AS period_start_date,
        GREATEST(ap.start_date, ta.start_date) AS window_start,
        LEAST(ap.end_date, COALESCE(ta.end_date, ap.end_date)) AS window_end
    FROM enrollments e
    JOIN groups g
      ON g.institution_id = e.institution_id
     AND g.id = e.group_id
    JOIN shifts sh
      ON sh.institution_id = g.institution_id
     AND sh.id = g.shift_id
    JOIN students st
      ON st.institution_id = e.institution_id
     AND st.id = e.student_id
    JOIN teaching_assignments ta
      ON ta.institution_id = g.institution_id
     AND ta.group_id = g.id
    JOIN academic_periods ap
      ON ap.institution_id = g.institution_id
     AND ap.academic_year_id = g.academic_year_id
     AND ap.status <> 'inactive'
    WHERE e.institution_id = CAST(:institution_id AS uuid)
      AND (CAST(:period_id AS uuid) IS NULL OR ap.id = CAST(:period_id AS uuid))
      AND (CAST(:campus_id AS uuid) IS NULL OR sh.campus_id = CAST(:campus_id AS uuid))
      AND (CAST(:shift_id AS uuid) IS NULL OR sh.id = CAST(:shift_id AS uuid))
      AND (CAST(:group_id AS uuid) IS NULL OR g.id = CAST(:group_id AS uuid))
      AND (CAST(:assignment_id AS uuid) IS NULL OR ta.id = CAST(:assignment_id AS uuid))
      AND GREATEST(ap.start_date, ta.start_date)
          <= LEAST(ap.end_date, COALESCE(ta.end_date, ap.end_date))
      AND e.start_date <= LEAST(ap.end_date, COALESCE(ta.end_date, ap.end_date))
      AND (
          e.end_date IS NULL
          OR e.end_date >= GREATEST(ap.start_date, ta.start_date)
      )
      AND (
          CAST(:allow_institution AS boolean)
          OR (
              CAST(:allow_assignment AS boolean)
              AND ta.teacher_membership_id = CAST(:membership_id AS uuid)
          )
          OR (
              CAST(:allow_group AS boolean)
              AND EXISTS (
                  SELECT 1
                  FROM group_directors gd
                  WHERE gd.institution_id = g.institution_id
                    AND gd.group_id = g.id
                    AND gd.membership_id = CAST(:membership_id AS uuid)
                    AND gd.start_date <= LEAST(ap.end_date, COALESCE(ta.end_date, ap.end_date))
                    AND (
                        gd.end_date IS NULL
                        OR gd.end_date >= GREATEST(ap.start_date, ta.start_date)
                    )
              )
          )
      )
),
grade_agg AS (
    SELECT
        sp.enrollment_id,
        sp.assignment_id,
        sp.period_id,
        COALESCE(sc.precision, 1) AS scale_precision,
        COUNT(gc.id) AS component_count,
        COUNT(gc.id) FILTER (WHERE gc.required AND gr.value IS NULL) AS pending_required_grades,
        COALESCE(
            SUM(gr.value * gc.weight) FILTER (WHERE gr.value IS NOT NULL),
            0::numeric
        ) AS weighted_sum
    FROM scoped_pairs sp
    LEFT JOIN grading_schemes gs
      ON gs.institution_id = sp.institution_id
     AND gs.period_id = sp.period_id
     AND gs.assignment_id = sp.assignment_id
    LEFT JOIN grade_scales sc
      ON sc.institution_id = gs.institution_id
     AND sc.id = gs.scale_id
    LEFT JOIN grading_components gc
      ON gc.institution_id = gs.institution_id
     AND gc.scheme_id = gs.id
    LEFT JOIN grade_records gr
      ON gr.institution_id = gc.institution_id
     AND gr.component_id = gc.id
     AND gr.enrollment_id = sp.enrollment_id
    GROUP BY sp.enrollment_id, sp.assignment_id, sp.period_id, sc.precision
),
attendance_agg AS (
    SELECT
        sp.enrollment_id,
        sp.assignment_id,
        sp.period_id,
        COUNT(ar.id) AS attendance_confirmed,
        COUNT(ar.id) FILTER (WHERE ar.status IN ('present', 'late')) AS attendance_present_or_late
    FROM scoped_pairs sp
    LEFT JOIN class_sessions cs
      ON cs.institution_id = sp.institution_id
     AND cs.assignment_id = sp.assignment_id
     AND cs.status = 'completed'
     AND cs.session_date BETWEEN sp.window_start AND sp.window_end
    LEFT JOIN attendance_records ar
      ON ar.institution_id = cs.institution_id
     AND ar.session_id = cs.id
     AND ar.enrollment_id = sp.enrollment_id
    GROUP BY sp.enrollment_id, sp.assignment_id, sp.period_id
)
"""

_COUNT_QUERY = _REPORT_BASE_CTE + "\nSELECT COUNT(*) FROM scoped_pairs"

_SELECT_QUERY = (
    _REPORT_BASE_CTE
    + """
SELECT
    sp.enrollment_id,
    sp.assignment_id,
    sp.period_id,
    CASE
        WHEN ga.component_count = 0 OR ga.pending_required_grades > 0
            THEN NULL::numeric
        ELSE ROUND(ga.weighted_sum / 100::numeric, ga.scale_precision)
    END AS final_grade,
    ga.scale_precision,
    COALESCE(aa.attendance_confirmed, 0) AS attendance_confirmed,
    COALESCE(aa.attendance_present_or_late, 0) AS attendance_present_or_late,
    COALESCE(ga.pending_required_grades, 0) AS pending_required_grades
FROM scoped_pairs sp
JOIN grade_agg ga
  ON ga.enrollment_id = sp.enrollment_id
 AND ga.assignment_id = sp.assignment_id
 AND ga.period_id = sp.period_id
JOIN attendance_agg aa
  ON aa.enrollment_id = sp.enrollment_id
 AND aa.assignment_id = sp.assignment_id
 AND aa.period_id = sp.period_id
ORDER BY
    sp.period_start_date ASC,
    sp.last_name ASC,
    sp.first_name ASC,
    sp.enrollment_start_date ASC,
    sp.enrollment_id ASC,
    sp.assignment_id ASC,
    sp.period_id ASC
LIMIT :limit
OFFSET :offset
"""
)


@dataclass(frozen=True)
class ExportAuditRecord:
    """Datos mínimos registrados en ``audit_log`` al exportar un CSV."""

    institution_id: UUID
    actor_user_id: UUID
    request_id: str
    row_count: int
    filters: dict[str, str]


class AcademicReportRepositoryProtocol(Protocol):
    """Contrato de lectura de informes y auditoría de exportación."""

    def get_active_membership_id(self, *, user_id: UUID) -> UUID | None: ...

    def list_rows(
        self,
        *,
        scopes: ReportScopeSet,
        membership_id: UUID | None,
        filters: ReportFilters,
        limit: int,
        offset: int,
    ) -> tuple[tuple[AcademicReportRow, ...], int]: ...

    def record_export_audit(self, entry: ExportAuditRecord) -> None: ...


class AcademicReportRepository:
    """Implementación PostgreSQL para informes académicos (EDU-30)."""

    def __init__(self, db: Session, institution_id: UUID) -> None:
        self._db = db
        self._institution_id = institution_id
        set_tenant_context(db, institution_id)

    def get_active_membership_id(self, *, user_id: UUID) -> UUID | None:
        """Devuelve el ID de membresía activa del usuario en el tenant actual."""

        stmt = select(Membership.id).where(
            Membership.institution_id == self._institution_id,
            Membership.user_id == user_id,
            Membership.status == "active",
        )
        return self._db.scalar(stmt)

    def list_rows(
        self,
        *,
        scopes: ReportScopeSet,
        membership_id: UUID | None,
        filters: ReportFilters,
        limit: int,
        offset: int,
    ) -> tuple[tuple[AcademicReportRow, ...], int]:
        """Consulta filas consolidadas con orden estable y paginación por offset."""

        set_tenant_context(self._db, self._institution_id)
        params: dict[str, Any] = {
            "institution_id": str(self._institution_id),
            "membership_id": str(membership_id) if membership_id is not None else None,
            "allow_institution": scopes.institution,
            "allow_group": scopes.group,
            "allow_assignment": scopes.assignment,
            "period_id": str(filters.period_id) if filters.period_id else None,
            "campus_id": str(filters.campus_id) if filters.campus_id else None,
            "shift_id": str(filters.shift_id) if filters.shift_id else None,
            "group_id": str(filters.group_id) if filters.group_id else None,
            "assignment_id": str(filters.assignment_id) if filters.assignment_id else None,
            "limit": limit,
            "offset": offset,
        }

        total = int(self._db.scalar(text(_COUNT_QUERY), params) or 0)
        if total == 0:
            return (), 0

        rows = self._db.execute(text(_SELECT_QUERY), params).all()
        items = tuple(
            AcademicReportRow(
                enrollment_id=row.enrollment_id,
                assignment_id=row.assignment_id,
                period_id=row.period_id,
                final_grade=Decimal(row.final_grade) if row.final_grade is not None else None,
                scale_precision=int(row.scale_precision),
                attendance_confirmed=int(row.attendance_confirmed),
                attendance_present_or_late=int(row.attendance_present_or_late),
                pending_required_grades=int(row.pending_required_grades),
            )
            for row in rows
        )
        return items, total

    def record_export_audit(self, entry: ExportAuditRecord) -> None:
        """Inserta el evento ``report.export`` en ``audit_log`` (esquema EDU-10)."""

        set_tenant_context(self._db, entry.institution_id)
        metadata = {"row_count": entry.row_count, "filters": entry.filters}
        self._db.execute(
            text(
                """
                INSERT INTO audit_log (
                    institution_id,
                    actor_user_id,
                    action,
                    entity_type,
                    entity_id,
                    result,
                    request_id,
                    metadata
                )
                VALUES (
                    CAST(:institution_id AS uuid),
                    CAST(:actor_user_id AS uuid),
                    'report.export',
                    'academic_report',
                    NULL,
                    'success',
                    :request_id,
                    CAST(:metadata AS jsonb)
                )
                """
            ),
            {
                "institution_id": str(entry.institution_id),
                "actor_user_id": str(entry.actor_user_id),
                "request_id": entry.request_id[:64],
                "metadata": json.dumps(metadata),
            },
        )
        self._db.commit()
