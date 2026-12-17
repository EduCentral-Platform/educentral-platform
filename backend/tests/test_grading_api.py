"""Pruebas de contrato HTTP y autorización para HU-013 (sin depender de Postgres)."""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from educentral.api.routes.grading import get_grading_service
from educentral.domain.auth import EffectiveGrant, InstitutionSummary, SessionProfile
from educentral.domain.grading import ComponentSpec, DateWindow
from educentral.main import create_app
from educentral.repositories.grading_repository import SchemeContext
from educentral.services.grading_service import GradingService


class _FakeGradingRepository:
    def __init__(self) -> None:
        self.institution_id = uuid4()
        self.scheme_id = uuid4()
        self.other_scheme_id = uuid4()
        self.group_id = uuid4()
        self.teacher_membership_id = uuid4()
        self.other_teacher_membership_id = uuid4()
        self.director_membership_id = uuid4()

        self.comp_taller = ComponentSpec(
            id=uuid4(),
            weight=Decimal("40"),
            required=True,
            position=1,
        )
        self.comp_examen = ComponentSpec(
            id=uuid4(),
            weight=Decimal("60"),
            required=True,
            position=2,
        )

        self.enrollment_complete = uuid4()
        self.enrollment_incomplete = uuid4()
        self.enrollment_ids = (self.enrollment_complete, self.enrollment_incomplete)

        self.user_memberships: dict[UUID, UUID] = {}
        self.director_memberships: set[tuple[UUID, UUID]] = {
            (self.director_membership_id, self.group_id)
        }

        self.schemes = {
            self.scheme_id: SchemeContext(
                scheme_id=self.scheme_id,
                institution_id=self.institution_id,
                version=2,
                precision=1,
                period_start=date(2026, 2, 1),
                period_end=date(2026, 4, 30),
                assignment_id=uuid4(),
                assignment_start=date(2026, 1, 15),
                assignment_end=None,
                group_id=self.group_id,
                teacher_membership_id=self.teacher_membership_id,
            ),
            self.other_scheme_id: SchemeContext(
                scheme_id=self.other_scheme_id,
                institution_id=self.institution_id,
                version=1,
                precision=1,
                period_start=date(2026, 2, 1),
                period_end=date(2026, 4, 30),
                assignment_id=uuid4(),
                assignment_start=date(2026, 1, 15),
                assignment_end=None,
                group_id=uuid4(),
                teacher_membership_id=self.other_teacher_membership_id,
            ),
        }

        self.grades: dict[UUID, dict[UUID, Decimal | None]] = {
            self.enrollment_complete: {
                self.comp_taller.id: Decimal("4.0"),
                self.comp_examen.id: Decimal("3.0"),
            },
            self.enrollment_incomplete: {
                self.comp_taller.id: Decimal("4.5"),
                self.comp_examen.id: None,
            },
        }

    def get_active_membership_id(self, *, user_id: UUID) -> UUID | None:
        return self.user_memberships.get(user_id)

    def get_scheme_context(self, scheme_id: UUID) -> SchemeContext | None:
        return self.schemes.get(scheme_id)

    def is_group_director_in_window(
        self,
        *,
        membership_id: UUID,
        group_id: UUID,
        window: DateWindow,
    ) -> bool:
        return (membership_id, group_id) in self.director_memberships

    def list_components(self, scheme_id: UUID) -> tuple[ComponentSpec, ...]:
        if scheme_id in self.schemes:
            return (self.comp_taller, self.comp_examen)
        return ()

    def list_eligible_enrollment_ids(
        self,
        *,
        group_id: UUID,
        window: DateWindow,
        limit: int,
        offset: int,
    ) -> tuple[tuple[UUID, ...], int]:
        if group_id != self.group_id:
            return (), 0
        return self.enrollment_ids[offset : offset + limit], len(self.enrollment_ids)

    def get_grades_for_enrollments(
        self,
        *,
        component_ids: Sequence[UUID],
        enrollment_ids: Sequence[UUID],
    ) -> dict[UUID, dict[UUID, Decimal | None]]:
        return {
            eid: {cid: self.grades.get(eid, {}).get(cid) for cid in component_ids}
            for eid in enrollment_ids
        }


def _make_actor(
    *,
    institution_id: UUID | None,
    grants: tuple[EffectiveGrant, ...],
    user_id: UUID | None = None,
) -> SessionProfile:
    insts = (
        (InstitutionSummary(id=institution_id, name="Colegio Demo"),)
        if institution_id is not None
        else ()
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


def _client_for(actor: SessionProfile, repo: _FakeGradingRepository) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_grading_service] = lambda: GradingService(
        db=None,
        actor=actor,
        repository=repo,
    )
    return TestClient(app)


