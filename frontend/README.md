# Frontend de EduCentral

SPA con React, TypeScript, Vite, React Router y Tailwind CSS. El estado de servidor se gestiona con TanStack Query; formularios y validación con React Hook Form y Zod; las gráficas con Recharts.

## Comandos

```bash
npm ci
npm run dev
npm run lint
npm run format:check
npm run test
npm run build
```

El servidor de desarrollo expone `/api` hacia `http://localhost:8000`.

## Landing pública

La portada en `/` adapta el diseño institucional claro con React, Tailwind CSS y los recursos locales de EduCentral (sin CDN externos). Incluye navegación por anclas, vista previa sintética con el formato regional, cuatro módulos, perfiles de usuario, llamado a la acción y footer.

Los enlaces internos usan rutas reales: la sesión anónima conduce a `/login`; con una sesión activa se muestran accesos condicionales a `/admin/roles`, `/admin/usuarios` y `/admin/asignaciones` según los permisos institucionales, además del cierre de sesión. El estado del servicio se consulta con `/health`.

Las pruebas de la portada están en `src/features/home/HomePage.test.tsx` y cubren el contenido, los CTA anónimos y los accesos condicionales por permisos.

## Inicio de sesión

Con la API activa en el puerto 8000, ejecuta `npm ci` y `npm run dev` desde
`frontend`. Abre http://localhost:5173/login con una cuenta de prueba autorizada.
Para otro servidor de desarrollo usa `API_ORIGIN=http://localhost:9000 npm run dev`.
Mantén `VITE_API_BASE_URL=/api/v1` (valor predeterminado) con el proxy de Vite.
En producción publica esa ruta bajo el mismo origen que la aplicación.

El cliente envía cookies y obtiene un token nuevo de `GET /auth/csrf` antes de
`POST /auth/login`. La sesión se confirma con `GET /auth/me`. El cierre usa
`POST /auth/logout` con el token de sesión. Nunca pongas credenciales en variables VITE.

## Roles y permisos · EDU-16 / EDU-50

Abre `/admin/roles` con una sesión activa que tenga `roles.manage` institucional.
El listado y la matriz usan los arreglos de `GET /roles` y `GET /permissions`.
La institución y el token CSRF proceden de la sesión. Los roles base, inactivos
o con concesiones que el actor no puede delegar quedan en modo de consulta.

Para asignar varios roles, abre **Gestionar roles de usuarios** con
`users.manage` y selecciona una membresía. El guardado reemplaza el conjunto
completo mediante `PUT /users/{id}/roles`. Requiere el servicio de usuarios.

Ejecuta `npm test` para los casos de permisos, validación y errores. Con Vite
activo, Chrome y Playwright para Python, ejecuta `python3 e2e/roles.py`.
El recorrido simula las respuestas de `/api/v1/` con datos ficticios. Usa
`EDU_URL` para cambiar la URL de Vite y `EDU_SHOTS` para guardar las capturas.
La prueba real de CP02 requiere verificar los permisos resultantes de la
asignación y el aislamiento entre instituciones en el entorno compartido.
