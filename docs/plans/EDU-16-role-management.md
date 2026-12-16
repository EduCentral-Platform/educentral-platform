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

## Contrato para Frontend

Con la API levantada, consulta `/docs` o descarga `/openapi.json`. Los endpoints aparecen en
la etiqueta `roles`. Mantén la cookie de sesión y usa el campo `csrf_token` de
`GET /api/v1/auth/me` como cabecera `X-CSRF-Token` en cada mutación.

| Petición                                  | Resultado                                                                                   |
| ----------------------------------------- | ------------------------------------------------------------------------------------------- |
| `GET /api/v1/roles`                       | `200` con roles base, personalizados, activos e inactivos.                                  |
| `GET /api/v1/permissions`                 | `200` con el catálogo de códigos, descripciones y atributo `delegable`.                     |
| `POST /api/v1/roles`                      | `201` con el rol creado.                                                                    |
| `PUT /api/v1/roles/{role_id}`             | `200` con el rol actualizado. El cuerpo reemplaza el nombre y la lista de permisos del rol. |
| `POST /api/v1/roles/{role_id}/deactivate` | `200` con el rol en estado `inactive`. La operación no requiere cuerpo.                     |

Ejemplo de cuerpo para crear o editar un rol. El código debe existir en el catálogo
y el administrador debe poder delegarlo con el alcance solicitado.

```json
{
  "name": "Consulta de asistencia",
  "grants": [{ "permission_code": "attendance.read", "scope": "group" }]
}
```

La respuesta agrega `id`, `status` e `is_system`. Los alcances admitidos son
`institution`, `assignment`, `group` y `own`.

- `401` indica que falta una sesión válida.
- `403` indica autorización insuficiente, intento de modificar un rol base, delegación prohibida o un token CSRF inválido.
- `404` indica que el rol no existe dentro de la institución activa.
- `409` indica nombre duplicado o intento de editar un rol inactivo.
- `422` indica datos inválidos o un código de permiso desconocido.

El catálogo es de lectura. En esta historia, delegar permisos consiste en configurar
los permisos de cada rol, con las restricciones anteriores. Si «CRUD de permisos»
implica editar el catálogo global, confirmar ese alcance con Datos antes de agregar
mutaciones globales. La subtarea de backend comparte los Story Points de EDU-16.

## Pendientes de integración

- Incorporar HU-001 a la rama base y confirmar el contrato de administración de membresías de HU-002.
- Confirmar con el equipo que los roles base se mantienen protegidos y quién puede reactivar roles.
- Revisar el recorrido en navegador con la futura pantalla de inicio de sesión y preparar la evidencia del PR.
- Vincular las mutaciones de roles al mecanismo de auditoría cuando el equipo integre su contrato.
