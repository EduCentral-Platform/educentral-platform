# Graph Report - educentral-platform  (2026-12-28)

## Corpus Check
- 167 files · ~75,848 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 1692 nodes · 4541 edges · 84 communities (59 shown, 25 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 387 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f62e5352`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- provision_team.py
- main.py
- test_auth_api.py
- with
- errors.py
- RoleService
- api
- schemas/organization.py
- auth_service.py
- EduCentral · Plataforma
- LoginRateLimiter
- organization.types.ts
- apiClient.ts
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- get_organization_service
- eslint.config.js
- HomePage.tsx
- scripts
- pull_request_template.md
- modelo-datos-edu10.md
- users.types.ts
- .prettierrc.json
- AssignmentsPage.tsx
- Backend de EduCentral
- RolesPage.tsx
- EDU-16-role-management.md
- UsersPage.tsx
- Frontend de EduCentral
- StudentRepository
- vite-env.d.ts
- educentral-api
- services/academics.py
- AcademicService
- vite.config.ts
- AppError
- LoginForm.tsx
- logo_storage.py
- routes/organization.py
- routes/academics.py
- sqlalchemy
- organization_service.py
- 3. Fases de Implementación
- tenant_isolation.py
- set_tenant_context
- isApiError
- AuthRepository
- OrganizationService
- devDependencies
- AGENTS.md
- react
- AcademicPage.tsx
- AcademicRepository
- models/__init__.py
- schemas/auth.py
- OrganizationPage.test.tsx
- @tanstack/react-query
- organizationActions
- domain/auth.py
- test_students.py
- react-router
- Props
- middleware.py
- useUsersSession
- get_academic_service
- routes/roles.py
- get_role_service
- rate_limit.py
- Campus
- _integrity_error
- AcademicYearList
- @types/node@^22.0.0
- typescript@~5.9.3

## God Nodes (most connected - your core abstractions)
1. `AcademicService` - 63 edges
2. `AppError` - 62 edges
3. `isApiError()` - 61 edges
4. `Settings` - 40 edges
5. `AuthService` - 37 edges
6. `OrganizationService` - 37 edges
7. `AcademicRepository` - 34 edges
8. `set_tenant_context()` - 33 edges
9. `@tanstack/react-query` - 31 edges
10. `Base` - 29 edges

## Surprising Connections (you probably didn't know these)
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `RequestIDMiddleware`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/middleware.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `User`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Permission`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py

## Import Cycles
- None detected.

## Communities (84 total, 25 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.14
Nodes (11): get_app_settings(), get_auth_service(), get_client_ip(), get_login_rate_limiter(), _clear_cookie(), get_csrf(), get_me(), login() (+3 more)

### Community 1 - "provision_team.py"
Cohesion: 0.08
Nodes (19): hash_password(), main(), MemberInput, NewInstitution, provision(), main(), seed_identity_demo(), SeedAccount (+11 more)

### Community 2 - "main.py"
Cohesion: 0.06
Nodes (25): health(), HealthResponse, check_database(), create_app(), base_catalogs(), build_app(), create_group(), db() (+17 more)

### Community 3 - "test_auth_api.py"
Cohesion: 0.11
Nodes (14): Settings, auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository (+6 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.22
Nodes (6): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error()

### Community 6 - "RoleService"
Cohesion: 0.21
Nodes (4): RoleView, RoleRepository, forbidden(), RoleService

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "schemas/organization.py"
Cohesion: 0.09
Nodes (12): CampusCreateRequest, CampusListResponse, CampusPatchRequest, _format_time(), InstitutionPatchRequest, ShiftCreateRequest, ShiftListResponse, ShiftPatchRequest (+4 more)

### Community 9 - "auth_service.py"
Cohesion: 0.08
Nodes (18): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), needs_password_rehash(), is_account_active() (+10 more)

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (21): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+13 more)

### Community 12 - "organization.types.ts"
Cohesion: 0.09
Nodes (33): COMMON_TIMEZONES, Props, institution, session, token, apiTimePattern, campusesSchema, campusInput() (+25 more)

### Community 13 - "apiClient.ts"
Cohesion: 0.23
Nodes (10): ApiErrorPayload, ApiRequestOptions, HttpMethod, QueryParamValue, API_BASE_URL, ApiError, apiRequest(), buildUrl() (+2 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.11
Nodes (37): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+29 more)

### Community 16 - "package.json"
Cohesion: 0.15
Nodes (12): recharts@^3.11.3, eslint@^10.17.0, prettier@^3.10.3, engines, node, name, private, type (+4 more)

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "HomePage.tsx"
Cohesion: 0.13
Nodes (17): getHealth(), Health, Access, HomePage(), Icon(), iconGraphics, IconName, LogoMark() (+9 more)

