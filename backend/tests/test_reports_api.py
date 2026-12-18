"""Pruebas de contrato HTTP, permisos y exportación CSV para HU-016 (CP20)."""

import csv
import io
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from educentral.api.routes.reports import get_reports_service
from educentral.domain.auth import EffectiveGrant, InstitutionSummary, SessionProfile
from educentral.domain.reports import AcademicReportRow, ReportFilters, ReportScopeSet
from educentral.main import create_app
from educentral.repositories.reports_repository import ExportAuditRecord
from educentral.services.reports_service import ReportsService


@dataclass(frozen=True)
class _StoredRow:
    row: AcademicReportRow
    teacher_membership_id: UUID
    group_id: UUID
    campus_id: UUID


class _FakeAcademicReportRepository:
    def __init__(self) -> None:
        self.institution_id = uuid4()
        self.teacher_membership_id = uuid4()
        self.other_teacher_membership_id = uuid4()
        self.group_a = uuid4()
        self.group_b = uuid4()
        self.campus_id = uuid4()
        self.period_id = uuid4()
        self.assignment_own = uuid4()
        self.assignment_other = uuid4()

        self.user_memberships: dict[UUID, UUID] = {}
        self.audit_events: list[ExportAuditRecord] = []

        self.rows: tuple[_StoredRow, ...] = (
            _StoredRow(
                row=AcademicReportRow(
                    enrollment_id=uuid4(),
                    assignment_id=self.assignment_own,
                    period_id=self.period_id,
                    final_grade=Decimal("4.20"),
                    scale_precision=2,
                    attendance_confirmed=10,
                    attendance_present_or_late=10,
                    pending_required_grades=0,
                ),
                teacher_membership_id=self.teacher_membership_id,
                group_id=self.group_a,
                campus_id=self.campus_id,
            ),
            _StoredRow(
                row=AcademicReportRow(
                    enrollment_id=uuid4(),
                    assignment_id=self.assignment_other,
                    period_id=self.period_id,
                    final_grade=Decimal("3.10"),
                    scale_precision=2,
                    attendance_confirmed=10,
                    attendance_present_or_late=8,
                    pending_required_grades=0,
                ),
                teacher_membership_id=self.other_teacher_membership_id,
                group_id=self.group_b,
                campus_id=self.campus_id,
            ),
        )

    def get_active_membership_id(self, *, user_id: UUID) -> UUID | None:
        return self.user_memberships.get(user_id)

    def list_rows(
        self,
        *,
        scopes: ReportScopeSet,
        membership_id: UUID | None,
        filters: ReportFilters,
        limit: int,
        offset: int,
    ) -> tuple[tuple[AcademicReportRow, ...], int]:
        matched: list[AcademicReportRow] = []
        for item in self.rows:
            if filters.period_id and item.row.period_id != filters.period_id:
                continue
            if filters.campus_id and item.campus_id != filters.campus_id:
                continue
            if filters.group_id and item.group_id != filters.group_id:
                continue
            if filters.assignment_id and item.row.assignment_id != filters.assignment_id:
                continue
            if scopes.institution or (
                scopes.assignment and item.teacher_membership_id == membership_id
            ):
                matched.append(item.row)
        return tuple(matched[offset : offset + limit]), len(matched)

    def record_export_audit(self, entry: ExportAuditRecord) -> None:
        self.audit_events.append(entry)


def _make_actor(
    *,
    institution_id: UUID | None,
    grants: tuple[EffectiveGrant, ...],
    user_id: UUID | None = None,
) -> SessionProfile:
    insts = (
        (InstitutionSummary(id=institution_id, name="Demo"),) if institution_id is not None else ()
    )
    return SessionProfile(
        user_id=user_id or uuid4(),
        full_name="Usuario Demo",
        email="usuario@demo.educentral.edu.co",
        active_institution_id=institution_id,
        institutions=insts,
        permission_codes=tuple(sorted({g.permission_code for g in grants})),
        csrf_token="a" * 43,
        effective_grants=grants,
    )


def _client_for(actor: SessionProfile, repo: _FakeAcademicReportRepository) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_reports_service] = lambda: ReportsService(
        db=None,
        actor=actor,
        repository=repo,
    )
    return TestClient(app)


