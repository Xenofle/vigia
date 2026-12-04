# Implementation Plan: Página de estado pública

**Branch**: `001-pagina-estado-publica` | **Date**: 2026-12-04 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-pagina-estado-publica/spec.md`

## Summary

Página pública en `/status/{slug}` que muestra el estado actual de los monitores elegidos por el usuario, su disponibilidad de 90 días y las incidencias recientes. El backend expone un endpoint público de solo lectura con la información ya agregada y cacheada en Redis durante 30 segundos; el frontend React renderiza la página y la refresca cada 60 segundos. La disponibilidad diaria se precalcula en una tabla de resúmenes con una tarea de Celery para no recorrer el historial completo en cada visita.

## Technical Context

**Language/Version**: Python 3.12 (backend), JavaScript con React 19 (frontend)

**Primary Dependencies**: Django 5, Django REST Framework, Celery 5 + Celery Beat, React 19, Vite, React Router

**Storage**: PostgreSQL 16 (páginas, resúmenes diarios); Redis 7 (caché de la respuesta pública y broker de Celery)

**Testing**: pytest + pytest-django (backend); Vitest + React Testing Library (frontend)

**Target Platform**: contenedores Linux con Docker Compose en AWS EC2, detrás de Nginx con HTTPS

**Project Type**: web-service + aplicación web (backend y frontend separados)

**Performance Goals**: página en menos de 1 s con 20 servicios y 90 días; 200 visitas por minuto (SC-002, SC-003)

**Constraints**: endpoint público sin autenticación y sin datos sensibles (FR-008); máximo 1 consulta a base de datos por visita con la caché caliente

**Scale/Scope**: una página por usuario, hasta 20 servicios por página, 90 días de historial

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Cumple | Cómo |
|-----------|--------|------|
| I. Stack fijo Django, React y Docker | Sí | Django + DRF, React, Celery y Redis en contenedores de `compose.yaml` |
| II. API primero | Sí | `GET /api/public/status/{slug}` y `/api/status-page/` antes de la interfaz |
| III. Privacidad por defecto | Sí | Serializer público con lista blanca de campos; `404` para páginas ocultas; test SC-005 |
| IV. Pruebas de cada criterio | Sí | Un test por escenario de aceptación en `backend/statuspage/tests/` |
| V. Simplicidad | Sí | Polling cada 60 s en lugar de WebSockets; una página por usuario |

## Project Structure

### Documentation (this feature)

```text
specs/001-pagina-estado-publica/
├── spec.md              # Qué y por qué (/speckit-specify)
├── plan.md              # Este fichero (/speckit-plan)
└── tasks.md             # Tareas (/speckit-tasks)
```

### Source Code (repository root)

```text
backend/
├── statuspage/
│   ├── models.py          # StatusPage, StatusPageService, DailySummary
│   ├── serializers.py     # Serializer privado y serializer público (lista blanca)
│   ├── views.py           # ViewSet privado y vista pública de solo lectura
│   ├── services.py        # Cálculo de estado global y de disponibilidad
│   ├── tasks.py           # Tarea Celery de resúmenes diarios
│   └── tests/
└── vigia/settings.py      # Caché Redis y Celery Beat

frontend/
└── src/
    ├── pages/StatusPublic.jsx     # /status/:slug
    ├── pages/StatusPageEditor.jsx # Panel del propietario
    └── components/UptimeBar.jsx   # Barra de 90 días
```

**Structure Decision**: aplicación web con `backend/` (Django) y `frontend/` (React) separados, que es la estructura actual de Vigía. La funcionalidad se añade como una app Django nueva, `statuspage`.

## Decisiones técnicas

- **Polling cada 60 s en vez de WebSockets (Django Channels)**: cumple SC-004 (menos de 2 minutos) sin añadir un servidor ASGI ni otro contenedor (principio V).
- **Caché de 30 s en Redis por slug**, invalidada al publicar, despublicar o editar la página. Cumple SC-003 sin consultar la base de datos en cada visita.
- **Tabla `DailySummary` precalculada** cada 5 minutos para el día actual y una vez al día para el anterior. Calcular 90 días a partir de las comprobaciones en bruto (hasta 1440 por día y monitor) sería demasiado lento para SC-002.
- **Serializer público con lista blanca de campos** (`fields` explícitos) en lugar de excluir campos: si mañana se añade un campo sensible al modelo, no se publica por accidente (FR-008).
- **Página `404` idéntica** para slug inexistente y página no publicada, para no revelar qué slugs existen.

## Complexity Tracking

> No hay violaciones de la constitución que justificar.
