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

## Inicio de sesión

Con la API activa en el puerto 8000, ejecuta `npm ci` y `npm run dev` desde
`frontend`. Abre http://localhost:5173/login con una cuenta de prueba autorizada.
Para otro servidor de desarrollo usa `API_ORIGIN=http://localhost:9000 npm run dev`.
Mantén `VITE_API_BASE_URL=/api/v1` (valor predeterminado) con el proxy de Vite.
En producción publica esa ruta bajo el mismo origen que la aplicación.

El cliente envía cookies y obtiene un token nuevo de `GET /auth/csrf` antes de
`POST /auth/login`. La sesión se confirma con `GET /auth/me`. El cierre usa
`POST /auth/logout` con el token de sesión. Nunca pongas credenciales en variables VITE.