def test_openapi_exposes_report_paths() -> None:
    paths = create_app().openapi()["paths"]
    assert "/api/v1/reports/academic" in paths
    assert "/api/v1/reports/academic/export" in paths


def test_unauthenticated_and_missing_institution_or_permissions() -> None:
    anon = TestClient(create_app())
    assert anon.get("/api/v1/reports/academic").status_code == 401
    assert anon.get("/api/v1/reports/academic/export").status_code == 401

    repo = _FakeAcademicReportRepository()
    no_inst = _make_actor(
        institution_id=None,
        grants=(EffectiveGrant("reports.read", "institution"),),
    )
    assert _client_for(no_inst, repo).get("/api/v1/reports/academic").status_code == 403

    read_only = _make_actor(
        institution_id=repo.institution_id,
        grants=(EffectiveGrant("reports.read", "institution"),),
    )
    read_client = _client_for(read_only, repo)
    assert read_client.get("/api/v1/reports/academic").status_code == 200
    assert read_client.get("/api/v1/reports/academic/export").status_code == 403

    export_only = _make_actor(
        institution_id=repo.institution_id,
        grants=(EffectiveGrant("reports.export", "institution"),),
    )
    assert _client_for(export_only, repo).get("/api/v1/reports/academic/export").status_code == 403


def test_cp20_teacher_export_is_scoped_and_audited() -> None:
    repo = _FakeAcademicReportRepository()
    teacher_user_id = uuid4()
    repo.user_memberships[teacher_user_id] = repo.teacher_membership_id

    teacher = _make_actor(
        user_id=teacher_user_id,
        institution_id=repo.institution_id,
        grants=(
            EffectiveGrant("reports.read", "assignment"),
            EffectiveGrant("reports.export", "assignment"),
        ),
    )
    client = _client_for(teacher, repo)

    # Lectura JSON: solo ve su propia asignación.
    list_resp = client.get("/api/v1/reports/academic")
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["total"] == 1
    assert body["items"][0]["assignment_id"] == str(repo.assignment_own)
    assert body["items"][0]["final_grade"] == "4.20"

    # Exportación CSV: solo su asignación, headers seguros y auditoría registrada.
    export_resp = client.get(
        "/api/v1/reports/academic/export",
        params={"period_id": str(repo.period_id)},
        headers={"X-Request-Id": "req_cp20_export"},
    )
    assert export_resp.status_code == 200
    assert export_resp.headers["content-type"].startswith("text/csv")
    assert "attachment" in export_resp.headers["content-disposition"]
    assert export_resp.headers["cache-control"] == "private, no-store"

    parsed = list(csv.reader(io.StringIO(export_resp.text)))
    assert len(parsed) == 2  # encabezado + 1 fila propia
    assert parsed[1][1] == str(repo.assignment_own)
    assert parsed[1][3] == "4.20"

    assert len(repo.audit_events) == 1
    audit = repo.audit_events[0]
    assert audit.actor_user_id == teacher_user_id
    assert audit.request_id == "req_cp20_export"
    assert audit.row_count == 1
    assert audit.filters == {"period_id": str(repo.period_id)}


def test_mixed_scope_restricts_export_and_validates_pagination() -> None:
    repo = _FakeAcademicReportRepository()
    user_id = uuid4()
    repo.user_memberships[user_id] = repo.teacher_membership_id

    # Puede leer toda la institución (2 filas), pero solo exportar su asignación (1 fila).
    mixed = _make_actor(
        user_id=user_id,
        institution_id=repo.institution_id,
        grants=(
            EffectiveGrant("reports.read", "institution"),
            EffectiveGrant("reports.export", "assignment"),
        ),
    )
    client = _client_for(mixed, repo)

    assert client.get("/api/v1/reports/academic?limit=1&offset=0").json()["total"] == 2
    assert len(client.get("/api/v1/reports/academic?limit=1&offset=1").json()["items"]) == 1
    assert client.get("/api/v1/reports/academic?limit=101").status_code == 422

    csv_rows = list(csv.reader(io.StringIO(client.get("/api/v1/reports/academic/export").text)))
    assert len(csv_rows) == 2
    assert csv_rows[1][1] == str(repo.assignment_own)
