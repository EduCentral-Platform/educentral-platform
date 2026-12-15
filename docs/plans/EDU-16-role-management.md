# EDU-16 · Gestión de roles

Los endpoints `GET /api/v1/roles`, `POST /api/v1/roles`, `PUT /api/v1/roles/{role_id}`,
`POST /api/v1/roles/{role_id}/deactivate` y `GET /api/v1/permissions` se documentan en
OpenAPI. Usan la institución activa de la sesión, requieren `roles.manage` de alcance
institucional y validan CSRF en las mutaciones.

Los roles base se muestran y se protegen contra edición y desactivación. Un rol personalizado
se desactiva conservando sus permisos y sus referencias. El cálculo existente de permisos
efectivos excluye roles inactivos. La delegación exige permiso delegable y alcance igual al
del actor o cubierto por un permiso institucional del actor.

La pantalla del frontend usa una sesión ya iniciada. La asignación de roles a membresías
pertenece a HU-002. La relación muchos a muchos y los roles base se reutilizan de HU-001.
No se agrega una migración adicional a la revisión de identidad `0002`.

## Pendientes de integración

- Incorporar HU-001 a la rama base y confirmar el contrato de administración de membresías de HU-002.
- Confirmar con el equipo que los roles base se mantienen protegidos y quién puede reactivar roles.
- Revisar el recorrido en navegador con la futura pantalla de inicio de sesión y preparar la evidencia del PR.
- Vincular las mutaciones de roles al mecanismo de auditoría cuando el equipo integre su contrato.
