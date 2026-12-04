---
description: "Lista de tareas de la página de estado pública"
---

# Tasks: Página de estado pública

**Input**: Design documents from `/specs/001-pagina-estado-publica/`

**Prerequisites**: plan.md, spec.md

**Tests**: incluidos, porque la constitución (principio IV) exige un test por escenario de aceptación.

**Organization**: tareas agrupadas por historia de usuario para poder implementarlas y probarlas por separado.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: se puede hacer en paralelo (ficheros distintos, sin dependencias)
- **[Story]**: historia de usuario a la que pertenece (US1, US2...)

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: preparar la app y la infraestructura

- [ ] T001 Crear la app Django `statuspage` en `backend/statuspage/` y registrarla en `backend/vigia/settings.py`
- [ ] T002 [P] Configurar la caché de Django con Redis en `backend/vigia/settings.py`
- [ ] T003 [P] Añadir la ruta `/status/:slug` en `frontend/src/main.jsx` con React Router

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: modelos y cálculos que necesitan todas las historias

**⚠️ CRITICAL**: ninguna historia puede empezar hasta terminar esta fase

- [ ] T004 Crear los modelos `StatusPage`, `StatusPageService` y `DailySummary` y su migración en `backend/statuspage/models.py`
- [ ] T005 Implementar el cálculo del estado de un servicio y del estado global (FR-004, FR-005) en `backend/statuspage/services.py`
- [ ] T006 [P] Tests del cálculo de estados, incluidos pausados y sin datos, en `backend/statuspage/tests/test_services.py`

**Checkpoint**: base lista; las historias pueden empezar

---

## Phase 3: User Story 1 - Consultar el estado actual (Priority: P1) 🎯 MVP

**Goal**: un visitante sin sesión ve el estado global y el de cada servicio

**Independent Test**: página con un monitor caído y otro operativo, abierta en ventana privada

### Tests for User Story 1 ⚠️

- [ ] T007 [P] [US1] Tests de los 4 escenarios de aceptación y del `404` en `backend/statuspage/tests/test_public_view.py`
- [ ] T008 [P] [US1] Test que comprueba que la URL real del monitor no aparece en la respuesta pública (SC-005) en `backend/statuspage/tests/test_privacy.py`

### Implementation for User Story 1

- [ ] T009 [US1] Crear el serializer público con lista blanca de campos en `backend/statuspage/serializers.py`
- [ ] T010 [US1] Crear la vista pública `GET /api/public/status/{slug}` sin autenticación y con caché de 30 s en `backend/statuspage/views.py`
- [ ] T011 [US1] Crear la página `frontend/src/pages/StatusPublic.jsx` con estado global, lista de servicios, iconos y textos además del color (FR-011)
- [ ] T012 [US1] Añadir el refresco cada 60 s y el aviso "No se ha podido actualizar" en `frontend/src/pages/StatusPublic.jsx`

**Checkpoint**: la página pública funciona con páginas creadas desde el admin

---

## Phase 4: User Story 2 - Crear y publicar la página (Priority: P2)

**Goal**: el usuario gestiona su página desde el panel

**Independent Test**: crear, publicar y despublicar la página `mi-empresa` desde el panel

### Tests for User Story 2 ⚠️

- [ ] T013 [P] [US2] Tests de validación del slug (único, formato, palabras reservadas) y de publicar/despublicar en `backend/statuspage/tests/test_owner_api.py`

### Implementation for User Story 2

- [ ] T014 [US2] Crear el ViewSet privado `/api/status-page/` limitado a una página por usuario e invalidar la caché al guardar en `backend/statuspage/views.py`
- [ ] T015 [US2] Crear el editor `frontend/src/pages/StatusPageEditor.jsx` con selección y orden de monitores y nombre público

**Checkpoint**: US1 y US2 funcionan por separado

---

## Phase 5: User Story 3 - Historial de disponibilidad (Priority: P3)

**Goal**: barra de 90 días y porcentaje de disponibilidad

**Independent Test**: datos de prueba de 90 días y comprobación de colores y porcentaje

### Tests for User Story 3 ⚠️

- [ ] T016 [P] [US3] Tests del cálculo de disponibilidad diaria, de los umbrales de color y de los días "Sin datos" en `backend/statuspage/tests/test_uptime.py`

### Implementation for User Story 3

- [ ] T017 [US3] Crear la tarea Celery que calcula `DailySummary` y programarla en Celery Beat en `backend/statuspage/tasks.py`
- [ ] T018 [US3] Añadir los 90 días al serializer público en `backend/statuspage/serializers.py`
- [ ] T019 [US3] Crear el componente `frontend/src/components/UptimeBar.jsx` con el detalle del día al pasar el ratón o tocar

---

## Phase 6: User Story 4 - Incidencias recientes (Priority: P3)

**Goal**: lista de incidencias de 14 días

**Independent Test**: provocar una caída y ver la incidencia "En curso" y después cerrada

**Depends on**: modelo `Incident` de `002-alertas-caidas`

- [ ] T020 [P] [US4] Tests de la lista de incidencias (abiertas primero, texto sin incidencias) en `backend/statuspage/tests/test_incidents_public.py`
- [ ] T021 [US4] Añadir las incidencias de 14 días al serializer público en `backend/statuspage/serializers.py`
- [ ] T022 [US4] Mostrar la lista de incidencias en `frontend/src/pages/StatusPublic.jsx`

---

## Phase 7: Polish & Cross-Cutting Concerns

- [ ] T023 [P] Comprobar la página en 360 px y el contraste AA (FR-011)
- [ ] T024 Prueba de carga de 200 visitas por minuto contra la VM (SC-003)
- [ ] T025 Documentar la página de estado en el `README.md` del proyecto

---

## Dependencies & Execution Order

- **Setup (Phase 1)** → **Foundational (Phase 2)** → historias.
- **US1** es el MVP y no depende de otras historias.
- **US2** y **US3** dependen solo de la fase 2.
- **US4** depende además de `002-alertas-caidas`.
- Las tareas marcadas con **[P]** dentro de una fase se pueden hacer a la vez.