### Community 20 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format, format:check, lint, preview, test (+1 more)

### Community 21 - "pull_request_template.md"
Cohesion: 0.22
Nodes (8): Base de datos, Cambios, Checklist DoD, Evidencia, Historia, Objetivo, Pruebas, Seguridad

### Community 22 - "modelo-datos-edu10.md"
Cohesion: 0.22
Nodes (8): Archivo analítico futuro, Arquitectura y transacciones, Contratos API, Decisiones pendientes, Diagrama ER, Diccionario por entidad, Indicadores del MVP, Restricciones y reglas de aplicación

### Community 23 - "users.types.ts"
Cohesion: 0.10
Nodes (23): listRoles(), DialogProps, registrationSchema, RolesForm(), getMember(), membershipActions(), account, member (+15 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "AssignmentsPage.tsx"
Cohesion: 0.09
Nodes (36): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+28 more)

### Community 26 - "Backend de EduCentral"
Cohesion: 0.22
Nodes (7): Backend de EduCentral, Comandos, Configuración institucional, sedes y jornadas (HU-002 / EDU-15), Endpoints de autenticación (HU-001 / EDU-14), EDU-15 (HU-002) — API de Configuración Institucional, Sedes y Jornadas, Endpoints, Notas para Frontend (Alfredo)

### Community 28 - "RolesPage.tsx"
Cohesion: 0.11
Nodes (28): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+20 more)

### Community 30 - "UsersPage.tsx"
Cohesion: 0.28
Nodes (11): LogoutButton(), logout(), MemberDialog(), run(), RegistrationForm(), errorText(), listMembers(), requiresLogin() (+3 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.29
Nodes (6): Comandos, Configuración institucional · EDU-15 / HU-002, Frontend de EduCentral, Inicio de sesión, Landing pública, Roles y permisos · EDU-16 / EDU-50

### Community 34 - "StudentRepository"
Cohesion: 0.08
Nodes (21): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster() (+13 more)

### Community 41 - "services/academics.py"
Cohesion: 0.07
Nodes (23): AcademicYearCreate, AcademicYearPatch, format_weight(), GradeLevelCreate, GradeLevelList, GradeLevelPatch, GroupCreate, GroupList (+15 more)

### Community 42 - "AcademicService"
Cohesion: 0.16
Nodes (11): AcademicYear, GradeLevel, Group, Period, Subject, AcademicService, _invalid_input(), _not_found() (+3 more)

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "AppError"
Cohesion: 0.15
Nodes (6): AppError, _forbidden(), service(), test_does_not_delegate_wider_or_restricted_permission(), test_refuses_to_modify_system_role(), test_rejects_unknown_permission()

### Community 45 - "LoginForm.tsx"
Cohesion: 0.21
Nodes (14): csrfSchema, destination(), login(), loginErrors, loginSchema, credentials, profile, token (+6 more)

### Community 46 - "logo_storage.py"
Cohesion: 0.10
Nodes (9): _invalid_logo(), LocalLogoStorage, LogoStorageProtocol, ProcessedLogo, validate_and_reencode_logo(), _make_image_bytes(), test_accepts_and_reencodes_png_and_jpeg(), test_local_logo_storage_isolates_tenants_and_blocks_traversal() (+1 more)

### Community 47 - "routes/organization.py"
Cohesion: 0.18
Nodes (12): create_campus(), create_shift(), deactivate_campus(), deactivate_shift(), get_campus(), get_institution(), get_institution_logo(), get_shift() (+4 more)

### Community 48 - "routes/academics.py"
Cohesion: 0.17
Nodes (28): create_academic_year(), create_grade_level(), create_group(), create_period(), create_subject(), deactivate_academic_year(), deactivate_grade_level(), deactivate_group() (+20 more)

### Community 49 - "sqlalchemy"
Cohesion: 0.15
Nodes (7): upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), _enable_rls(), upgrade()

### Community 50 - "organization_service.py"
Cohesion: 0.16
Nodes (5): ShiftResponse, Shift, OrganizationRepository, _duplicate(), _sqlstate()

### Community 51 - "3. Fases de Implementación"
Cohesion: 0.25
Nodes (7): 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

### Community 52 - "tenant_isolation.py"
Cohesion: 0.09
Nodes (9): password(), _alembic(), test_legacy_student_groups_migration_preserves_history_and_downgrade(), test_personal_audit_scope_and_revocation(), intercept(), call(), check_panel(), login() (+1 more)

### Community 53 - "set_tenant_context"
Cohesion: 0.10
Nodes (20): set_tenant_context(), mailbox(), Team, seed_organization(), add_user(), catalog(), reject(), setup_tenant() (+12 more)

