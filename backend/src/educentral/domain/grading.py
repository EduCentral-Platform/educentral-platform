"""Motor puro de cálculo de notas ponderadas y detección de faltantes (HU-013 / EDU-27).

Sin dependencias de HTTP ni de ORM para que pueda reutilizarse directamente en:
- HU-013: ``GET /api/v1/grading-schemes/{id}/results``
- HU-014: validación previa al cierre de periodo
- HU-015 / HU-016 / HU-017: dashboard, informes CSV y boletines PDF

Reglas aplicadas (Documento Maestro v1.0 §7.2):
- Toda la aritmética usa ``Decimal`` exacto; nunca ``float``.
- Una nota ausente (``None`` / ``NULL``) es faltante, jamás cero implícito.
- Si falta al menos un componente obligatorio (o el esquema no tiene componentes),
  el resultado es ``incomplete`` y ``final_grade`` es ``None``.
- Fórmula: ``SUM(nota * peso) / 100``, con redondeo ``ROUND_HALF_UP`` **solo al final**
  según ``grade_scales.precision`` (coherente con ``round(numeric, int)`` en PostgreSQL).
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Literal
from uuid import UUID

ONE_HUNDRED = Decimal("100")
ZERO = Decimal("0")

GradeStatus = Literal["complete", "incomplete"]

_QUANTIZERS: dict[int, Decimal] = {
    0: Decimal("1"),
    1: Decimal("0.1"),
    2: Decimal("0.01"),
}


@dataclass(frozen=True)
class DateWindow:
    """Intervalo civil cerrado [start, end] para evaluar elegibilidad."""

    start: date
    end: date


@dataclass(frozen=True)
class ComponentSpec:
    """Definición mínima de un componente ponderado dentro de un esquema."""

    id: UUID
    weight: Decimal
    required: bool
    position: int


@dataclass(frozen=True)
class EnrollmentGradeResult:
    """Resultado ponderado calculado para una matrícula específica."""

    enrollment_id: UUID
    final_grade: Decimal | None
    status: GradeStatus
    missing_required_component_ids: tuple[UUID, ...]


def compute_eligibility_window(
    *,
    period_start: date,
    period_end: date,
    assignment_start: date,
    assignment_end: date | None,
) -> DateWindow | None:
    """Calcula la intersección entre un periodo y una asignación docente.

    Devuelve ``None`` si ambos rangos no se superponen.
    """

    window_start = max(period_start, assignment_start)
    window_end = min(period_end, assignment_end) if assignment_end is not None else period_end
    if window_start > window_end:
        return None
    return DateWindow(start=window_start, end=window_end)


def round_final_grade(raw_value: Decimal, precision: int) -> Decimal:
    """Redondea la nota final una sola vez usando ``ROUND_HALF_UP``."""

    quantizer = _QUANTIZERS.get(precision)
    if quantizer is None:
        raise ValueError(f"La precisión de escala debe estar entre 0 y 2; recibido: {precision}")

    rounded = raw_value.quantize(quantizer, rounding=ROUND_HALF_UP)
    # Normaliza -0 / -0.0 / -0.00 a positivo para evitar signos espurios.
    if rounded == ZERO:
        return ZERO.quantize(quantizer)
    return rounded


def format_grade(value: Decimal, precision: int) -> str:
    """Serializa un ``Decimal`` ya redondeado como texto de punto fijo."""

    return f"{round_final_grade(value, precision):.{precision}f}"


def calculate_enrollment_result(
    *,
    enrollment_id: UUID,
    components: Sequence[ComponentSpec],
    grades_by_component: Mapping[UUID, Decimal | None],
    precision: int,
) -> EnrollmentGradeResult:
    """Calcula la nota final ponderada y los componentes obligatorios faltantes."""

    ordered_components = sorted(components, key=lambda item: (item.position, str(item.id)))
    missing_required = tuple(
        component.id
        for component in ordered_components
        if component.required and grades_by_component.get(component.id) is None
    )

    if not ordered_components or missing_required:
        return EnrollmentGradeResult(
            enrollment_id=enrollment_id,
            final_grade=None,
            status="incomplete",
            missing_required_component_ids=missing_required,
        )

    weighted_sum = ZERO
    for component in ordered_components:
        grade_value = grades_by_component.get(component.id)
        if grade_value is None:
            # Componente opcional sin nota: no se penaliza ni impide completar.
            continue
        weighted_sum += grade_value * component.weight

    raw_final = weighted_sum / ONE_HUNDRED
    final_grade = round_final_grade(raw_final, precision)
    return EnrollmentGradeResult(
        enrollment_id=enrollment_id,
        final_grade=final_grade,
        status="complete",
        missing_required_component_ids=(),
    )
