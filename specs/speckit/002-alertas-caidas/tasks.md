---
description: "Lista de tareas de detección de caídas, incidencias y alertas por email"
---

# Tasks: Detección de caídas, incidencias y alertas por email

**Input**: Design documents from `/specs/002-alertas-caidas/`

**Prerequisites**: plan.md, spec.md

**Tests**: incluidos, porque la constitución (principio IV) exige un test por escenario de aceptación.

**Organization**: tareas agrupadas por historia de usuario.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: se puede hacer en paralelo (ficheros distintos, sin dependencias)
- **[Story]**: historia de usuario a la que pertenece (US1, US2...)

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Celery, Redis y Mailpit en Docker

- [ ] T001 Añadir `celery`, `redis`, `httpx`, `respx` y `freezegun` a `backend/requirements.txt`
- [ ] T002 Crear `backend/vigia/celery.py` y cargarlo desde `backend/vigia/__init__.py`
- [ ] T003 Añadir a `compose.yaml` los servicios `redis`, `worker`, `beat` y `mailpit` (este último solo en desarrollo)
- [ ] T004 [P] Añadir `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` y `DEFAULT_FROM_EMAIL` a `.env.example`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: comprobaciones y modelos que necesitan todas las historias

**⚠️ CRITICAL**: ninguna historia puede empezar hasta terminar esta fase

- [ ] T005 Crear la app `checks` con los modelos `CheckResult`, `Incident` (restricción única de una abierta por monitor) y `Notification`, y su migración, en `backend/checks/models.py`
- [ ] T006 Añadir al modelo `Monitor` los campos `fallos_consecutivos`, `aciertos_consecutivos`, `ultima_comprobacion` y `alertas_activas` en `backend/monitors/models.py`
- [ ] T007 [P] Implementar `check_http()` y `check_tcp()` con los casos de fallo de la spec en `backend/checks/checkers.py`
- [ ] T008 [P] Tests de `checkers.py` con `respx` (5xx, 4xx, tiempo agotado, DNS, TLS, redirecciones) en `backend/checks/tests/test_checkers.py`
- [ ] T009 Implementar las tareas `schedule_due_checks` (cada 10 s) y `run_check` en `backend/checks/tasks.py`

**Checkpoint**: Vigía comprueba los monitores y guarda resultados

---

## Phase 3: User Story 1 - Aviso de caída (Priority: P1) 🎯 MVP

**Goal**: abrir incidencia tras 3 fallos y avisar por email una sola vez

**Independent Test**: parar un contenedor de prueba y ver el email en Mailpit en menos de 3 minutos

### Tests for User Story 1 ⚠️

- [ ] T010 [P] [US1] Tests de los 3 escenarios de aceptación (3 fallos abren, 1-2 fallos no, sin emails repetidos) en `backend/checks/tests/test_state.py`
- [ ] T011 [P] [US1] Test de fallo propio: más del 80 % de monitores fallando no abre incidencias, en `backend/checks/tests/test_self_failure.py`

### Implementation for User Story 1

- [ ] T012 [US1] Implementar la apertura de incidencias con `select_for_update()` en `backend/checks/state.py`
- [ ] T013 [US1] Implementar la tarea `send_alert` con 3 reintentos (1, 5 y 15 min) y el registro en `Notification` en `backend/checks/tasks.py`
- [ ] T014 [US1] Crear la plantilla del email de caída (texto y HTML) en `backend/checks/emails.py` y `backend/checks/templates/`
- [ ] T015 [US1] Implementar la detección de fallo propio (FR-008) en `backend/checks/tasks.py`

**Checkpoint**: el aviso de caída funciona de extremo a extremo

---

## Phase 4: User Story 2 - Aviso de recuperación (Priority: P1)

**Goal**: cerrar la incidencia tras 2 aciertos y avisar con la duración

**Independent Test**: arrancar de nuevo el contenedor de prueba y ver el email de recuperación

### Tests for User Story 2 ⚠️

- [ ] T016 [P] [US2] Tests de cierre tras 2 aciertos, de no cierre con un acierto aislado y de cierre al pausar el monitor en `backend/checks/tests/test_state.py`
- [ ] T017 [P] [US2] Test de reinicio: una incidencia abierta no se duplica ni repite email (SC-005) en `backend/checks/tests/test_restart.py`

### Implementation for User Story 2

- [ ] T018 [US2] Implementar el cierre de incidencias y el cierre por pausa en `backend/checks/state.py`
- [ ] T019 [US2] Crear la plantilla del email de recuperación con la duración en `backend/checks/emails.py`

**Checkpoint**: US1 y US2 completan el ciclo caída-recuperación

---

## Phase 5: User Story 3 - Historial de incidencias (Priority: P2)

**Goal**: el usuario consulta las incidencias de sus monitores

**Independent Test**: provocar dos caídas y verlas en el panel

- [ ] T020 [P] [US3] Tests del endpoint (orden, paginación, `404` para monitores ajenos) en `backend/checks/tests/test_incidents_api.py`
- [ ] T021 [US3] Implementar `GET /api/monitors/{id}/incidents/` en `backend/checks/views.py`
- [ ] T022 [US3] Mostrar el historial en el detalle del monitor en `frontend/src/pages/MonitorDetail.jsx`

---

## Phase 6: User Story 4 - Desactivar avisos (Priority: P3)

**Goal**: interruptor de avisos por monitor

**Independent Test**: avisos desactivados, caída provocada, incidencia registrada y ningún email

- [ ] T023 [P] [US4] Test de incidencia registrada sin email con `alertas_activas = False` en `backend/checks/tests/test_state.py`
- [ ] T024 [US4] Respetar `alertas_activas` en `send_alert` y exponer el campo en el serializer de monitores
- [ ] T025 [US4] Añadir el interruptor "Avisos por email" en `frontend/src/pages/MonitorDetail.jsx`

---

## Phase 7: Polish & Cross-Cutting Concerns

- [ ] T026 [P] Tarea diaria `purge_old_results` que borra comprobaciones de más de 90 días (FR-011)
- [ ] T027 Prueba de 24 h con 20 monitores en la VM midiendo los retrasos (SC-004)
- [ ] T028 Documentar la configuración SMTP y Mailpit en el `README.md` del proyecto

---

## Dependencies & Execution Order

- **Setup (Phase 1)** → **Foundational (Phase 2)** → historias.
- **US1** es el MVP. **US2** depende de US1 (necesita incidencias abiertas).
- **US3** y **US4** dependen solo de la fase 2 y de los modelos de US1.
- La historia US4 de `001-pagina-estado-publica` necesita el modelo `Incident` de esta funcionalidad.
