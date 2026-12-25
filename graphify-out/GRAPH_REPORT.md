# Graph Report - educentral-platform  (2026-12-25)

## Corpus Check
- 154 files · ~63,984 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 1434 nodes · 3558 edges · 80 communities (57 shown, 23 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 244 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8a9db565`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- role_service.py
- main.py
- test_auth_api.py
- with
- errors.py
- RoleService
- api
- schemas/organization.py
- security.py
- EduCentral · Plataforma
- LoginRateLimiter
- organization.types.ts
- apiClient.ts
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- deps.py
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
- .login
- auth_service.py
- vite.config.ts
- pytest
- LoginForm.tsx
- logo_storage.py
- routes/organization.py
- routes/students.py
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
- @tanstack/react-query
- provision_team.py
- dependencies
- Settings
- schemas/auth.py
- OrganizationPage.test.tsx
- LogoForm.tsx
- organizationActions
- domain/auth.py
- Props
- Props
- Props
- Props
- Props
- DialogProps
- routes/roles.py
- seed.py
- rate_limit.py
- Shift
- AppError

## God Nodes (most connected - your core abstractions)
1. `isApiError()` - 59 edges
2. `AppError` - 48 edges
3. `OrganizationService` - 37 edges
4. `Settings` - 37 edges
5. `AuthService` - 35 edges
6. `set_tenant_context()` - 29 edges
7. `@tanstack/react-query` - 28 edges
8. `react` - 27 edges
9. `Base` - 24 edges
10. `react-router` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Membership`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py

## Import Cycles
- None detected.

## Communities (80 total, 23 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.18
Nodes (10): get_app_settings(), get_client_ip(), _clear_cookie(), get_csrf(), get_me(), login(), logout(), _set_cookie() (+2 more)

### Community 1 - "role_service.py"
Cohesion: 0.10
Nodes (17): Base, Membership, MembershipRole, Permission, Role, RolePermission, User, AdminGuard (+9 more)

### Community 2 - "main.py"
Cohesion: 0.05
Nodes (20): health(), HealthResponse, check_database(), create_app(), _postgres_available(), test_admin_manages_custom_roles_in_active_institution(), test_seed_is_idempotent_and_auth_flow_persists_in_postgres(), database_ok() (+12 more)

### Community 3 - "test_auth_api.py"
Cohesion: 0.13
Nodes (14): InstitutionSummary, auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository (+6 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.12
Nodes (7): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error(), generate_request_id()

### Community 6 - "RoleService"
Cohesion: 0.19
Nodes (4): SessionProfile, forbidden(), RoleService, service()

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "schemas/organization.py"
Cohesion: 0.10
Nodes (11): CampusCreateRequest, CampusListResponse, CampusPatchRequest, _format_time(), InstitutionPatchRequest, ShiftCreateRequest, ShiftPatchRequest, _strip_optional() (+3 more)

### Community 9 - "security.py"
Cohesion: 0.15
Nodes (8): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), test_csrf_derivation_is_deterministic_and_bound_to_secret(), test_opaque_token_and_sha256_digest()

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (21): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+13 more)

### Community 12 - "organization.types.ts"
Cohesion: 0.10
Nodes (32): COMMON_TIMEZONES, listShifts(), institution, session, token, apiTimePattern, campusesSchema, campusFormSchema (+24 more)

### Community 13 - "apiClient.ts"
Cohesion: 0.18
Nodes (14): getHealth(), Health, useHealthQuery(), ApiErrorPayload, ApiRequestOptions, HttpMethod, QueryParamValue, api (+6 more)

### Community 14 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 15 - "AttendanceReviewPage.tsx"
Cohesion: 0.11
Nodes (37): AuditEvent, details(), errorText(), history(), path(), readAttendance(), submit(), data (+29 more)

### Community 16 - "package.json"
Cohesion: 0.18
Nodes (10): jsdom@^29.1.1, typescript@~5.9.3, engines, node, name, private, type, version (+2 more)

