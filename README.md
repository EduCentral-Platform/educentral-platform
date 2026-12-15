# EduCentral · Plataforma

Monorepo del MVP de **EduCentral**, plataforma web de gestión educativa e inteligencia operativa para instituciones educativas. Este repositorio contiene el código; la documentación funcional, técnica y de arranque vive en el portal Docusaurus del proyecto.

## Para qué sirve este repositorio

Este repo **no es todavía el producto terminado**: es la base ejecutable sobre la que se van a construir todas las historias del MVP. Su función es convertir las decisiones de arranque (**HT-000 / EDU-8**) en reglas que la computadora sí puede verificar, para que ningún integrante tenga que decidir por su cuenta cómo formatear, qué versión usar o cómo probar su cambio.

Sin esta base, cada persona trabajaría con una configuración distinta y los errores aparecerían al integrar. Con ella:

| Pieza                               | Para qué sirve                                                                               | Qué evita si no existiera                                 |
| ----------------------------------- | -------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| `backend/` (FastAPI)                | Recibe las peticiones, aplica reglas de negocio y devuelve JSON según el contrato `/api/v1`. | Lógica mezclada en la interfaz y contratos improvisados.  |
| `frontend/` (React + Vite)          | Muestra la SPA, pide datos a la API y valida formularios antes de enviarlos.                 | Pantallas que no coinciden con el backend.                |
| PostgreSQL local (`compose.yaml`)   | Guarda los datos reales del desarrollo con la misma tecnología que la nube.                  | «En mi máquina sí funciona» y sorpresas al desplegar.     |
| `uv.lock` / `package-lock.json`     | Fijan las versiones exactas de Python y Node para todo el equipo y para CI.                  | Dependencias distintas por persona y builds irrepetibles. |
| Ruff, ESLint y Prettier             | Revisan estilo, errores comunes y formato de forma automática.                               | Revisiones lentas discutiendo formato en cada PR.         |
| `pytest` y Vitest                   | Demuestran que el comportamiento esperado sigue funcionando después de cada cambio.          | Regresiones silenciosas al integrar módulos.              |
| `.github/workflows/ci.yml`          | Ejecuta lint, formato, pruebas y build en cada PR y bloquea el merge si algo falla.          | Código que solo se probó en la máquina de su autor.       |
| `.env.example`                      | Muestra qué variables necesita la aplicación, sin ningún secreto real.                       | Secretos subidos a Git o configuración desconocida.       |
| `.editorconfig` y `CONTRIBUTING.md` | Dejan por escrito indentación, ramas, commits, DoR/DoD y reglas de revisión.                 | Cada integrante con un estilo y un flujo distinto.        |

En síntesis: el repo responde en segundos a tres preguntas —**¿cómo se ejecuta?**, **¿cómo se formatea?** y **¿cómo sé que no rompí nada?**— sin depender de preguntarle a otra persona.

## Cómo integra las piezas entre sí

```mermaid
flowchart LR
    U[Usuario en el navegador] --> FE[Frontend React + Vite<br/>TanStack Query · RHF + Zod · Recharts]
    FE -->|"/api/v1 · JSON snake_case"| API[Backend FastAPI<br/>routers → servicios → dominio]
    API --> REPO[Repositorios SQLAlchemy]
    REPO --> DB[(PostgreSQL OLTP 3FN<br/>RLS + institución derivada de la sesión)]
    API --> OA[OpenAPI / Swagger<br/>/docs]
    API --> IA[Asistente IA<br/>OpenRouter]
    DB -->|migraciones| AL[Alembic]
```

El flujo de un cambio real será siempre el mismo:

1. La pantalla (frontend) recoge y valida los datos con React Hook Form + Zod.
2. TanStack Query llama a la API; en desarrollo, Vite redirige `/api` al backend automáticamente.
3. Un router de FastAPI valida la entrada con Pydantic y deriva la institución de la sesión, nunca del navegador.
4. La regla de negocio vive en los servicios/dominio (puede probarse sin HTTP) y persiste vía SQLAlchemy en PostgreSQL.
5. Alembic versiona cada cambio de esquema; RLS y las claves compuestas impiden cruces entre instituciones.
6. El contrato queda visible en Swagger (`/docs`) y el frontend puede generar tipos desde OpenAPI.
7. Antes del merge, GitHub Actions corre Ruff, ESLint, Prettier, pytest, Vitest y el build.

