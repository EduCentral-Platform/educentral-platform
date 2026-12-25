# Graph Report - app  (2026-12-25)

## Corpus Check
- 153 files · ~61,789 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 12, .woff 2, .example 1)

## Summary
- 1280 nodes · 3112 edges · 75 communities (55 shown, 20 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 176 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `69e83041`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- seed.py
- main.py
- test_auth_api.py
- with
- errors.py
- RoleService
- api
- main.tsx
- security.py
- EduCentral · Plataforma
- main.py
- organization.types.ts
- apiClient.ts
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- domain/auth.py
- eslint.config.js
- react-router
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
- routes/students.py
- vite-env.d.ts
- educentral-api
- AuthService
- models/__init__.py
- vite.config.ts
- pytest
- GradesPage.tsx
- auth_service.py
- deps.py
- health.py
- sqlalchemy
- ._resolve_live_session
- .check
- uuid
- set_tenant_context
- OrganizationPage.tsx
- SessionProfile
- useUsersSession
- devDependencies
- AGENTS.md
- isApiError
- provision_team.py
- zod
- Settings
- schemas/auth.py
- OrganizationPage.test.tsx
- LogoForm.tsx
- organizationActions
- @tanstack/react-query
- Props
- Props
- Props
- Props
- InstitutionForm.tsx
- LoginForm.test.tsx

## God Nodes (most connected - your core abstractions)
1. `isApiError()` - 63 edges
2. `Settings` - 33 edges
3. `AppError` - 33 edges
4. `AuthService` - 33 edges
5. `react` - 30 edges
6. `@tanstack/react-query` - 30 edges
7. `set_tenant_context()` - 27 edges
8. `react-router` - 25 edges
9. `Base` - 24 edges
10. `StudentRepository` - 22 edges

## Surprising Connections (you probably didn't know these)
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Institution`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `User`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py

## Import Cycles
- None detected.

## Communities (75 total, 20 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.25
Nodes (7): get_app_settings(), _clear_cookie(), get_csrf(), login(), logout(), _set_cookie(), switch_institution()

### Community 1 - "seed.py"
Cohesion: 0.17
Nodes (7): main(), seed_organization(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), Institution

### Community 2 - "main.py"
Cohesion: 0.08
Nodes (12): create_app(), test_admin_manages_custom_roles_in_active_institution(), database_ok(), test_health_returns_503_when_database_is_down(), add_group(), db(), test_edu19_database_guards(), execute() (+4 more)

### Community 3 - "test_auth_api.py"
Cohesion: 0.14
Nodes (13): auth_env(), override_service(), _FakeDb, _FakeSession, _FakeUser, _get_preauth_csrf(), _InMemoryAuthRepository, test_cp01_invalid_credentials_and_inactive_accounts_return_generic_error() (+5 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.07
Nodes (15): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error(), generate_request_id(), RequestIDMiddleware (+7 more)

### Community 6 - "RoleService"
Cohesion: 0.11
Nodes (16): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+8 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "main.tsx"
Cohesion: 0.26
Nodes (8): App(), Layout(), NavItem, navItems, NotFoundPage(), router, routes, react-router

### Community 9 - "security.py"
Cohesion: 0.12
Nodes (8): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), derive_session_csrf_token(), generate_opaque_token(), hash_token(), test_csrf_derivation_is_deterministic_and_bound_to_secret(), test_opaque_token_and_sha256_digest()

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (21): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+13 more)

### Community 12 - "organization.types.ts"
Cohesion: 0.11
Nodes (27): institution, session, token, apiTimePattern, campusesSchema, campusFormSchema, CampusFormValues, CampusInput (+19 more)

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
Cohesion: 0.18
Nodes (10): jsdom@^29.1.1, tailwindcss@^4.3.5, engines, node, name, private, type, version (+2 more)

### Community 17 - "domain/auth.py"
Cohesion: 0.12
Nodes (10): EffectiveGrant, extract_unique_permission_codes(), InstitutionSummary, is_account_active(), is_session_live(), select_initial_institution_id(), test_extract_unique_permission_codes_is_sorted_and_deduplicated(), test_is_account_active() (+2 more)

### Community 18 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0, eslint-config-prettier, @eslint/js (+4 more)

### Community 19 - "react-router"
Cohesion: 0.14
Nodes (16): getHealth(), Health, Access, HomePage(), Icon(), iconGraphics, IconName, LogoMark() (+8 more)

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
Nodes (22): listRoles(), DialogProps, registrationSchema, RolesForm(), getMember(), membershipActions(), account, member (+14 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "AssignmentsPage.tsx"
Cohesion: 0.09
Nodes (36): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+28 more)

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "RolesPage.tsx"
Cohesion: 0.11
Nodes (28): Props, RoleForm(), Catalog, Change, changeRole(), grant, input, Input (+20 more)

### Community 30 - "UsersPage.tsx"
Cohesion: 0.28
Nodes (11): LogoutButton(), logout(), MemberDialog(), run(), RegistrationForm(), errorText(), listMembers(), requiresLogin() (+3 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.29
Nodes (6): Comandos, Configuración institucional · EDU-15 / HU-002, Frontend de EduCentral, Inicio de sesión, Landing pública, Roles y permisos · EDU-16 / EDU-50

### Community 34 - "routes/students.py"
Cohesion: 0.08
Nodes (21): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster() (+13 more)

### Community 42 - "models/__init__.py"
Cohesion: 0.13
Nodes (16): Base, Membership, MembershipRole, Permission, AdminGuard, MembershipEvent, Campus, _InstitutionalCatalog (+8 more)

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "pytest"
Cohesion: 0.19
Nodes (10): test_shared_mailbox_rejected(), campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity(), test_does_not_delegate_wider_or_restricted_permission() (+2 more)

### Community 45 - "GradesPage.tsx"
Cohesion: 0.08
Nodes (46): vitest@^4.1.12, changes(), decimal, Grade, id, keyOf(), loadGrades(), record (+38 more)

### Community 46 - "auth_service.py"
Cohesion: 0.14
Nodes (9): needs_password_rehash(), verify_dummy_password(), verify_password(), IssuedPreauthCsrf, IssuedSession, _auth_invalid_error(), _utc_now(), test_argon2id_hash_and_verify() (+1 more)

### Community 47 - "deps.py"
Cohesion: 0.15
Nodes (5): get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), get_db_session()

### Community 48 - "health.py"
Cohesion: 0.14
Nodes (4): health(), HealthResponse, check_database(), _postgres_available()

### Community 49 - "sqlalchemy"
Cohesion: 0.18
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 50 - "._resolve_live_session"
Cohesion: 0.23
Nodes (3): AuthSession, _auth_required_error(), _csrf_invalid_error()

### Community 52 - "uuid"
Cohesion: 0.12
Nodes (7): password(), test_personal_audit_scope_and_revocation(), intercept(), call(), check_panel(), login(), run()

### Community 53 - "set_tenant_context"
Cohesion: 0.26
Nodes (9): set_tenant_context(), add_user(), catalog(), reject(), setup_tenant(), test_deactivation_revokes_only_local_session(), test_identity_and_cross_tenant_roles(), test_last_admin() (+1 more)

### Community 54 - "OrganizationPage.tsx"
Cohesion: 0.30
Nodes (11): Expired(), getInstitution(), listCampuses(), listShifts(), organizationKeys(), requiresLogin(), InstitutionSummary, Notice() (+3 more)

### Community 55 - "SessionProfile"
Cohesion: 0.28
Nodes (3): get_me(), MeResponse, SessionProfile

### Community 56 - "useUsersSession"
Cohesion: 0.52
Nodes (4): useAssignmentsSession(), readSession(), accessFor(), useUsersSession()

### Community 57 - "devDependencies"
Cohesion: 0.15
Nodes (13): devDependencies, eslint@^10.17.0, prettier@^3.10.3, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@~5.9.3, eslint (+5 more)

### Community 60 - "isApiError"
Cohesion: 0.24
Nodes (15): CampusDialog(), submit(), CampusesSection(), changeStatus(), ConfirmDialog(), Props, organizationErrorText(), Campus (+7 more)

### Community 61 - "provision_team.py"
Cohesion: 0.15
Nodes (8): hash_password(), mailbox(), main(), MemberInput, NewInstitution, provision(), Team, test_team_provisioning()

### Community 62 - "zod"
Cohesion: 0.18
Nodes (11): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+3 more)

### Community 63 - "Settings"
Cohesion: 0.14
Nodes (4): get_role_service(), Settings, AuthService, test_seed_is_idempotent_and_auth_flow_persists_in_postgres()

### Community 64 - "schemas/auth.py"
Cohesion: 0.19
Nodes (7): CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MyInstitutionResponse, SwitchInstitutionRequest, Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)

### Community 65 - "OrganizationPage.test.tsx"
Cohesion: 0.13
Nodes (13): Institution, Shift, BackendOptions, baseInstitution, Call, Intercept, makeBackend(), managerSession (+5 more)

### Community 66 - "LogoForm.tsx"
Cohesion: 0.21
Nodes (9): formatBytes(), LogoForm(), submit(), Props, institutionLogoUrl(), logoErrorText(), logoFormSchema, LogoFormValues (+1 more)

### Community 68 - "@tanstack/react-query"
Cohesion: 0.47
Nodes (3): NON_RETRYABLE_STATUSES, queryClient, @tanstack/react-query

### Community 73 - "InstitutionForm.tsx"
Cohesion: 0.19
Nodes (10): COMMON_TIMEZONES, InstitutionForm(), submit(), Props, institutionFormSchema, InstitutionFormValues, institutionFormValues(), InstitutionUpdate (+2 more)

### Community 74 - "LoginForm.test.tsx"
Cohesion: 0.40
Nodes (4): @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.15, @testing-library/react, @testing-library/user-event

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 478 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AuthService` connect `Settings` to `routes/auth.py`, `test_auth_api.py`, `RoleService`, `security.py`, `main.py`, `routes/students.py`, `AuthService`, `auth_service.py`, `deps.py`, `._resolve_live_session`, `SessionProfile`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08199643493761141 - nodes in this community are weakly interconnected._
- **Why does `isApiError()` connect `isApiError` to `organization.types.ts`, `apiClient.ts`, `AttendanceReviewPage.tsx`, `users.types.ts`, `AssignmentsPage.tsx`, `RolesPage.tsx`, `UsersPage.tsx`, `GradesPage.tsx`, `OrganizationPage.tsx`, `LogoForm.tsx`, `@tanstack/react-query`, `InstitutionForm.tsx`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `AppError` (e.g. with `StudentRepository` and `AuthService`) actually correct?**
  _`AppError` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_auth_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13763440860215054 - nodes in this community are weakly interconnected._