### Community 17 - "deps.py"
Cohesion: 0.12
Nodes (6): get_auth_service(), get_db(), get_login_rate_limiter(), get_organization_service(), get_role_service(), get_db_session()

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "HomePage.tsx"
Cohesion: 0.09
Nodes (24): @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.15, vitest@^4.1.12, App(), NotFoundPage(), Access, HomePage(), Icon() (+16 more)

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
Nodes (26): listRoles(), rolesQuery(), MemberDialog(), run(), RegistrationForm(), registrationSchema, RolesForm(), errorText() (+18 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "AssignmentsPage.tsx"
Cohesion: 0.09
Nodes (37): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+29 more)

### Community 26 - "Backend de EduCentral"
Cohesion: 0.22
Nodes (7): Backend de EduCentral, Comandos, Configuración institucional, sedes y jornadas (HU-002 / EDU-15), Endpoints de autenticación (HU-001 / EDU-14), EDU-15 (HU-002) — API de Configuración Institucional, Sedes y Jornadas, Endpoints, Notas para Frontend (Alfredo)

### Community 28 - "RolesPage.tsx"
Cohesion: 0.11
Nodes (27): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+19 more)

### Community 30 - "UsersPage.tsx"
Cohesion: 0.20
Nodes (14): Layout(), NavItem, navItems, useAssignmentsSession(), LogoutButton(), logout(), listMembers(), readSession() (+6 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.29
Nodes (6): Comandos, Configuración institucional · EDU-15 / HU-002, Frontend de EduCentral, Inicio de sesión, Landing pública, Roles y permisos · EDU-16 / EDU-50

### Community 34 - "StudentRepository"
Cohesion: 0.15
Nodes (5): missing(), StudentRepository, invalid(), merge(), Roster

### Community 41 - ".login"
Cohesion: 0.13
Nodes (3): needs_password_rehash(), IssuedSession, _auth_invalid_error()

### Community 42 - "auth_service.py"
Cohesion: 0.22
Nodes (4): AuthSession, _auth_required_error(), _csrf_invalid_error(), _utc_now()

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "pytest"
Cohesion: 0.14
Nodes (12): catalog(), test_shared_mailbox_rejected(), campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity() (+4 more)

### Community 45 - "LoginForm.tsx"
Cohesion: 0.15
Nodes (18): csrfSchema, destination(), login(), loginErrors, loginSchema, credentials, profile, token (+10 more)

### Community 46 - "logo_storage.py"
Cohesion: 0.10
Nodes (9): _invalid_logo(), LocalLogoStorage, LogoStorageProtocol, ProcessedLogo, validate_and_reencode_logo(), _make_image_bytes(), test_accepts_and_reencodes_png_and_jpeg(), test_local_logo_storage_isolates_tenants_and_blocks_traversal() (+1 more)

### Community 47 - "routes/organization.py"
Cohesion: 0.15
Nodes (14): create_campus(), create_shift(), deactivate_campus(), deactivate_shift(), get_campus(), get_institution(), get_institution_logo(), get_shift() (+6 more)

### Community 48 - "routes/students.py"
Cohesion: 0.17
Nodes (15): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster_detail() (+7 more)

### Community 49 - "sqlalchemy"
Cohesion: 0.18
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 50 - "organization_service.py"
Cohesion: 0.14
Nodes (5): CampusResponse, Campus, OrganizationRepository, _duplicate(), _sqlstate()

### Community 51 - "3. Fases de Implementación"
Cohesion: 0.13
Nodes (8): RequestIDMiddleware, 1. Objetivo y Criterios de Aceptación, 2. Hallazgo previo importante (Modelo de datos), 3. Fases de Implementación, 4. Checklist de Seguimiento, Fase 1 — Dependencias, configuración y núcleo transversal (Backend), Fase 4 — Pruebas, Calidad y Evidencia (Backend DoD), Plan de Acción — [HU-001 / EDU-14] Implementar autenticación y cierre de sesión

### Community 52 - "tenant_isolation.py"
Cohesion: 0.11
Nodes (9): password(), session(), test_personal_audit_scope_and_revocation(), intercept(), intercept(), call(), check_panel(), login() (+1 more)

### Community 53 - "set_tenant_context"
Cohesion: 0.16
Nodes (9): set_tenant_context(), seed_organization(), add_user(), reject(), setup_tenant(), test_deactivation_revokes_only_local_session(), test_identity_and_cross_tenant_roles(), test_last_admin() (+1 more)

### Community 54 - "isApiError"
Cohesion: 0.23
Nodes (22): CampusDialog(), submit(), CampusesSection(), changeStatus(), Expired(), InstitutionForm(), submit(), getInstitution() (+14 more)

### Community 56 - "OrganizationService"
Cohesion: 0.19
Nodes (6): InstitutionResponse, ShiftListResponse, _forbidden(), _not_found(), OrganizationService, _version_conflict()

### Community 57 - "devDependencies"
Cohesion: 0.15
Nodes (13): devDependencies, eslint@^10.17.0, prettier@^3.10.3, tailwindcss@^4.3.5, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, eslint (+5 more)

### Community 60 - "@tanstack/react-query"
Cohesion: 0.19
Nodes (11): ConfirmDialog(), Props, fromApiTime(), Shift, shiftRange(), ShiftDialog(), useModalDialog(), NON_RETRYABLE_STATUSES (+3 more)

### Community 61 - "provision_team.py"
Cohesion: 0.15
Nodes (8): hash_password(), mailbox(), main(), MemberInput, NewInstitution, provision(), Team, test_team_provisioning()

### Community 62 - "dependencies"
Cohesion: 0.18
Nodes (11): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+3 more)