### Community 54 - "isApiError"
Cohesion: 0.18
Nodes (26): CampusDialog(), submit(), CampusesSection(), changeStatus(), Expired(), InstitutionForm(), submit(), LogoForm() (+18 more)

### Community 56 - "OrganizationService"
Cohesion: 0.20
Nodes (5): InstitutionResponse, _forbidden(), _not_found(), OrganizationService, _version_conflict()

### Community 57 - "devDependencies"
Cohesion: 0.17
Nodes (12): devDependencies, jsdom@^29.1.1, tailwindcss@^4.3.5, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.15, @types/react@^19.2.0, @types/react-dom@^19.2.0, jsdom (+4 more)

### Community 60 - "react"
Cohesion: 0.12
Nodes (10): Props, Props, ConfirmDialog(), Props, Campus, campusFormSchema, CampusFormValues, CampusInput (+2 more)

### Community 61 - "AcademicPage.tsx"
Cohesion: 0.10
Nodes (36): list(), message(), openPeriod(), options(), save(), academicYear, base, Catalog (+28 more)

### Community 63 - "models/__init__.py"
Cohesion: 0.20
Nodes (8): Base, AdminGuard, MembershipEvent, Enrollment, EnrollmentFields, EnrollmentHistory, InstitutionalRecord, Student

### Community 64 - "schemas/auth.py"
Cohesion: 0.12
Nodes (10): get_db(), CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MeResponse, MyInstitutionResponse, SwitchInstitutionRequest (+2 more)

### Community 65 - "OrganizationPage.test.tsx"
Cohesion: 0.14
Nodes (12): Institution, BackendOptions, baseInstitution, Call, Intercept, makeBackend(), managerSession, morningShift (+4 more)

### Community 66 - "@tanstack/react-query"
Cohesion: 0.10
Nodes (19): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, @tanstack/react-query@^5.108.7, zod@^4.6.7 (+11 more)

### Community 68 - "domain/auth.py"
Cohesion: 0.14
Nodes (9): EffectiveGrant, extract_unique_permission_codes(), InstitutionSummary, is_session_live(), select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active(), test_is_session_live() (+1 more)

### Community 69 - "test_students.py"
Cohesion: 0.11
Nodes (10): database_ok(), test_health_returns_503_when_database_is_down(), add_group(), db(), test_edu19_database_guards(), execute(), reject(), test_student_lifecycle() (+2 more)

### Community 70 - "react-router"
Cohesion: 0.15
Nodes (11): vitest@^4.1.12, App(), NotFoundPage(), LoginForm(), AcademicPanel(), LoginPage(), router, routes (+3 more)

### Community 73 - "useUsersSession"
Cohesion: 0.27
Nodes (8): Layout(), NavItem, navItems, useAssignmentsSession(), submit(), readSession(), accessFor(), useUsersSession()

### Community 75 - "routes/roles.py"
Cohesion: 0.26
Nodes (8): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput

### Community 77 - "rate_limit.py"
Cohesion: 0.14
Nodes (4): verify_dummy_password(), verify_password(), test_argon2id_hash_and_verify(), test_dummy_password_verification_does_not_raise()

### Community 78 - "Campus"
Cohesion: 0.26
Nodes (3): CampusResponse, Campus, _InstitutionalCatalog

### Community 79 - "_integrity_error"
Cohesion: 0.67
Nodes (3): _duplicate(), _integrity_error(), _sqlstate()

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 583 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppError` connect `AppError` to `errors.py`, `RoleService`, `auth_service.py`, `get_organization_service`, `StudentRepository`, `services/academics.py`, `AcademicService`, `logo_storage.py`, `routes/organization.py`, `routes/academics.py`, `organization_service.py`, `3. Fases de Implementación`, `OrganizationService`, `AcademicRepository`, `get_academic_service`, `routes/roles.py`, `get_role_service`, `_integrity_error`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `AcademicService` (e.g. with `AcademicYear` and `AcademicYearCreate`) actually correct?**
  _`AcademicService` has 29 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `routes/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14015151515151514 - nodes in this community are weakly interconnected._
- **Why does `Settings` connect `test_auth_api.py` to `routes/auth.py`, `main.py`, `auth_service.py`, `LoginRateLimiter`, `get_organization_service`, `routes/organization.py`, `routes/academics.py`, `AuthRepository`, `test_students.py`, `get_academic_service`, `routes/roles.py`, `get_role_service`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `AppError` (e.g. with `validate_and_reencode_logo()` and `StudentRepository`) actually correct?**
  _`AppError` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `provision_team.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08295625942684766 - nodes in this community are weakly interconnected._