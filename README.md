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

| Capa     | Herramientas                                                                                         |
| -------- | ---------------------------------------------------------------------------------------------------- |
| Frontend | React, TypeScript, Vite, React Router, Tailwind CSS, TanStack Query, React Hook Form + Zod, Recharts |
| Backend  | Python 3.12, `uv`, FastAPI, Pydantic, SQLAlchemy, Alembic                                            |
| Datos    | PostgreSQL (OLTP 3FN); Snowflake fuera del MVP                                                       |
| Calidad  | Ruff, ESLint, Prettier                                                                               |
| Pruebas  | pytest, Vitest (Playwright en la matriz de pruebas)                                                  |
| CI       | GitHub Actions                                                                                       |
| IA       | OpenRouter (asistente obligatorio del producto)                                                      |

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

- Docker en ejecución y Docker Compose v2 con soporte para `--wait`.
- Para ejecutar los controles fuera de Docker, usa Node.js 24 LTS con npm, Python 3.12 y [`uv`](https://docs.astral.sh/uv/).

## Inicio rápido

Desde la raíz del repositorio, crea `.env` a partir de la plantilla si aún no tienes uno.

```bash
test -f .env || cp .env.example .env
```

Configura `POSTGRES_PASSWORD` en `.env` antes del primer arranque. Compose conecta la API a PostgreSQL por la red interna. La API aplica las migraciones de Alembic antes de aceptar peticiones.

```bash
docker compose up --build --wait
docker compose ps
curl --fail http://127.0.0.1:8000/api/v1/health
```

El mismo arranque se puede lanzar con `make docker-up` y detener con `make docker-down`.

- SPA en [http://127.0.0.1:5173](http://127.0.0.1:5173).
- Documentación de la API en [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

El healthcheck confirma que la API puede consultar PostgreSQL. Para detener el entorno conservando el volumen de datos, ejecuta `docker compose down`.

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

Atajos: `make install`, `make lint`, `make format`, `make test`, `make build`, `make docker-up`, `make docker-down`.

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
