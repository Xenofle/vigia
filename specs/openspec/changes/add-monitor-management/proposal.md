# Proposal

## Why

Un monitor es la unidad básica de Vigía: el servicio que se quiere vigilar (una web, una API o un puerto) y cada cuánto se comprueba. Ahora mismo los monitores solo se pueden crear desde el panel de administración de Django. El usuario necesita gestionarlos desde la aplicación, y cada uno solo debe ver los suyos. Depende de `user-auth`, que ya identifica al usuario.

## What Changes

- Alta de monitores de tipo HTTP(S) y TCP con nombre, destino, intervalo y tiempo de espera.
- Listado paginado de los monitores del usuario, con filtro por estado.
- Consulta, edición y borrado de un monitor.
- Pausa y reanudación de un monitor sin perder su configuración.
- Límite de 20 monitores por usuario.

## Capabilities

### New Capabilities
- `monitor-management`: alta, consulta, edición, pausa y borrado de los monitores de cada usuario.

### Modified Capabilities

## Impact

- **Backend (Django)**: nueva app `monitors`, modelo `Monitor`, endpoints `/api/monitors/`.
- **Frontend (React)**: página de listado y formulario de alta y edición.
- **Base de datos (PostgreSQL)**: nueva tabla de monitores con clave ajena al usuario.
- **Comprobaciones**: el proceso que comprueba los servicios solo procesará los monitores activos.
