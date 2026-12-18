"""Pruebas unitarias de dominio, CSV injection y alcances de informes (HU-016)."""

from decimal import Decimal
from uuid import UUID

import pytest

from educentral.domain.reports import (
    AcademicReportRow,
    ReportScopeSet,
    format_report_grade,
    neutralize_csv_cell,
    render_academic_report_csv,
    resolve_export_scopes,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("=SUM(A1:A2)", "'=SUM(A1:A2)"),
        ("+1+2", "'+1+2"),
        ("-1+2", "'-1+2"),
        ("@SUM(1)", "'@SUM(1)"),
        ("\t=1", "'\t=1"),
        ("\r=1", "'\r=1"),
        ("   =cmd|' /C calc'!A0", "'   =cmd|' /C calc'!A0"),
        ("3.4", "3.4"),
        ("Ana Acosta", "Ana Acosta"),
        ("", ""),
        (None, ""),
    ],
)
def test_neutralize_csv_cell_prevents_formula_injection(raw: object, expected: str) -> None:
    assert neutralize_csv_cell(raw) == expected


def test_resolve_export_scopes_computes_safe_intersection() -> None:
    assert resolve_export_scopes(
        read_scopes=("institution",),
        export_scopes=("institution",),
    ) == ReportScopeSet(institution=True, group=True, assignment=True)

    assert resolve_export_scopes(
        read_scopes=("institution",),
        export_scopes=("assignment",),
    ) == ReportScopeSet(institution=False, group=False, assignment=True)

    assert resolve_export_scopes(
        read_scopes=("assignment",),
        export_scopes=("institution",),
    ) == ReportScopeSet(institution=False, group=False, assignment=True)

    assert resolve_export_scopes(
        read_scopes=("group",),
        export_scopes=("group",),
    ) == ReportScopeSet(institution=False, group=True, assignment=False)

    assert (
        resolve_export_scopes(
            read_scopes=("group",),
            export_scopes=("assignment",),
        ).has_any
        is False
    )

    assert (
        resolve_export_scopes(
            read_scopes=("institution",),
            export_scopes=(),
        ).has_any
        is False
    )


def test_format_report_grade_and_render_csv() -> None:
    assert format_report_grade(None, 1) is None
    assert format_report_grade(Decimal("3.45"), 1) == "3.5"
    assert format_report_grade(Decimal("3.4"), 2) == "3.40"
    assert format_report_grade(Decimal("-0.001"), 2) == "0.00"

    rows = (
        AcademicReportRow(
            enrollment_id=UUID("11111111-1111-4111-8111-111111111111"),
            assignment_id=UUID("22222222-2222-4222-8222-222222222222"),
            period_id=UUID("33333333-3333-4333-8333-333333333333"),
            final_grade=Decimal("3.4"),
            scale_precision=1,
            attendance_confirmed=10,
            attendance_present_or_late=9,
            pending_required_grades=0,
        ),
        AcademicReportRow(
            enrollment_id=UUID("44444444-4444-4444-8444-444444444444"),
            assignment_id=UUID("22222222-2222-4222-8222-222222222222"),
            period_id=UUID("33333333-3333-4333-8333-333333333333"),
            final_grade=None,
            scale_precision=1,
            attendance_confirmed=8,
            attendance_present_or_late=7,
            pending_required_grades=1,
        ),
    )

    csv_text = render_academic_report_csv(rows)
    lines = csv_text.split("\r\n")
    assert lines[0] == (
        "enrollment_id,assignment_id,period_id,final_grade,"
        "attendance_confirmed,attendance_present_or_late,pending_required_grades"
    )
    assert lines[1] == (
        "11111111-1111-4111-8111-111111111111,"
        "22222222-2222-4222-8222-222222222222,"
        "33333333-3333-4333-8333-333333333333,"
        "3.4,10,9,0"
    )
    assert lines[2] == (
        "44444444-4444-4444-8444-444444444444,"
        "22222222-2222-4222-8222-222222222222,"
        "33333333-3333-4333-8333-333333333333,"
        ",8,7,1"
    )
