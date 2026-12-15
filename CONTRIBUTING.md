# Contribuir a EduCentral

Estas reglas aplican a todo cambio en el repositorio. Si una historia necesita una excepción, se registra en el PR y se decide en Daily o Planning. Los cambios que afectan arquitectura, datos o seguridad requieren un ADR.

## 1. Definition of Ready (DoR)

Una historia entra a un sprint cuando cumple:

- [ ] Valor de negocio y actor identificados.
- [ ] Alcance delimitado.
- [ ] Criterios de aceptación comprobables.
- [ ] Dependencias conocidas.
- [ ] Datos de prueba sintéticos definidos.
- [ ] Diseño y contrato de API acordados.
- [ ] Estimada en SP.

## 2. Definition of Done (DoD)

Una historia se cierra cuando cumple:

- [ ] Criterios de aceptación verificados.
- [ ] Integración frontend + backend funcionando.
- [ ] Permisos, errores y casos negativos probados.
- [ ] PR revisado por otra persona y aprobado.
- [ ] CI en verde: Ruff, ESLint, Prettier, pytest, Vitest y build.
- [ ] Documentación actualizada.
- [ ] Migración y seed al día (si aplica).
- [ ] Probado en el ambiente compartido.
- [ ] Evidencia enlazada: PR + captura/log sanitizado + caso de prueba.
- [ ] Aceptada por el PO.

## 3. Ramas y commits

- `main` está protegida; se trabaja con ramas cortas.
- Ramas: `feat/EDU-23-attendance`, `fix/BUG-001`, `docs/ADR-001`.
- Commits en inglés con **Conventional Commits** y clave Jira:
  - `feat(EDU-23): add attendance confirmation`
  - `fix(EDU-24): prevent duplicate enrollment`
  - `docs(EDU-8): document uuid v4 decision`
- Tipos permitidos: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`.
- Cada persona commitea su trabajo; no se reescribe la autoría de otra persona.

## 4. Pull requests

- Descripción en español usando la plantilla del repositorio.
- Una aprobación de otra persona; nadie aprueba su propio PR.
- Cambios de migraciones o seguridad los revisan backend/arquitectura y datos.
- No se hace merge con CI en rojo, conflictos sin resolver ni secretos.
- El merge conserva la autoría individual.

## 5. Calidad y formato

| Ámbito           | Herramienta       | Comando                                      |
| ---------------- | ----------------- | -------------------------------------------- |
| Python lint      | Ruff              | `cd backend && uv run ruff check .`          |
| Python formato   | Ruff              | `cd backend && uv run ruff format --check .` |
| TS/React lint    | ESLint            | `cd frontend && npm run lint`                |
| TS/React formato | Prettier          | `cd frontend && npm run format:check`        |
| Backend tests    | pytest            | `cd backend && uv run pytest`                |
| Frontend tests   | Vitest            | `cd frontend && npm run test`                |
| Build            | TypeScript + Vite | `cd frontend && npm run build`               |

Reglas: longitud de línea 100, UTF-8, LF, indentación de 2 espacios (4 en Python). Los lockfiles se actualizan en el mismo PR que cambia una dependencia.

## 6. Seguridad y datos

- Nunca commitear `.env`, credenciales, tokens ni claves.
- Usar solo datos sintéticos en desarrollo, pruebas, demo y prompts.
- El `institution_id` se deriva de la sesión, nunca del navegador.
- RLS habilitado en PostgreSQL como defensa en profundidad; no sustituye la autorización de aplicación.
- Los logs no incluyen contraseñas, tokens ni datos personales innecesarios.
- Probar aislamiento A/B en cada endpoint, exportación y PDF.
- Tras modificar código, ejecutar `make graph` (`graphify update .`) y commitear `graphify-out/graph.json`, `GRAPH_REPORT.md`, `graph.html` y `manifest.json` junto con el cambio. Nunca editar `graphify-out/` a mano; la caché está ignorada por Git.

## 7. Referencias

- Portal: `/docs/arranque/estandares/`
- Checklist DoD y PR: `/docs/arranque/checklist-dod-pr/`
- ADR-001: `/docs/arranque/adr-001-arquitectura/`
- ADR-002: `/docs/arranque/adr-002-base-datos/`