def test_openapi_exposes_exact_results_path() -> None:
    app = create_app()
    schema = app.openapi()
    assert "/api/v1/grading-schemes/{id}/results" in schema["paths"]


def test_unauthenticated_request_returns_401() -> None:
    client = TestClient(create_app())
    response = client.get(f"/api/v1/grading-schemes/{uuid4()}/results")
    assert response.status_code == 401
    assert response.json()["code"] == "AUTH_REQUIRED"


def test_missing_institution_or_permission_returns_403() -> None:
    repo = _FakeGradingRepository()

    no_inst = _make_actor(
        institution_id=None, grants=(EffectiveGrant("grades.read", "institution"),)
    )
    resp_no_inst = _client_for(no_inst, repo).get(
        f"/api/v1/grading-schemes/{repo.scheme_id}/results"
    )
    assert resp_no_inst.status_code == 403
    assert resp_no_inst.json()["code"] == "INSTITUTION_REQUIRED"

    no_perm = _make_actor(
        institution_id=repo.institution_id,
        grants=(EffectiveGrant("attendance.read", "assignment"),),
    )
    resp_no_perm = _client_for(no_perm, repo).get(
        f"/api/v1/grading-schemes/{repo.scheme_id}/results"
    )
    assert resp_no_perm.status_code == 403
    assert resp_no_perm.json()["code"] == "FORBIDDEN"


def test_institution_scope_returns_cp13_and_cp14_with_pagination() -> None:
    repo = _FakeGradingRepository()
    actor = _make_actor(
        institution_id=repo.institution_id,
        grants=(EffectiveGrant("grades.read", "institution"),),
    )
    client = _client_for(actor, repo)

    response = client.get(f"/api/v1/grading-schemes/{repo.scheme_id}/results")
    assert response.status_code == 200
    assert response.json() == {
        "scheme_id": str(repo.scheme_id),
        "version": 2,
        "limit": 50,
        "offset": 0,
        "total": 2,
        "items": [
            {
                "enrollment_id": str(repo.enrollment_complete),
                "final_grade": "3.4",
                "status": "complete",
                "missing_required_component_ids": [],
            },
            {
                "enrollment_id": str(repo.enrollment_incomplete),
                "final_grade": None,
                "status": "incomplete",
                "missing_required_component_ids": [str(repo.comp_examen.id)],
            },
        ],
    }

    page_two = client.get(f"/api/v1/grading-schemes/{repo.scheme_id}/results?limit=1&offset=1")
    assert page_two.status_code == 200
    assert page_two.json()["total"] == 2
    assert len(page_two.json()["items"]) == 1
    assert page_two.json()["items"][0]["enrollment_id"] == str(repo.enrollment_incomplete)

    invalid_limit = client.get(f"/api/v1/grading-schemes/{repo.scheme_id}/results?limit=101")
    assert invalid_limit.status_code == 422
    assert invalid_limit.json()["code"] == "INVALID_INPUT"


def test_assignment_and_group_scopes_return_404_when_out_of_scope() -> None:
    repo = _FakeGradingRepository()

    teacher_user_id = uuid4()
    repo.user_memberships[teacher_user_id] = repo.teacher_membership_id
    teacher = _make_actor(
        user_id=teacher_user_id,
        institution_id=repo.institution_id,
        grants=(EffectiveGrant("grades.read", "assignment"),),
    )
    teacher_client = _client_for(teacher, repo)
    assert (
        teacher_client.get(f"/api/v1/grading-schemes/{repo.scheme_id}/results").status_code == 200
    )
    assert (
        teacher_client.get(f"/api/v1/grading-schemes/{repo.other_scheme_id}/results").status_code
        == 404
    )

    director_user_id = uuid4()
    repo.user_memberships[director_user_id] = repo.director_membership_id
    director = _make_actor(
        user_id=director_user_id,
        institution_id=repo.institution_id,
        grants=(EffectiveGrant("grades.read", "group"),),
    )
    director_client = _client_for(director, repo)
    assert (
        director_client.get(f"/api/v1/grading-schemes/{repo.scheme_id}/results").status_code == 200
    )
    assert (
        director_client.get(f"/api/v1/grading-schemes/{repo.other_scheme_id}/results").status_code
        == 404
    )

    assert director_client.get(f"/api/v1/grading-schemes/{uuid4()}/results").status_code == 404
