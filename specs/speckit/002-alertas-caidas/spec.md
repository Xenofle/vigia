# Feature Specification: Detección de caídas, incidencias y alertas por email

**Feature Branch**: `002-alertas-caidas`

**Created**: 2026-12-04

**Status**: Draft

**Input**: User description: "Detección de caídas, incidencias y alertas por email: Vigía comprueba cada monitor según su intervalo, abre una incidencia cuando un servicio cae, la cierra cuando se recupera y avisa al propietario por email en ambos casos, sin falsas alarmas por un fallo puntual."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Recibir un aviso cuando un servicio cae (Priority: P1)

El usuario tiene su web vigilada en Vigía. Si deja de responder, recibe un email en pocos minutos con el servicio afectado, la hora y el motivo del fallo, sin tener que estar mirando el panel.

**Why this priority**: es el valor principal de una herramienta de monitorización: enterarse de la caída antes que los clientes.

**Independent Test**: crear un monitor contra un contenedor de prueba, parar el contenedor y comprobar que llega un email en menos de 3 minutos (en desarrollo, en Mailpit).

**Acceptance Scenarios**:

1. **Given** un monitor HTTP activo con intervalo de 60 s, **When** el servicio falla en 3 comprobaciones seguidas, **Then** el sistema abre una incidencia y envía un email al propietario con el nombre del monitor, la hora de inicio y el motivo del fallo.
2. **Given** un monitor activo, **When** el servicio falla en 1 o 2 comprobaciones y la siguiente es correcta, **Then** no se abre ninguna incidencia ni se envía ningún email.
3. **Given** una incidencia ya abierta, **When** el servicio sigue fallando, **Then** no se envían más emails por esa misma incidencia.

---

### User Story 2 - Recibir un aviso cuando el servicio se recupera (Priority: P1)

Cuando el servicio vuelve a funcionar, el usuario recibe otro email que confirma la recuperación e indica cuánto ha durado la caída.

**Why this priority**: sin el aviso de recuperación el usuario no sabe cuándo puede dejar de preocuparse. Forma pareja con US1.

**Independent Test**: con la incidencia de US1 abierta, arrancar de nuevo el contenedor y comprobar el email de recuperación con la duración.

**Acceptance Scenarios**:

1. **Given** una incidencia abierta, **When** el servicio responde correctamente en 2 comprobaciones seguidas, **Then** el sistema cierra la incidencia con su hora de fin y envía un email de recuperación con la duración total.
2. **Given** una incidencia abierta, **When** el servicio responde bien una vez y vuelve a fallar, **Then** la incidencia sigue abierta y no se envía email de recuperación.

---

### User Story 3 - Consultar el historial de incidencias (Priority: P2)

El usuario ve en su panel las incidencias de cada monitor: inicio, fin, duración, motivo y estado (abierta o resuelta).

**Why this priority**: permite analizar la fiabilidad del servicio, pero el aviso por email (US1 y US2) ya cubre la necesidad urgente.

**Independent Test**: provocar dos caídas y comprobar que el panel lista ambas con sus datos, la más reciente primero.

**Acceptance Scenarios**:

1. **Given** un monitor con incidencias, **When** el usuario abre su detalle, **Then** ve la lista paginada con la más reciente primero.
2. **Given** un usuario, **When** intenta ver las incidencias de un monitor de otro usuario, **Then** el sistema responde "No encontrado".

---

### User Story 4 - Desactivar los avisos de un monitor (Priority: P3)

El usuario puede desactivar los emails de un monitor concreto (por ejemplo, un servicio de pruebas) sin dejar de vigilarlo ni de registrar sus incidencias.

**Why this priority**: es una comodidad para evitar ruido; no es imprescindible para la primera versión.

**Independent Test**: desactivar los avisos de un monitor, provocar una caída y comprobar que se registra la incidencia pero no llega email.

**Acceptance Scenarios**:

1. **Given** un monitor con los avisos desactivados, **When** se abre una incidencia, **Then** la incidencia se registra y no se envía email.

### Edge Cases