## Cómo facilita las demás tareas del sprint

La base deja **camino libre** para el resto del trabajo, porque cada historia nueva hereda estructura, comandos y controles en lugar de crearlos desde cero:

| Tarea siguiente                         | Qué aporta esta base                                                                                           |
| --------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Autenticación y RBAC                    | `config.py` ya lee `SESSION_SECRET`; las reglas de sesión y permisos se prueban con pytest desde el día 1.     |
| Modelo de datos y migraciones (ADR-002) | PostgreSQL local listo por Compose; Alembic y SQLAlchemy ya están en dependencias y lockfile.                  |
| Contratos de API y mocks                | FastAPI publica OpenAPI real en `/docs`; el proxy de Vite permite trabajar el frontend sin esperar al backend. |
| Pantallas y formularios                 | Vite + Tailwind + TanStack Query + RHF/Zod ya compilando; el build se valida en CI.                            |
| Dashboard e indicadores                 | Recharts está fijado en el lockfile y las agregaciones se harán en SQL sobre PostgreSQL.                       |
| Informes CSV y boletines PDF            | El backend ya tiene dónde vivir la lógica server-side y cómo probarla.                                         |
| Asistente IA (EDU-35, Must)             | Las variables `AI_*` ya están previstas; solo falta conectar OpenRouter con datos agregados autorizados.       |
| Pruebas y despliegue (HT-004 / EDU-32)  | CI ya existe; el despliegue solo debe consumir el mismo build que CI valida.                                   |
| Revisión de PR y DoD de cada historia   | Plantilla de PR y checklist en `.github/` y `CONTRIBUTING.md`; CI en verde es evidencia automática.            |

> **Límite honesto:** esta base acelera y ordena la construcción, pero **no** sustituye el trabajo funcional. Todavía no hay autenticación, RBAC, modelo de datos ni despliegue cloud; esas piezas llegan por historias de Jira con migración, pruebas y revisión cruzada.

## Stack aprobado

| Capa     | Herramientas                                                                           |
| -------- | -------------------------------------------------------------------------------------- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, TanStack Query, React Hook Form + Zod, Recharts |
| Backend  | Python 3.12, `uv`, FastAPI, Pydantic, SQLAlchemy, Alembic                              |
| Datos    | PostgreSQL (OLTP 3FN); Snowflake fuera del MVP                                         |
| Calidad  | Ruff, ESLint, Prettier                                                                 |
| Pruebas  | pytest, Vitest (Playwright en la matriz de pruebas)                                    |
| CI       | GitHub Actions                                                                         |
| IA       | OpenRouter (asistente obligatorio del producto)                                        |

## Estructura

```text
.
├── backend/                 API FastAPI y pruebas
│   ├── src/educentral/      Código de la aplicación
│   ├── tests/               Pruebas con pytest
│   ├── pyproject.toml       Dependencias, Ruff y pytest
│   └── uv.lock              Versiones fijadas de Python
├── frontend/                SPA React + Vite
│   ├── src/                 Componentes y utilidades
│   ├── package.json         Dependencias y scripts
│   └── package-lock.json    Versiones fijadas de Node
├── .github/workflows/ci.yml CI obligatorio (nativo + Compose)
├── compose.yaml             PostgreSQL, API y web locales
└── .env.example             Variables de entorno sin secretos
```

## Requisitos

