# Proposal

## Why

Vigía guarda datos que solo debe ver y modificar su propietario: los monitores que vigila, sus incidencias y la configuración de su página de estado. Hoy la API de Django es abierta y cualquiera que conozca la URL puede leer o cambiar datos. Antes de añadir la gestión de monitores hace falta saber quién hace cada petición.

## What Changes

- Registro de usuarios con email y contraseña.
- Inicio de sesión que devuelve un token de acceso de corta duración y un token de refresco.
- Renovación del token de acceso sin volver a introducir la contraseña.
- Cierre de sesión que invalida el token de refresco.
- Consulta de los datos del usuario autenticado.
- **BREAKING**: todos los endpoints de `/api/` pasan a exigir autenticación, salvo registro, login, refresco y la futura página de estado pública.

## Capabilities

### New Capabilities
- `user-auth`: registro, inicio y cierre de sesión de usuarios y protección de la API privada de Vigía.

### Modified Capabilities

## Impact

- **Backend (Django)**: nueva app `accounts`, endpoints `/api/auth/*`, configuración de autenticación por defecto en Django REST Framework.
- **Frontend (React)**: pantallas de registro y login, almacenamiento del token y envío de la cabecera `Authorization` en cada petición.
- **Dependencias**: librería de JWT para Django REST Framework.
- **Docker**: nueva variable de entorno con la clave de firma de los tokens en `compose.yaml` y `.env`.
