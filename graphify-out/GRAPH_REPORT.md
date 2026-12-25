# Graph Report - app  (2026-12-25)

## Corpus Check
- 153 files · ~61,571 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 12, .woff 2, .example 1)

## Summary
- 1273 nodes · 3090 edges · 69 communities (47 shown, 22 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 176 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a13edee8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- seed.py
- test_edu19_database_guards
- test_auth_api.py
- with
- errors.py
- RoleService
- api
- react-router
- security.py
- EduCentral · Plataforma
- main.py
- organization.types.ts
- auth_service.py
- compilerOptions
- AttendanceReviewPage.tsx
- package.json
- RolesPage.tsx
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
- MemberDialog.tsx
- Frontend de EduCentral
- routes/students.py
- vite-env.d.ts
- educentral-api
- AuthService
- models/__init__.py
- vite.config.ts
- pytest
- GradesPage.tsx
- roster
- database.py
- sqlalchemy
- uuid
- set_tenant_context
- isApiError
- database_ok
- devDependencies
- AGENTS.md
- react
- provision_team.py
- zod
- schemas/auth.py
- OrganizationPage.tsx
- LogoForm.tsx
- organizationActions
- Props
- Props
- Props
- Props
- InstitutionForm.tsx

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
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `Permission`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py

## Import Cycles
- None detected.

## Communities (69 total, 22 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.10
Nodes (15): get_app_settings(), get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), _clear_cookie(), get_csrf(), get_me() (+7 more)

### Community 1 - "seed.py"
Cohesion: 0.11
Nodes (14): hash_password(), main(), seed_identity_demo(), SeedAccount, _upsert_institution(), _upsert_role(), AuthSession, Institution (+6 more)

### Community 2 - "test_edu19_database_guards"
Cohesion: 0.67
Nodes (3): test_edu19_database_guards(), execute(), reject()

### Community 3 - "test_auth_api.py"
Cohesion: 0.08
Nodes (22): EffectiveGrant, extract_unique_permission_codes(), InstitutionSummary, is_session_live(), select_initial_institution_id(), auth_env(), override_service(), _FakeDb (+14 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "errors.py"
Cohesion: 0.07
Nodes (15): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error(), generate_request_id(), RequestIDMiddleware (+7 more)

### Community 6 - "RoleService"
Cohesion: 0.13
Nodes (10): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), RoleInput, RoleView, RoleRepository (+2 more)

### Community 7 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "react-router"
Cohesion: 0.26
Nodes (8): App(), Layout(), NavItem, navItems, NotFoundPage(), router, routes, react-router

### Community 9 - "security.py"
Cohesion: 0.08
Nodes (10): _derive_hmac_token(), derive_preauth_csrf_token(), generate_opaque_token(), needs_password_rehash(), verify_dummy_password(), verify_password(), test_argon2id_hash_and_verify(), test_csrf_derivation_is_deterministic_and_bound_to_secret() (+2 more)

### Community 10 - "EduCentral · Plataforma"
Cohesion: 0.09
Nodes (21): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+13 more)

### Community 12 - "organization.types.ts"
Cohesion: 0.11
Nodes (30): COMMON_TIMEZONES, institution, session, token, apiTimePattern, campusesSchema, campusFormSchema, CampusInput (+22 more)

### Community 13 - "auth_service.py"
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
Nodes (10): jsdom@^29.1.1, typescript@~5.9.3, engines, node, name, private, type, version (+2 more)

