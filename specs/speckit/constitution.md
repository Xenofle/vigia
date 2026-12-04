# Vigía Constitution

Vigía es una plataforma de monitorización de servicios web con página de estado pública. Proyecto de fin de ciclo de 2º de Desarrollo de Aplicaciones Web (DAW), curso 2026/2027.

## Core Principles

### I. Stack fijo: Django, React y Docker
El backend MUST ser Django con Django REST Framework y el frontend MUST ser React. Todo servicio (API, frontend, base de datos, colas y tareas periódicas) MUST ejecutarse en un contenedor definido en `compose.yaml`, de modo que `docker compose up` levante el entorno completo. No se añaden lenguajes ni frameworks fuera de este stack sin justificarlo en *Complexity Tracking*.

### II. API primero
Toda funcionalidad MUST exponerse primero como endpoint REST documentado (JSON, códigos HTTP estándar y errores por campo). El frontend React solo consume la API: no hay lógica de negocio en el cliente.

### III. Privacidad por defecto
Los datos de un usuario MUST ser invisibles para los demás. Un recurso ajeno responde `404`, no `403`. Lo único público es lo que el usuario marca explícitamente como público (la página de estado). Los secretos (claves, contraseñas SMTP, tokens) MUST leerse de variables de entorno y nunca versionarse.

### IV. Pruebas de cada criterio de aceptación
Cada escenario de aceptación de una spec MUST tener al menos un test automatizado en el backend (`pytest` con `pytest-django`) antes de dar la funcionalidad por terminada. Los tests se ejecutan dentro del contenedor con `docker compose run --rm api pytest`.

### V. Simplicidad
Se elige la solución más simple que cumpla la spec. Nada de microservicios ni de infraestructura que no pida una funcionalidad concreta. Proyecto individual: cada decisión MUST poder mantenerla una sola persona.

## Restricciones técnicas

- Python 3.12, Django 5, Django REST Framework; React 19 con Vite; PostgreSQL 16; Redis 7 para colas.
- Tareas periódicas y en segundo plano con Celery y Celery Beat, en contenedores propios.
- Despliegue en una VM de AWS EC2 con Nginx como proxy inverso y HTTPS con Let's Encrypt (dominio `jjcm-daw.me`).
- Toda la interfaz en español.

## Flujo de trabajo

- Desarrollo guiado por especificaciones: `/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement` para funcionalidades nuevas; OpenSpec para cambios sobre código existente.
- Commits pequeños con mensajes en español en formato `tipo: descripción` (`feat`, `fix`, `docs`, `test`, `chore`).
- Una rama por funcionalidad, integrada en `main` mediante pull request.

## Governance

Esta constitución prevalece sobre cualquier otra práctica del proyecto. Cada plan MUST pasar el *Constitution Check* antes de implementarse. Cualquier excepción se justifica en la tabla *Complexity Tracking* del plan. Los cambios a esta constitución se versionan en Git e incrementan la versión.

**Version**: 1.0.0 | **Ratified**: 2026-12-04 | **Last Amended**: 2026-12-04
