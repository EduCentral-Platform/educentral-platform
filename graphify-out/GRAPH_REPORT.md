# Graph Report - educentral-platform  (2026-12-17)

## Corpus Check
- 93 files · ~29,418 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .woff 2, .example 1)

## Summary
- 830 nodes · 1688 edges · 46 communities (27 shown, 19 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 129 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9c5d107d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routes/auth.py
- api
- test_auth_postgres_integration.py
- backend
- EduCentral · Plataforma
- main.py
- vite.config.ts
- with
- router.tsx
- scripts
- pull_request_template.md
- .prettierrc.json
- AuthRepository
- dependencies
- Backend de EduCentral
- ._resolve_live_session
- package.json
- .issue_csrf
- educentral-api
- .login
- scripts
- pull_request_template.md
- modelo-datos-edu10.md
- MemberDialog.tsx
- .prettierrc.json
- deps.py
- Backend de EduCentral
- login
- EDU-16 · Gestión de roles
- Settings
- Frontend de EduCentral
- vite-env.d.ts
- educentral-api
- .switch_institution
- SessionProfile
- vite.config.ts
- vitest
- LoginForm.tsx

## God Nodes (most connected - your core abstractions)
1. `Settings` - 32 edges
2. `AuthService` - 31 edges
3. `_InMemoryAuthRepository` - 21 edges
4. `AppError` - 20 edges
5. `RoleService` - 20 edges
6. `LoginRateLimiter` - 19 edges
7. `AuthRepository` - 18 edges
8. `get_auth_service()` - 18 edges
9. `Base` - 16 edges
10. `login()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `MeResponse`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/schemas/auth.py
- `Fase 2 — Base de datos, migración Alembic y seed sintético` --references--> `AuthSession`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/models/identity.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `EffectiveGrant`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/domain/auth.py
- `Fase 1 — Dependencias, configuración y núcleo transversal (Backend)` --references--> `AppError`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/core/errors.py
- `Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)` --references--> `get_db()`  [INFERRED]
  docs/plans/EDU-14-HU-001-auth-plan.md → backend/src/educentral/api/deps.py

## Import Cycles
- None detected.

## Communities (46 total, 19 thin omitted)

### Community 0 - "routes/auth.py"
Cohesion: 0.18
Nodes (7): CsrfTokenResponse, ErrorResponse, GrantResponse, LoginRequest, MyInstitutionResponse, SwitchInstitutionRequest, Fase 3 — Capas de Dominio, Repositorios, Servicios y Routers (ADR-001)

### Community 1 - "api"
Cohesion: 0.06
Nodes (23): upgrade(), upgrade(), get_db_session(), set_tenant_context(), main(), seed_organization(), seed_identity_demo(), SeedAccount (+15 more)

### Community 2 - "test_auth_postgres_integration.py"
Cohesion: 0.05
Nodes (17): health(), HealthResponse, check_database(), _postgres_available(), test_seed_is_idempotent_and_auth_flow_persists_in_postgres(), database_ok(), test_health_returns_503_when_database_is_down(), campus() (+9 more)

### Community 3 - "backend"
Cohesion: 0.08
Nodes (22): EffectiveGrant, extract_unique_permission_codes(), InstitutionSummary, is_session_live(), select_initial_institution_id(), auth_env(), override_service(), _FakeDb (+14 more)

### Community 4 - "EduCentral · Plataforma"
Cohesion: 0.06
Nodes (42): defaults, name, runs-on, steps, timeout-minutes, name, runs-on, steps (+34 more)

### Community 5 - "main.py"
Cohesion: 0.05
Nodes (16): _error_payload(), _get_request_id(), register_exception_handlers(), handle_app_error(), handle_unexpected_error(), handle_validation_error(), generate_request_id(), RequestIDMiddleware (+8 more)

### Community 6 - "vite.config.ts"
Cohesion: 0.13
Nodes (13): create_role(), deactivate_role(), list_permissions(), list_roles(), update_role(), Grant, PermissionView, RoleInput (+5 more)

### Community 7 - "with"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 8 - "router.tsx"
Cohesion: 0.07
Nodes (29): App(), Layout(), NavItem, navItems, NotFoundPage(), HomePage(), stack, LoginForm() (+21 more)

### Community 9 - "scripts"
Cohesion: 0.13
Nodes (9): constant_time_equals(), _derive_hmac_token(), derive_preauth_csrf_token(), generate_opaque_token(), hash_token(), verify_dummy_password(), test_csrf_derivation_is_deterministic_and_bound_to_secret(), test_dummy_password_verification_does_not_raise() (+1 more)

### Community 10 - "pull_request_template.md"
Cohesion: 0.09
Nodes (20): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+12 more)

### Community 13 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, react-router@^8.5.4, recharts@^3.11.3, @tanstack/react-query@^5.108.7 (+5 more)

### Community 14 - "Backend de EduCentral"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 16 - "package.json"
Cohesion: 0.11
Nodes (18): prettier@^3.10.3, tailwindcss@^4.3.5, @types/node@^22.0.0, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@~5.9.3, engines, node (+10 more)

### Community 18 - "educentral-api"
Cohesion: 0.17
Nodes (15): devDependencies, eslint@^10.17.0, eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, typescript-eslint@^8.75.0 (+7 more)

### Community 19 - ".login"
Cohesion: 0.16
Nodes (8): hash_password(), needs_password_rehash(), verify_password(), IssuedSession, _auth_invalid_error(), _csrf_invalid_error(), _utc_now(), test_argon2id_hash_and_verify()

### Community 20 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format, format:check, lint, preview, test (+1 more)

### Community 21 - "pull_request_template.md"
Cohesion: 0.22
Nodes (8): Base de datos, Cambios, Checklist DoD, Evidencia, Historia, Objetivo, Pruebas, Seguridad

### Community 22 - "modelo-datos-edu10.md"
Cohesion: 0.22
Nodes (8): Archivo analítico futuro, Arquitectura y transacciones, Contratos API, Decisiones pendientes, Diagrama ER, Diccionario por entidad, Indicadores del MVP, Restricciones y reglas de aplicación

### Community 23 - "MemberDialog.tsx"
Cohesion: 0.06
Nodes (56): getHealth(), Health, useHealthQuery(), DialogProps, MemberDialog(), run(), RegistrationForm(), registrationSchema (+48 more)

### Community 24 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

### Community 25 - "deps.py"
Cohesion: 0.15
Nodes (5): get_auth_service(), get_client_ip(), get_db(), get_login_rate_limiter(), get_role_service()

### Community 26 - "Backend de EduCentral"
Cohesion: 0.50
Nodes (3): Backend de EduCentral, Comandos, Endpoints de autenticación (HU-001 / EDU-14)

### Community 28 - "login"
Cohesion: 0.26
Nodes (7): get_app_settings(), _clear_cookie(), get_csrf(), login(), logout(), _set_cookie(), switch_institution()

### Community 42 - "SessionProfile"
Cohesion: 0.28
Nodes (3): get_me(), MeResponse, SessionProfile

### Community 43 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.5, vite@^6.4.6, @vitejs/plugin-react@^4.7.0, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 45 - "LoginForm.tsx"
Cohesion: 0.32
Nodes (9): login(), loginErrors, loginSchema, Login, LoginError, LoginFormProps, LoginResult, LoginValues (+1 more)

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 351 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Settings` to `routes/auth.py`, `api`, `test_auth_postgres_integration.py`, `backend`, `main.py`, `vite.config.ts`, `.switch_institution`, `SessionProfile`, `.login`, `deps.py`, `login`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `Settings` (e.g. with `get_app_settings()` and `get_auth_service()`) actually correct?**
  _`Settings` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `api` be split into smaller, more focused modules?**
  _Cohesion score 0.061621621621621624 - nodes in this community are weakly interconnected._
- **Why does `AuthService` connect `Settings` to `routes/auth.py`, `backend`, `vite.config.ts`, `.switch_institution`, `SessionProfile`, `.prettierrc.json`, `AuthRepository`, `._resolve_live_session`, `.issue_csrf`, `.login`, `deps.py`, `login`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `AuthService` (e.g. with `get_csrf()` and `get_me()`) actually correct?**
  _`AuthService` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_auth_postgres_integration.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05152394775036284 - nodes in this community are weakly interconnected._