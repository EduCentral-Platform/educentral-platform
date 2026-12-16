# HT-004 · Evidencia local del 16 de diciembre de 2026

Se probó una copia limpia de `origin/main` en `7ef1d79e3c0130200817540b5afbdb5d1248535b`. Entorno temporal con PostgreSQL 16, FastAPI y Vite en loopback. Docker Compose se validó por configuración. Los servicios se ejecutaron fuera de contenedores debido a la falta de acceso local al motor Docker.

| Control | Resultado observado |
| --- | --- |
| Instalación reproducible | Pasaron `uv sync --locked` y `npm ci`. |
| Base vacía | Alembic llegó a `0002_identity_and_auth (head)`. |
| Backend | 22 pruebas pytest aprobadas con PostgreSQL 16, sin omitidas. Ruff lint y formato aprobados. |
| Identidad y autorización | La suite cubrió login, rotación de sesión al cambiar de institución, logout, CSRF, aislamiento entre instituciones, rechazo de delegación indebida y desactivación de un rol asignado. |
| Frontend | ESLint, Prettier y compilación aprobados. Pasaron 2 pruebas Vitest existentes. |
| Proxy HTTP | La página devolvió el título EduCentral, el healthcheck respondió 200 y el listado de roles sin sesión respondió 401. |
| Recuperación local | El healthcheck por el proxy pasó de 200 a 503 y volvió a 200 tras reiniciar la base, con los mismos procesos de API y Vite. |
| Datos sintéticos | El recuento se mantuvo en 2 instituciones, 4 usuarios y 6 roles antes y después de la interrupción. |

Extracto sanitizado de la ejecución:

```text
0002_identity_and_auth (head)
22 passed in 2.89s
Instituciones|usuarios sintéticos|roles antes: 2|4|6
Healthcheck por proxy antes: 200
Roles sin sesión por proxy: 401
Healthcheck por proxy con PostgreSQL detenido: 503
Healthcheck por proxy después: 200
Instituciones|usuarios sintéticos|roles después: 2|4|6
```

## Pendientes de desarrollo

- Integrar el login de la SPA y ejecutar Playwright para el recorrido autenticado. Las verificaciones HTTP del proxy se hicieron con curl.
- Completar los flujos Must y ejecutar CP34 desde login hasta informe y boletín.
- Contrastar la numeración y cobertura de la [matriz Must](HT-004-matriz-Must.md) con el Documento Maestro.

## Pendientes de cloud y cierre

- Acordar proveedor y publicar una URL HTTPS sin túnel.
- Ejecutar pytest y Playwright en CI para el SHA desplegado y guardar los resultados.
- Verificar dos instituciones y cuentas sintéticas en el despliegue. Registrar aislamiento, alcance y permisos.
- Ensayar recuperación en el entorno cloud autorizado y medir el tiempo con precisión. Registrar el restablecimiento y la integridad de datos.
- Resolver los defectos críticos que aparezcan y repetir los casos afectados. Enlazar el PR revisado y las evidencias en la historia.
