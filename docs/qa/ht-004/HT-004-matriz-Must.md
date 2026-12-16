# HT-004 · Matriz inicial de aceptación

Base revisada el 16 de diciembre de 2026. `origin/main` en `7ef1d79` incluye autenticación de backend, datos sintéticos de identidad y administración de roles. La matriz es preliminar hasta contrastarla con CP01–CP34 del Documento Maestro v1.0. Las pruebas existentes son candidatas de evidencia para el cierre y deben registrarse en el commit desplegado.

| Caso | Escenario | Resultado esperado | Estado inicial |
| --- | --- | --- | --- |
| CP01 | Iniciar sesión, consultar el perfil y cerrar sesión con una cuenta sintética. | La sesión válida obtiene su perfil y la sesión cerrada pierde acceso. | pytest en main. Falta recorrido autenticado en navegador. |
| CP24 | Cambiar de institución con una cuenta habilitada en ambas y comprobar aislamiento. | La sesión cambia de contexto. La sesión anterior y los recursos de la otra institución quedan fuera de alcance. | pytest de cambio de institución en main. Falta evidencia de navegador y aislamiento en cada flujo Must. |
| Roles | Crear y editar un rol, denegar una delegación indebida y desactivar un rol asignado. | Se conserva la referencia y desaparecen sus permisos efectivos. | pytest con PostgreSQL en main. Falta recorrido autenticado en navegador. |
| Contexto académico | Preparar sede, jornada, grupo, periodo, matrícula, asignación y sesión esperada. | Solo aparecen recursos vigentes de la institución activa y dentro del alcance del usuario. | Pendiente de historias Must. |
| Asistencia | Guardar borrador, confirmar y reenviar la misma sesión. | Se distingue borrador de confirmación y queda un registro por sesión y matrícula. | Pendiente de EDU-23 y EDU-24 y de sus dependencias. |
| Pendientes e informes | Consultar sesiones vencidas por sede y jornada y exportar con un usuario autorizado. | Las canceladas quedan fuera del denominador. La exportación respeta permisos y filtros institucionales. | Pendiente de historias Must. |
| Calificaciones | Guardar notas ponderadas y dejar un componente obligatorio sin nota. | Se conserva el faltante y el cálculo redondea al final cuando se completa. | Pendiente de historias Must. |
| Cierre y boletines | Intentar cerrar con notas faltantes, completar, cerrar, emitir PDF y volver a cerrar tras reabrir. | El primer cierre se rechaza. La revisión histórica conserva el PDF previo y las descargas son privadas. | Pendiente de historias Must. |
| CP34 | Ejecutar el recorrido desde inicio de sesión hasta informe y boletín. | Cada perfil actúa dentro de su alcance y el resultado esperado se obtiene por HTTPS. | Pendiente del flujo Must integrado. |
| Recuperación | En un entorno de prueba, interrumpir PostgreSQL y restablecerlo. Verificar una operación con datos sintéticos después de recuperar. | La API informa indisponibilidad, vuelve a responder y conserva los datos confirmados. | Compose verifica 503 y recuperación HTTP. Falta ensayo en cloud y comprobación de datos. |

## Entorno disponible

El equipo trabaja en local. El proveedor, el entorno de pruebas cloud y la URL pública HTTPS quedan pendientes. Las ejecuciones locales sirven como evidencia de desarrollo de S2. La aceptación en cloud se verifica en S3 sobre el commit desplegado.

En local, ejecutar pytest con PostgreSQL y datos sintéticos. Cuando la interfaz de login se integre, validar en navegador el acceso de una cuenta con dos instituciones, el cambio de institución y la gestión de roles. Registrar commit, casos, resultados y evidencia sanitizada. Ensayar la caída y recuperación de PostgreSQL en el entorno local de prueba y comprobar que se conservan los datos sintéticos confirmados.

## Desarrollo en S2

- Integrar el login en la SPA y usar dos instituciones sintéticas. Validar con una cuenta multiinstitución y perfiles con permisos diferenciados.
- Incorporar Playwright en CI conforme el login y los recorridos Must estén disponibles. Conservar pytest para reglas de dominio, API y persistencia.
- Preparar y comprobar migraciones y seed demo en local. Confirmar proveedor y destino HTTPS cuando el equipo disponga de un entorno cloud.

## Verificación en S3

- Registrar por caso el SHA desplegado, URL HTTPS, fecha, resultado y enlace a evidencia sanitizada.
- Adjuntar resultados de pytest y Playwright, incluyendo el caso CP34. Registrar los defectos críticos y volver a ejecutar los casos corregidos.
- Ensayar recuperación en el entorno de prueba y registrar el tiempo de restablecimiento y la comprobación de datos.
- Enlazar el PR revisado y la documentación/API actualizada. Usar el Documento Maestro para confirmar la numeración pendiente.

## Ejecución local del 16 de diciembre de 2026

En `7ef1d79` pasaron 22 pruebas con PostgreSQL y 2 de frontend. El healthcheck por el proxy pasó por 200, 503 y 200 durante el ensayo de recuperación. Se conserva el detalle y el alcance de la comprobación en la [evidencia local](HT-004-evidencia-local-2026-12-16.md).
