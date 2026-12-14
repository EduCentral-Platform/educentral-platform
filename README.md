# educentral-platform
EduCentral OS | Plataforma SaaS de gestión educativa e inteligencia operativa que centraliza procesos académicos y administrativos, automatiza tareas y facilita la toma de decisiones basada en datos, optimizando tiempos y costos institucionales.

## Entorno de desarrollo

Se necesitan Git, un motor Docker en ejecución y Docker Compose v2 con soporte para `--wait`. Desde la raíz de un clon nuevo, copia la configuración de ejemplo.

```sh
cp .env.example .env
```

Elige una contraseña local para `POSTGRES_PASSWORD` en `.env` antes del primer arranque. PostgreSQL usa ese valor para inicializar el volumen. Luego construye las imágenes y espera a que los tres servicios estén listos.

```sh
docker compose up --build --wait
docker compose ps
```

Abre la [interfaz de desarrollo](http://127.0.0.1:5173). La pantalla comprueba el estado del backend a través del proxy de Vite. FastAPI publica el [contrato OpenAPI interactivo](http://127.0.0.1:8000/docs). Los puertos 5173 y 8000 se publican en loopback. PostgreSQL solo necesita la red interna de Compose.

| Servicio | Código y dependencias |
| --- | --- |
| `web` | React, TypeScript y Vite en `frontend/`. La imagen usa Node 24 e instala `package-lock.json` con `npm ci`. |
| `api` | FastAPI y SQLAlchemy en `backend/`. La imagen usa Python 3.12 y ejecuta `uv sync --locked` con `uv.lock`. |
| `db` | PostgreSQL 16 con un volumen persistente. Compose configura la conexión del backend mediante las variables estándar de PostgreSQL. |

Tras editar el código, repite `docker compose up --build --wait` para incorporar los cambios a las imágenes. Para apagar los servicios conservando los datos, usa `docker compose down`.

## Migración y disponibilidad

Al arrancar, la API espera a PostgreSQL y ejecuta `alembic upgrade head` antes de servir peticiones. La revisión inicial `0001_base` establece el historial en una base vacía. Los cambios aprobados del modelo de EDU-10 se incorporan con nuevas revisiones en `backend/migrations/versions/`.

```sh
docker compose exec api alembic current --check-heads
curl -i http://127.0.0.1:8000/api/v1/health
```

El healthcheck ejecuta `SELECT 1`. Devuelve **200** y `{"status":"ok"}` si la conexión funciona. Con la API en ejecución, puedes comprobar la caída y la recuperación usando únicamente la base de este entorno local.

```sh
docker compose stop db
curl -i http://127.0.0.1:8000/api/v1/health  # 503
docker compose start db
curl --fail --retry 10 --retry-all-errors --retry-delay 1 http://127.0.0.1:8000/api/v1/health
```

## Verificación de cambios

Con los servicios activos, ejecuta las comprobaciones del proyecto.

```sh
docker compose exec api ruff check .
docker compose exec api pytest -q
docker compose exec web npm run lint
docker compose exec web npm test
docker compose exec web npm run build
```

Desarrolla cada historia en una rama corta desde `main`. Por ejemplo, EDU-12 usa `codex/edu-12-base-tecnica`. Abre un PR hacia `main`, enlaza la historia y adjunta la evidencia de aceptación. GitHub Actions levanta el entorno desde un clon limpio y comprueba la migración, el lint, las pruebas, la compilación y la recuperación del healthcheck. Integra el PR después de la revisión y de que pasen los controles.

Mantén en Git los lockfiles y `.env.example` con valores de muestra. Guarda las credenciales locales en `.env`, excluido de Git. Puedes verificarlo con `git check-ignore -v .env`.
