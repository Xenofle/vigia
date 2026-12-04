# Implementation Plan: Detección de caídas, incidencias y alertas por email

**Branch**: `002-alertas-caidas` | **Date**: 2026-12-04 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-alertas-caidas/spec.md`

## Summary

Un proceso periódico (Celery Beat) lanza cada 10 segundos una tarea que encola las comprobaciones de los monitores a los que les toca. Cada comprobación la ejecuta un worker de Celery con `httpx` (HTTP) o `socket` (TCP), guarda el resultado y pasa por una máquina de estados sencilla por monitor que abre o cierra incidencias según los fallos y aciertos consecutivos. Al cambiar de estado se encola el envío del email, con reintentos.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: Django 5, Django REST Framework, Celery 5 + Celery Beat, httpx

**Storage**: PostgreSQL 16 (comprobaciones, incidencias, notificaciones); Redis 7 como broker de Celery

**Testing**: pytest + pytest-django; `respx` para simular respuestas HTTP; `freezegun` para controlar el tiempo

**Target Platform**: contenedores Linux con Docker Compose en AWS EC2

**Project Type**: web-service (lógica de backend; la interfaz se limita al historial y al interruptor de avisos)

**Performance Goals**: 20 monitores cada 60 s sin retrasos de más de 10 s (SC-004)

**Constraints**: un único email por cambio de estado aunque se reinicien los contenedores (SC-005); credenciales SMTP fuera del repositorio

**Scale/Scope**: hasta 20 monitores por usuario; unos pocos usuarios en la demo; 90 días de historial

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Cumple | Cómo |
|-----------|--------|------|
| I. Stack fijo Django, React y Docker | Sí | Celery worker y Celery Beat como servicios de `compose.yaml` con la misma imagen del backend |
| II. API primero | Sí | `GET /api/monitors/{id}/incidents/` y campo `alertas_activas` en el monitor |
| III. Privacidad por defecto | Sí | Incidencias filtradas por propietario; credenciales SMTP en `.env` |
| IV. Pruebas de cada criterio | Sí | Tests de la máquina de estados con tiempo y respuestas simulados |
| V. Simplicidad | Sí | Celery (ya previsto en la constitución) en lugar de un sistema de colas aparte; solo email |

## Project Structure

### Documentation (this feature)

```text
specs/002-alertas-caidas/
├── spec.md              # Qué y por qué (/speckit-specify)
├── plan.md              # Este fichero (/speckit-plan)
└── tasks.md             # Tareas (/speckit-tasks)
```

### Source Code (repository root)

```text
backend/
├── checks/
│   ├── models.py          # CheckResult, Incident, Notification
│   ├── checkers.py        # check_http(), check_tcp()
│   ├── state.py           # Máquina de estados: abrir y cerrar incidencias
│   ├── tasks.py           # schedule_due_checks, run_check, send_alert, purge_old_results
│   ├── emails.py          # Plantillas de los emails de caída y recuperación
│   ├── views.py           # Historial de incidencias
│   └── tests/
└── vigia/celery.py

compose.yaml               # Servicios worker, beat y mailpit (solo desarrollo)
```

**Structure Decision**: nueva app Django `checks` dentro del `backend/` existente. Worker y Beat usan la misma imagen que la API con distinto comando, así no hay que mantener otra imagen.

## Decisiones técnicas

- **Celery Beat cada 10 s + "a quién le toca"** en lugar de una tarea periódica por monitor. Con muchos monitores, registrar una tarea programada por cada uno complica editar intervalos; así el intervalo se lee siempre de la base de datos (cumple el margen de 10 s de FR-001).
- **Contadores `fallos_consecutivos` y `aciertos_consecutivos` en el monitor**, actualizados con `select_for_update()` dentro de una transacción. Evita que dos workers procesen a la vez el mismo monitor y abran dos incidencias.
- **Restricción única parcial en base de datos**: como máximo una incidencia abierta por monitor. Es la garantía final contra duplicados tras reinicios (SC-005).
- **Marca `email_caida_enviado` en la incidencia** antes de dar por terminado el envío, y la tarea de email con `acks_late`. Si el worker cae a mitad, el email se reintenta, pero no se envía dos veces una vez marcado.
- **Detección de fallo propio** (FR-008): al final de cada ciclo se calcula el porcentaje de fallos; si supera el 80 % no se abren incidencias en ese ciclo.
- **Mailpit en desarrollo** para ver los emails en `http://localhost:8025` sin enviar nada real.
- **`httpx` con `follow_redirects=True` y `max_redirects=5`**, y verificación de certificado activada.

## Complexity Tracking

> No hay violaciones de la constitución que justificar.