- Node.js 20.19+, 22.13+ o 24+ (se recomienda 24 LTS) y npm.
- Python 3.12 y [`uv`](https://docs.astral.sh/uv/).
- Docker con Compose (opcional, para PostgreSQL local).

## Inicio rápido

```bash
cp .env.example .env
docker compose up -d db

cd backend
uv sync
uv run uvicorn educentral.main:app --reload

cd ../frontend
npm ci
npm run dev
```

- API: `http://localhost:8000/api/v1/health`
- Swagger: `http://localhost:8000/docs`
- SPA: `http://localhost:5173`

Alternativa con Docker (los tres servicios, con migración automática al arrancar la API):

```bash
cp .env.example .env
docker compose up --build
```

## Reglas reproducibles

| Regla            | Comando                                      | CI  |
| ---------------- | -------------------------------------------- | --- |
| Lint Python      | `cd backend && uv run ruff check .`          | Sí  |
| Formato Python   | `cd backend && uv run ruff format --check .` | Sí  |
| Pruebas backend  | `cd backend && uv run pytest`                | Sí  |
| Lint frontend    | `cd frontend && npm run lint`                | Sí  |
| Formato frontend | `cd frontend && npm run format:check`        | Sí  |
| Pruebas frontend | `cd frontend && npm run test`                | Sí  |
| Build frontend   | `cd frontend && npm run build`               | Sí  |

Atajos: `make install`, `make lint`, `make format`, `make test`, `make build`.

Las versiones se fijan en `backend/uv.lock` y `frontend/package-lock.json`. No se instala una versión distinta sin actualizar el lockfile, el README y el PR.

## Flujo de trabajo

- **GitHub Flow** con `main` protegida y ramas cortas.
- Ramas: `feat/EDU-<id>-<slug>`, `fix/BUG-<id>`, `docs/<slug>`.
- Commits en inglés con **Conventional Commits** y clave Jira: `feat(EDU-23): add attendance confirmation`.
- PR en español, una aprobación de otra persona y CI en verde.
- No se hace merge con conflictos ni con secretos.
- Solo datos sintéticos en desarrollo, pruebas, demo y prompts de IA.

El detalle completo está en [CONTRIBUTING.md](CONTRIBUTING.md) y en el portal de documentación: `/docs/arranque/estandares/`.

## Variables de entorno

Se copian desde `.env.example` a `.env`. El archivo `.env` está ignorado por Git. Los secretos reales se configuran en el proveedor cloud y en GitHub Actions, nunca en el repositorio.

| Variable                                | Uso                                              |
| --------------------------------------- | ------------------------------------------------ |
| `APP_ENV`                               | Ambiente (`local`, `test`, `demo`)               |
| `POSTGRES_PASSWORD`                     | Contraseña local de PostgreSQL (solo desarrollo) |
| `DATABASE_URL`                          | Conexión PostgreSQL                              |
| `SESSION_SECRET`                        | Firma de sesión; obligatorio fuera de local      |
| `ALLOWED_ORIGINS`                       | Orígenes CORS permitidos                         |
| `MAX_UPLOAD_BYTES`                      | Límite de subida del logo                        |
| `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL` | Asistente IA con OpenRouter                      |

## Guía para actualizar documentos y README

Principio rector: **una sola fuente de verdad por tema**. Antes de escribir, decide qué tipo de cambio es y a qué archivo pertenece; si ya existe una página que lo cubre, actualízala en lugar de crear otra.

### Qué evaluar antes de documentar

| Pregunta                                             | Criterio                                                                                                                                |
| ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| ¿Qué cambió realmente?                               | Documenta solo hechos verificables: un comando ejecutado, una decisión aprobada o un contrato vigente. Nada de intenciones como hechos. |
| ¿Afecta arquitectura, datos o seguridad?             | Requiere **ADR** (o enmienda) además de la página; sin ADR aprobado va marcado como _Propuesta_.                                        |
| ¿Qué módulos toca?                                   | Lista los módulos afectados y actualiza **cada uno** en su sección; no concentres todo en una sola página.                              |
| ¿Expone secretos o datos reales?                     | Nunca. Solo variables sin valor (`.env.example`), ejemplos sintéticos y logs sanitizados.                                               |
| ¿Cambia un contrato? (API, esquema, rutas, comandos) | Actualiza contrato y documento en el **mismo PR**; si no, quedan dos versiones distintas.                                               |
| ¿Rompe enlaces o nombres?                            | Enlaces internos con formato `/docs/.../`; el build del portal falla si uno está roto. Nombres de tablas/campos/rutas en `snake_case`.  |
| ¿Sigue vigente lo que borré o afirmé?                | Prohibido declarar verde una prueba no ejecutada o un ahorro no medido: si no hay evidencia, se escribe como hipótesis o pendiente.     |

### Dónde va cada cosa

| Tipo de información                                | Lugar correcto                                                                                               |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Decisiones de arquitectura, datos, seguridad (ADR) | Portal: `/docs/arranque/` (ADR-001/002) y enmienda con estado explícito                                      |
| Diseño técnico (ER, diccionario, contratos)        | Portal: `/docs/ingenieria/`; artefactos descargables en `static/` del portal                                 |
| Alcance, reglas de negocio, roles, backlog         | Portal: `/docs/producto/`; el estado operativo vive solo en Jira                                             |
| Planificación, capacidad, ceremonias, riesgos      | Portal: `/docs/plan/`                                                                                        |
| Cómo ejecutar, probar o desplegar este repo        | Este `README.md`, `backend/README.md` o `frontend/README.md` según aplique                                   |
| Esquema físico de base de datos                    | Migración Alembic en `backend/migrations/` del repo de código (nunca un `.sql` suelto como fuente de verdad) |
| Evidencia de pruebas y revisión                    | PR + ticket Jira (salida de comandos, build en verde), no páginas del portal                                 |
| Documento maestro consolidado                      | **No editar a mano**: se regenera con script en el repo de documentación                                     |

### Cuándo actualizar este README

Actualiza la sección afectada en el mismo PR si cambia cualquiera de estos puntos: estructura de carpetas, requisitos (versiones de Node/Python), comandos de inicio/lint/pruebas/build, variables de entorno, servicios de `compose.yaml`, stack o flujo de trabajo. Si el cambio no toca ninguno, no lo inflas: la documentación crece con los hechos, no por costumbre.

### Cómo hacer el cambio (paso a paso)

1. Rama desde `main` actualizado: `docs/<slug>` en el repo de documentación o el repo de código según la tabla anterior.
2. Edita el mínimo necesario: una página por tema, `sidebars.json` solo con tu línea nueva (avisa antes: es el archivo que más conflictos genera), sin reordenar ni reformatear archivos ajenos.
3. Formato: texto en español; código, tablas, rutas y campos en inglés `snake_case`; fechas ISO 8601; frontmatter completo (`title`, `sidebar_label`, `description`) en páginas nuevas del portal.
4. Verifica: `git status` limpio de archivos no deseados, `git add` por archivo específico (nunca `-A` a ciegas), `npm run build` en verde en el portal y Prettier en este repo.
5. Commit en inglés con Conventional Commits y clave Jira: `docs(EDU-10): add data modeling design page`.
6. PR en español con la plantilla: objetivo, historia, cambios, pruebas, evidencia, seguridad, base de datos y checklist DoD. Una aprobación de otra persona; nadie aprueba su propio PR; sin merge con CI en rojo ni conflictos.
7. Antes de pedir revisión, integra `main` en tu rama (`git fetch && git rebase origin/main` o merge) y resuelve aquí los conflictos.
8. Al cerrar: enlaza el PR en el ticket Jira y deja el estado operativo en Jira, no duplicado en el portal.

## Graphify (grafo del código)

El repositorio incluye el grafo de conocimiento generado por [Graphify](https://github.com/Graphify-Labs/graphify) (`graphifyy`, Apache-2.0), fijado como dependencia de desarrollo en `backend/pyproject.toml`. El grafo se construye con AST local (sin LLM ni costo de API) y queda en `graphify-out/`: `graph.json`, `GRAPH_REPORT.md`, `graph.html` (interactivo) y `manifest.json`. La caché (`graphify-out/cache/`) está ignorada por Git.

```bash
make graph                                                  # regenera el grafo (graphify update .)
uv run --project backend graphify query "how does the health endpoint work"
uv run --project backend graphify explain "health"
uv run --project backend graphify path "App" "health"
uv run --project backend graphify def health
```

Regla de equipo: después de modificar código, ejecuta `make graph` y commitea los artefactos del grafo junto con el cambio. Nunca edites archivos dentro de `graphify-out/` a mano. Detalle completo en el portal: `/docs/ingenieria/graphify/`.

## Estado

Esqueleto inicial del MVP. No incluye todavía autenticación, RBAC ni el modelo de datos; esas piezas se incorporan por historias de Jira con migración de Alembic y pruebas.