- ¿Qué pasa si el servicio **tarda más que el tiempo de espera**? Cuenta como fallo con el motivo "Tiempo de espera agotado (10 s)".
- ¿Qué cuenta como **fallo en un monitor HTTP**? Error de red, DNS que no resuelve, certificado TLS no válido, tiempo agotado o un código de respuesta 4xx o 5xx. Las redirecciones (3xx) se siguen hasta 5 saltos y cuenta el código final.
- ¿Y en un **monitor TCP**? Que no se pueda abrir la conexión al puerto dentro del tiempo de espera.
- ¿Qué pasa si **cae Vigía** (o la VM se reinicia) durante una incidencia? Al volver, la incidencia sigue abierta y se cierra con normalidad cuando el servicio se recupera. No se envían emails duplicados.
- ¿Y si la **VM de Vigía se queda sin conexión a internet**? Todos los monitores fallarían a la vez. Si más del 80 % de los monitores activos fallan en el mismo ciclo, el sistema no abre incidencias en ese ciclo y lo registra como posible problema propio.
- ¿Qué pasa si **falla el envío del email** (servidor SMTP caído)? Se reintenta 3 veces con 1, 5 y 15 minutos de espera. Si falla todo, se registra el error y la incidencia sigue su curso.
- ¿Y si el usuario **pausa el monitor** con una incidencia abierta? La incidencia se cierra con el motivo "Monitor pausado" y no se envía email de recuperación.
- ¿Y si **borra el monitor**? Sus incidencias se borran con él (definido en `monitor-management`).
- ¿Y si el usuario **cambia el intervalo** con una incidencia abierta? Se aplica en la siguiente comprobación; la incidencia no se ve afectada.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST comprobar cada monitor activo según su intervalo, con un margen máximo de 10 segundos, y guardar el resultado (fecha, correcto o fallo, tiempo de respuesta, código HTTP y motivo del fallo).
- **FR-002**: System MUST considerar fallo los casos descritos en *Edge Cases* para HTTP y TCP.
- **FR-003**: System MUST abrir una incidencia tras 3 fallos consecutivos y no abrir otra mientras haya una abierta para el mismo monitor.
- **FR-004**: System MUST cerrar la incidencia tras 2 comprobaciones correctas consecutivas, guardando la hora de fin y la duración.
- **FR-005**: System MUST enviar un email al propietario al abrir la incidencia y otro al cerrarla, como máximo uno de cada por incidencia.
- **FR-006**: El email de caída MUST incluir el nombre del monitor, la hora de inicio (zona horaria Europe/Madrid), el motivo del último fallo y un enlace al detalle en Vigía. El de recuperación MUST incluir además la duración.
- **FR-007**: System MUST reintentar 3 veces el envío de un email fallido (1, 5 y 15 minutos) y registrar el error si todos fallan.
- **FR-008**: System MUST NOT abrir incidencias en un ciclo en el que fallen más del 80 % de los monitores activos (con un mínimo de 5 monitores), y MUST registrar ese ciclo como posible fallo de conectividad propio.
- **FR-009**: Users MUST be able to ver el historial paginado de incidencias de sus monitores y nunca las de otros usuarios.
- **FR-010**: Users MUST be able to activar y desactivar los avisos por email de cada monitor; por defecto están activados.
- **FR-011**: System MUST conservar el resultado de cada comprobación durante 90 días y borrar automáticamente los más antiguos.

### Key Entities

- **Comprobación**: resultado de una prueba a un monitor. Fecha, correcto o fallo, tiempo de respuesta, código HTTP y motivo.
- **Incidencia**: periodo en que un monitor ha estado caído. Monitor, inicio, fin, duración, motivo, estado (abierta o resuelta) y si se enviaron los emails.
- **Notificación**: registro de cada email enviado o fallido. Incidencia, tipo (caída o recuperación), destinatario, fecha, intentos y resultado.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Con un intervalo de 60 s, el email de caída llega en menos de 4 minutos desde que el servicio deja de responder.
- **SC-002**: Un único fallo aislado nunca genera una alerta (0 falsas alarmas en 24 h de pruebas con fallos aislados provocados).
- **SC-003**: El 100 % de las incidencias abiertas tiene su email de caída enviado o un error registrado tras los reintentos.
- **SC-004**: Vigía comprueba 20 monitores con intervalo de 60 s durante 24 h sin retrasos de más de 10 s, en la VM de producción.
- **SC-005**: Tras reiniciar todos los contenedores, ninguna incidencia abierta se duplica ni se envía dos veces su email.

## Assumptions

- Los monitores, sus tipos, intervalos y estados vienen de `monitor-management` (OpenSpec).
- El destinatario de los emails es el email de la cuenta del propietario (`user-auth`); no hay destinatarios adicionales en esta versión.
- Envío por SMTP con credenciales en variables de entorno; en desarrollo se usa Mailpit para ver los emails sin enviarlos.
- Otros canales (Telegram, Slack, SMS, webhooks) quedan fuera de esta versión.
- La página de estado pública (`001-pagina-estado-publica`) muestra las incidencias que se registran aquí.
