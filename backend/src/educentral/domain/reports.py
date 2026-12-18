"""Reglas de dominio y serialización CSV segura para informes académicos (HU-016 / EDU-30)."""

import csv
import io
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

REPORTS_READ_PERMISSION = "reports.read"
REPORTS_EXPORT_PERMISSION = "reports.export"
ALLOWED_REPORT_SCOPES = frozenset({"institution", "assignment", "group"})

MAX_EXPORT_ROWS = 10_000

CSV_HEADERS: tuple[str, ...] = (
    "enrollment_id",
    "assignment_id",
    "period_id",
    "final_grade",
    "attendance_confirmed",
    "attendance_present_or_late",
    "pending_required_grades",
)

# Prefijos peligrosos que hojas de cálculo (Excel/Calc) interpretan como fórmulas.
_FORMULA_PREFIXES: tuple[str, ...] = ("=", "+", "-", "@", "\t", "\r", "\n")

_QUANTIZERS: dict[int, Decimal] = {
    0: Decimal("1"),
    1: Decimal("0.1"),
    2: Decimal("0.01"),
}


@dataclass(frozen=True)
class ReportScopeSet:
    """Alcances efectivos ya resueltos para filtrar consultas de informes."""

    institution: bool = False
    group: bool = False
    assignment: bool = False

    @property
    def has_any(self) -> bool:
        """Indica si el actor cuenta con al menos un alcance válido."""

        return self.institution or self.group or self.assignment


@dataclass(frozen=True)
class ReportFilters:
    """Filtros opcionales para ``/reports/academic`` y ``/reports/academic/export``."""

    period_id: UUID | None = None
    campus_id: UUID | None = None
    shift_id: UUID | None = None
    group_id: UUID | None = None
    assignment_id: UUID | None = None

    def to_audit_dict(self) -> dict[str, str]:
        """Serializa únicamente los filtros activos como UUIDs en texto (sin PII)."""

        raw = {
            "period_id": self.period_id,
            "campus_id": self.campus_id,
            "shift_id": self.shift_id,
            "group_id": self.group_id,
            "assignment_id": self.assignment_id,
        }
        return {key: str(value) for key, value in raw.items() if value is not None}


@dataclass(frozen=True)
class AcademicReportRow:
    """Fila consolidada de informe académico alineada con OpenAPI 3.1."""

    enrollment_id: UUID
    assignment_id: UUID
    period_id: UUID
    final_grade: Decimal | None
    scale_precision: int
    attendance_confirmed: int
    attendance_present_or_late: int
    pending_required_grades: int


def resolve_read_scopes(granted_scopes: Iterable[str]) -> ReportScopeSet:
    """Convierte los alcances concedidos de ``reports.read`` en un conjunto tipado."""

    scopes = set(granted_scopes).intersection(ALLOWED_REPORT_SCOPES)
    return ReportScopeSet(
        institution="institution" in scopes,
        group="group" in scopes,
        assignment="assignment" in scopes,
    )


def resolve_export_scopes(
    *,
    read_scopes: Iterable[str],
    export_scopes: Iterable[str],
) -> ReportScopeSet:
    """Calcula la intersección efectiva entre ``reports.read`` y ``reports.export``.

    Un alcance ``institution`` cubre ``group`` y ``assignment``; de este modo un
    usuario con lectura institucional y exportación solo por asignación únicamente
    puede exportar sus propias asignaciones.
    """

    read = resolve_read_scopes(read_scopes)
    export = resolve_read_scopes(export_scopes)
    if not read.has_any or not export.has_any:
        return ReportScopeSet()

    return ReportScopeSet(
        institution=read.institution and export.institution,
        group=(read.institution or read.group) and (export.institution or export.group),
        assignment=(read.institution or read.assignment)
        and (export.institution or export.assignment),
    )


def format_report_grade(value: Decimal | None, precision: int) -> str | None:
    """Formatea ``final_grade`` como texto decimal consistente con la escala."""

    if value is None:
        return None
    quantizer = _QUANTIZERS.get(precision, Decimal("0.1"))
    rounded = value.quantize(quantizer, rounding=ROUND_HALF_UP)
    if rounded == Decimal("0"):
        rounded = Decimal("0").quantize(quantizer)
    return f"{rounded:.{precision}f}"


def neutralize_csv_cell(value: object) -> str:
    """Neutraliza CSV injection prefijando ``'`` si la celda inicia como fórmula."""

    if value is None:
        return ""
    text = str(value)
    if not text:
        return ""
    stripped = text.lstrip(" ")
    if text.startswith(_FORMULA_PREFIXES) or stripped.startswith(_FORMULA_PREFIXES):
        return f"'{text}"
    return text


def render_academic_report_csv(rows: Sequence[AcademicReportRow]) -> str:
    """Serializa las filas del informe en CSV UTF-8 (RFC 4180) sin fórmulas."""

    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(CSV_HEADERS)

    for row in rows:
        formatted_grade = format_report_grade(row.final_grade, row.scale_precision)
        values = (
            row.enrollment_id,
            row.assignment_id,
            row.period_id,
            "" if formatted_grade is None else formatted_grade,
            row.attendance_confirmed,
            row.attendance_present_or_late,
            row.pending_required_grades,
        )
        writer.writerow([neutralize_csv_cell(item) for item in values])

    return buffer.getvalue()