### Community 17 - "RolesPage.tsx"
Cohesion: 0.30
Nodes (12): LogoutButton(), logout(), RoleForm(), changeRole(), message(), Deactivate(), Expired(), RoleList() (+4 more)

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
Cohesion: 0.13
Nodes (21): useAssignmentsSession(), listRoles(), readSession(), account, member, session, token, accessFor() (+13 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "AssignmentsPage.tsx"
Cohesion: 0.07
Nodes (55): assignmentActions(), assignmentErrorText(), getAssignment(), listAssignments(), listGroups(), listSubjects(), listTeacherMemberships(), readAll() (+47 more)

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "RolesPage.tsx"
Cohesion: 0.11
Nodes (19): Props, Catalog, Change, grant, input, Input, labels, permissions (+11 more)

### Community 30 - "MemberDialog.tsx"
Cohesion: 0.13
Nodes (14): rolesQuery(), DialogProps, MemberDialog(), run(), RegistrationForm(), registrationSchema, RolesForm(), errorText() (+6 more)

### Community 31 - "Frontend de EduCentral"
Cohesion: 0.29
Nodes (6): Comandos, Configuración institucional · EDU-15 / HU-002, Frontend de EduCentral, Inicio de sesión, Landing pública, Roles y permisos · EDU-16 / EDU-50

### Community 34 - "routes/students.py"
Cohesion: 0.09
Nodes (20): change(), create_student(), deactivate(), detail(), enroll(), enrollment(), enrollments(), roster_detail() (+12 more)

### Community 41 - "AuthService"
Cohesion: 0.07
Nodes (14): AppError, constant_time_equals(), derive_session_csrf_token(), hash_token(), is_account_active(), IssuedPreauthCsrf, IssuedSession, SessionProfile (+6 more)

### Community 42 - "models/__init__.py"
Cohesion: 0.13
Nodes (14): seed_organization(), Base, Permission, AdminGuard, MembershipEvent, Campus, _InstitutionalCatalog, Shift (+6 more)

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 44 - "pytest"
Cohesion: 0.15
Nodes (11): campus(), catalogs(), reject(), test_catalogs_and_brand(), test_forced_row_security(), test_integrity(), service(), test_does_not_delegate_wider_or_restricted_permission() (+3 more)

### Community 45 - "GradesPage.tsx"
Cohesion: 0.11
Nodes (23): @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.15, vitest@^4.1.12, csrfSchema, destination(), login(), loginErrors, loginSchema (+15 more)

### Community 48 - "database.py"
Cohesion: 0.06
Nodes (11): health(), HealthResponse, Grant, PermissionView, check_database(), create_app(), _postgres_available(), test_admin_manages_custom_roles_in_active_institution() (+3 more)

### Community 49 - "sqlalchemy"
Cohesion: 0.18
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 52 - "uuid"
Cohesion: 0.11
Nodes (9): password(), session(), test_personal_audit_scope_and_revocation(), intercept(), intercept(), call(), check_panel(), login() (+1 more)

### Community 53 - "set_tenant_context"
Cohesion: 0.20
Nodes (10): set_tenant_context(), add_user(), catalog(), reject(), setup_tenant(), test_deactivation_revokes_only_local_session(), test_identity_and_cross_tenant_roles(), test_last_admin() (+2 more)

### Community 54 - "isApiError"
Cohesion: 0.28
Nodes (17): submit(), changeStatus(), InstitutionForm(), submit(), submit(), listShifts(), logoErrorText(), organizationErrorText() (+9 more)

### Community 57 - "devDependencies"
Cohesion: 0.15
Nodes (13): devDependencies, eslint@^10.17.0, prettier@^3.10.3, tailwindcss@^4.3.5, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, eslint (+5 more)

### Community 60 - "react"
Cohesion: 0.20
Nodes (13): CampusDialog(), CampusesSection(), ConfirmDialog(), Props, organizationKeys(), Campus, CampusFormValues, campusInput() (+5 more)

### Community 61 - "provision_team.py"
Cohesion: 0.16
Nodes (7): mailbox(), main(), MemberInput, NewInstitution, provision(), Team, test_team_provisioning()

### Community 62 - "zod"
Cohesion: 0.18
Nodes (11): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+3 more)

### Community 64 - "schemas/auth.py"
Cohesion: 0.17
Nodes (8): CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MeResponse, MyInstitutionResponse, SwitchInstitutionRequest, Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)

### Community 65 - "OrganizationPage.tsx"
Cohesion: 0.10
Nodes (21): Expired(), getInstitution(), listCampuses(), InstitutionSummary, Notice(), OrganizationPage(), BackendOptions, baseInstitution (+13 more)

### Community 66 - "LogoForm.tsx"
Cohesion: 0.24
Nodes (6): formatBytes(), LogoForm(), Props, institutionLogoUrl(), Institution, LogoFormValues

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 476 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `isApiError()` connect `isApiError` to `organization.types.ts`, `auth_service.py`, `AttendanceReviewPage.tsx`, `RolesPage.tsx`, `users.types.ts`, `AssignmentsPage.tsx`, `RolesPage.tsx`, `MemberDialog.tsx`, `GradesPage.tsx`, `react`, `OrganizationPage.tsx`, `LogoForm.tsx`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `routes/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09693877551020408 - nodes in this community are weakly interconnected._
- **Why does `AuthService` connect `AuthService` to `routes/auth.py`, `test_auth_api.py`, `main.py`, `routes/students.py`, `roster`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `AppError` (e.g. with `StudentRepository` and `AuthService`) actually correct?**
  _`AppError` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `seed.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11088709677419355 - nodes in this community are weakly interconnected._