### Community 64 - "schemas/auth.py"
Cohesion: 0.17
Nodes (8): CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MeResponse, MyInstitutionResponse, SwitchInstitutionRequest, Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)

### Community 65 - "OrganizationPage.test.tsx"
Cohesion: 0.14
Nodes (12): Campus, BackendOptions, baseInstitution, Call, Intercept, makeBackend(), managerSession, morningShift (+4 more)

### Community 66 - "LogoForm.tsx"
Cohesion: 0.19
Nodes (10): formatBytes(), LogoForm(), submit(), Props, institutionLogoUrl(), logoErrorText(), logoFormSchema, LogoFormValues (+2 more)

### Community 68 - "domain/auth.py"
Cohesion: 0.12
Nodes (10): EffectiveGrant, extract_unique_permission_codes(), is_account_active(), is_session_live(), IssuedPreauthCsrf, select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active() (+2 more)

### Community 75 - "routes/roles.py"
Cohesion: 0.25
Nodes (9): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+1 more)

### Community 76 - "seed.py"
Cohesion: 0.19
Nodes (6): main(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), Institution

### Community 77 - "rate_limit.py"
Cohesion: 0.14
Nodes (4): verify_dummy_password(), verify_password(), test_argon2id_hash_and_verify(), test_dummy_password_verification_does_not_raise()

### Community 78 - "Shift"
Cohesion: 0.29
Nodes (3): ShiftResponse, _InstitutionalCatalog, Shift

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 523 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppError` connect `AppError` to `routes/auth.py`, `role_service.py`, `errors.py`, `RoleService`, `deps.py`, `StudentRepository`, `.login`, `auth_service.py`, `pytest`, `logo_storage.py`, `routes/organization.py`, `routes/students.py`, `organization_service.py`, `3. Fases de Implementación`, `AuthRepository`, `OrganizationService`, `routes/roles.py`, `Shift`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `AppError` (e.g. with `validate_and_reencode_logo()` and `StudentRepository`) actually correct?**
  _`AppError` has 11 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `role_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10204081632653061 - nodes in this community are weakly interconnected._
- **Why does `Settings` connect `Settings` to `routes/auth.py`, `main.py`, `test_auth_api.py`, `deps.py`, `.login`, `auth_service.py`, `routes/organization.py`, `routes/roles.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `OrganizationService` (e.g. with `CampusCreateRequest` and `CampusListResponse`) actually correct?**
  _`OrganizationService` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05454545454545454 - nodes in this community are weakly interconnected._