"""Pruebas unitarias del motor de cálculo ponderado (HU-013 / CP13 y CP14)."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from educentral.domain.grading import (
    ComponentSpec,
    DateWindow,
    calculate_enrollment_result,
    compute_eligibility_window,
    format_grade,
    round_final_grade,
)


def test_cp13_weighted_example_returns_3_4() -> None:
    taller = ComponentSpec(id=uuid4(), weight=Decimal("40"), required=True, position=1)
    examen = ComponentSpec(id=uuid4(), weight=Decimal("60"), required=True, position=2)
    enrollment_id = uuid4()

    result_p1 = calculate_enrollment_result(
        enrollment_id=enrollment_id,
        components=(taller, examen),
        grades_by_component={taller.id: Decimal("4.0"), examen.id: Decimal("3.0")},
        precision=1,
    )
    assert result_p1.status == "complete"
    assert result_p1.final_grade == Decimal("3.4")
    assert result_p1.missing_required_component_ids == ()
    assert format_grade(result_p1.final_grade, 1) == "3.4"

    result_p2 = calculate_enrollment_result(
        enrollment_id=enrollment_id,
        components=(taller, examen),
        grades_by_component={taller.id: Decimal("4.00"), examen.id: Decimal("3.00")},
        precision=2,
    )
    assert result_p2.final_grade == Decimal("3.40")
    assert format_grade(result_p2.final_grade, 2) == "3.40"

    result_p0 = calculate_enrollment_result(
        enrollment_id=enrollment_id,
        components=(taller, examen),
        grades_by_component={taller.id: Decimal("4"), examen.id: Decimal("3")},
        precision=0,
    )
    assert result_p0.final_grade == Decimal("3")
    assert format_grade(result_p0.final_grade, 0) == "3"


def test_cp14_missing_required_component_is_incomplete_never_zero() -> None:
    c1 = ComponentSpec(id=uuid4(), weight=Decimal("40"), required=True, position=1)
    c2 = ComponentSpec(id=uuid4(), weight=Decimal("60"), required=True, position=2)
    enrollment_id = uuid4()

    # Ausente por completo y explícitamente None deben comportarse igual.
    absent = calculate_enrollment_result(
        enrollment_id=enrollment_id,
        components=(c1, c2),
        grades_by_component={c1.id: Decimal("4.0")},
        precision=1,
    )
    assert absent.status == "incomplete"
    assert absent.final_grade is None
    assert absent.missing_required_component_ids == (c2.id,)

    explicit_null = calculate_enrollment_result(
        enrollment_id=enrollment_id,
        components=(c2, c1),  # desordenado a propósito para validar orden por posición
        grades_by_component={c1.id: None, c2.id: None},
        precision=1,
    )
    assert explicit_null.status == "incomplete"
    assert explicit_null.final_grade is None
    assert explicit_null.missing_required_component_ids == (c1.id, c2.id)


def test_explicit_zero_is_valid_grade_not_missing() -> None:
    c1 = ComponentSpec(id=uuid4(), weight=Decimal("40"), required=True, position=1)
    c2 = ComponentSpec(id=uuid4(), weight=Decimal("60"), required=True, position=2)

    result = calculate_enrollment_result(
        enrollment_id=uuid4(),
        components=(c1, c2),
        grades_by_component={c1.id: Decimal("0.0"), c2.id: Decimal("5.0")},
        precision=1,
    )
    assert result.status == "complete"
    assert result.final_grade == Decimal("3.0")


def test_optional_missing_component_does_not_block_completion() -> None:
    required_comp = ComponentSpec(id=uuid4(), weight=Decimal("80"), required=True, position=1)
    optional_comp = ComponentSpec(id=uuid4(), weight=Decimal("20"), required=False, position=2)

    result = calculate_enrollment_result(
        enrollment_id=uuid4(),
        components=(required_comp, optional_comp),
        grades_by_component={required_comp.id: Decimal("5.0")},
        precision=1,
    )
    assert result.status == "complete"
    assert result.final_grade == Decimal("4.0")
    assert result.missing_required_component_ids == ()


def test_empty_scheme_is_incomplete() -> None:
    result = calculate_enrollment_result(
        enrollment_id=uuid4(),
        components=(),
        grades_by_component={},
        precision=1,
    )
    assert result.status == "incomplete"
    assert result.final_grade is None
    assert result.missing_required_component_ids == ()


def test_no_intermediate_rounding_and_half_up_precision() -> None:
    # 3.33 * 33.33% + 3.33 * 33.33% + 3.33 * 33.34% = 3.33 exacto con Decimal.
    c1 = ComponentSpec(id=uuid4(), weight=Decimal("33.33"), required=True, position=1)
    c2 = ComponentSpec(id=uuid4(), weight=Decimal("33.33"), required=True, position=2)
    c3 = ComponentSpec(id=uuid4(), weight=Decimal("33.34"), required=True, position=3)

    exact = calculate_enrollment_result(
        enrollment_id=uuid4(),
        components=(c1, c2, c3),
        grades_by_component={
            c1.id: Decimal("3.33"),
            c2.id: Decimal("3.33"),
            c3.id: Decimal("3.33"),
        },
        precision=2,
    )
    assert exact.final_grade == Decimal("3.33")

    # ROUND_HALF_UP consistente con PostgreSQL round(numeric, int).
    assert round_final_grade(Decimal("3.45"), 1) == Decimal("3.5")
    assert round_final_grade(Decimal("3.44"), 1) == Decimal("3.4")
    assert round_final_grade(Decimal("2.5"), 0) == Decimal("3")
    assert format_grade(Decimal("-0.001"), 2) == "0.00"

    with pytest.raises(ValueError, match="precisión"):
        round_final_grade(Decimal("3.5"), 3)


def test_compute_eligibility_window() -> None:
    window = compute_eligibility_window(
        period_start=date(2026, 2, 1),
        period_end=date(2026, 4, 30),
        assignment_start=date(2026, 3, 1),
        assignment_end=None,
    )
    assert window == DateWindow(start=date(2026, 3, 1), end=date(2026, 4, 30))

    disjoint = compute_eligibility_window(
        period_start=date(2026, 2, 1),
        period_end=date(2026, 4, 30),
        assignment_start=date(2026, 5, 1),
        assignment_end=date(2026, 6, 30),
    )
    assert disjoint is None
