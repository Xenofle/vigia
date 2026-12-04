# Feature Specification: Página de estado pública

**Feature Branch**: `001-pagina-estado-publica`

**Created**: 2026-12-04

**Status**: Draft

**Input**: User description: "Página de estado pública de los servicios: cada usuario puede publicar una página, sin login, que muestre si sus servicios funcionan, su disponibilidad de los últimos 90 días y las incidencias recientes, como status.github.com."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Consultar el estado actual de los servicios (Priority: P1)

Un cliente del usuario de Vigía entra en `https://jjcm-daw.me/status/mi-empresa` sin iniciar sesión y ve, de un vistazo, si los servicios funcionan: un estado global en la parte superior y la lista de servicios con su estado actual.

**Why this priority**: es el motivo de existir de la página. Sin esto no hay página de estado; con solo esto ya aporta valor (menos consultas de "¿está caído?").

**Independent Test**: crear una página con dos monitores, uno caído y otro operativo, abrir su URL en una ventana privada y comprobar los estados mostrados.

**Acceptance Scenarios**:

1. **Given** una página publicada con todos sus monitores operativos, **When** un visitante abre su URL, **Then** ve el estado global "Todos los sistemas operativos" en verde y cada servicio con el estado "Operativo".
2. **Given** una página con un monitor caído, **When** un visitante abre su URL, **Then** el estado global es "Interrupción parcial" en rojo y ese servicio aparece como "Caído".
3. **Given** una página con un monitor que responde con lentitud (más de 2 segundos), **When** un visitante abre su URL, **Then** ese servicio aparece como "Degradado" en ámbar.
4. **Given** una página publicada, **When** un visitante la abre, **Then** no ve en ningún momento la URL, IP o puerto reales de los servicios, solo el nombre público que eligió el propietario.

---

### User Story 2 - Crear y publicar la página de estado (Priority: P2)

El usuario autenticado crea su página de estado desde su panel: elige un título, una dirección (`slug`) y qué monitores aparecen y con qué nombre público. Puede despublicarla en cualquier momento.

**Why this priority**: es necesaria para que exista la página, pero en una primera demo la página se puede crear desde el admin de Django; por eso va detrás de la visualización.

**Independent Test**: desde el panel, crear una página con el slug `mi-empresa`, añadir un monitor, publicarla, abrirla sin sesión y después despublicarla.

**Acceptance Scenarios**:

1. **Given** un usuario autenticado con monitores, **When** crea una página con título, slug `mi-empresa` y dos monitores, y la publica, **Then** la página es accesible en `/status/mi-empresa`.
2. **Given** un slug ya usado por otro usuario, **When** el usuario intenta usarlo, **Then** el sistema le indica que no está disponible.
3. **Given** una página publicada, **When** el usuario la despublica, **Then** su URL devuelve una página "No encontrada".

---

### User Story 3 - Ver el historial de disponibilidad (Priority: P3)

El visitante ve, debajo de cada servicio, una barra de 90 días donde cada día tiene un color según su disponibilidad y el porcentaje de disponibilidad del periodo.

**Why this priority**: da confianza y transparencia, pero el estado actual (US1) ya resuelve la necesidad principal.

**Independent Test**: cargar datos de prueba de comprobaciones de 90 días y comprobar los colores y el porcentaje mostrados.

**Acceptance Scenarios**:

1. **Given** un servicio con un 100 % de comprobaciones correctas un día, **When** el visitante mira la barra, **Then** ese día se muestra en verde.
2. **Given** un día con una disponibilidad inferior al 99 %, **When** el visitante pasa el ratón (o toca) ese día, **Then** ve la fecha, el porcentaje y la duración total de las caídas.
3. **Given** un servicio creado hace 10 días, **When** el visitante mira la barra, **Then** los días anteriores a su creación aparecen en gris como "Sin datos" y no cuentan para el porcentaje.

---

### User Story 4 - Ver las incidencias recientes (Priority: P3)

El visitante ve la lista de incidencias de los últimos 14 días: servicio afectado, inicio, fin y duración, con las que siguen abiertas destacadas arriba.

**Why this priority**: complementa el estado actual. Depende de la funcionalidad `002-alertas-caidas`, que es la que registra las incidencias.

**Independent Test**: provocar una caída de un monitor, comprobar que la incidencia aparece "En curso" y, al recuperarse, que muestra su duración.

**Acceptance Scenarios**:

1. **Given** una incidencia abierta, **When** el visitante abre la página, **Then** la ve arriba con la etiqueta "En curso" y la hora de inicio.
2. **Given** ninguna incidencia en 14 días, **When** el visitante abre la página, **Then** ve el texto "Sin incidencias en los últimos 14 días".

### Edge Cases

- ¿Qué ve el visitante si un monitor de la página está **pausado**? Aparece como "En mantenimiento" en gris y no cuenta para el estado global.
- ¿Y si **todos** los monitores están caídos? Estado global "Interrupción grave" en rojo.
- ¿Qué pasa si un monitor **todavía no tiene ninguna comprobación**? Aparece como "Sin datos" y no afecta al estado global.
- ¿Qué pasa si el slug **no existe** o la página no está publicada? Página "No encontrada" con código HTTP `404`, sin indicar si existe pero está oculta.
- ¿Y si el propietario **borra** un monitor que estaba en la página? Desaparece de la página sin dar error.
- ¿Y si el slug lleva **mayúsculas, espacios o tildes**? Se rechaza: solo minúsculas, números y guiones, entre 3 y 40 caracteres, sin palabras reservadas (`admin`, `api`, `status`, `login`).
- ¿Qué pasa con **muchas visitas** a la vez (por ejemplo, durante una caída, cuando más gente consulta)? La respuesta se sirve desde caché y no consulta la base de datos en cada visita.
- ¿Y si la **API no responde** cuando el visitante ya tiene la página abierta? Se mantiene el último estado mostrado con el aviso "No se ha podido actualizar".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST permitir a cada usuario autenticado crear una única página de estado con título, slug y una lista ordenada de monitores propios con un nombre público para cada uno.
- **FR-002**: System MUST validar que el slug sea único en todo el sistema, tenga entre 3 y 40 caracteres, use solo minúsculas, números y guiones y no sea una palabra reservada.
- **FR-003**: System MUST servir la página publicada en `/status/{slug}` sin autenticación y responder `404` si no existe o no está publicada.
- **FR-004**: System MUST mostrar para cada servicio uno de estos estados: Operativo, Degradado (tiempo de respuesta mayor de 2 segundos), Caído, En mantenimiento (pausado) o Sin datos.
- **FR-005**: System MUST calcular el estado global: "Todos los sistemas operativos" si todos están operativos; "Rendimiento degradado" si alguno está degradado y ninguno caído; "Interrupción parcial" si alguno está caído; "Interrupción grave" si todos están caídos. Los servicios en mantenimiento o sin datos no cuentan.
- **FR-006**: System MUST mostrar para cada servicio una barra de 90 días con la disponibilidad diaria (verde ≥ 99,9 %; ámbar entre 99 % y 99,9 %; rojo < 99 %; gris sin datos) y el porcentaje de disponibilidad del periodo con dos decimales.
- **FR-007**: System MUST mostrar las incidencias de los últimos 14 días de los monitores de la página, con las abiertas primero.
- **FR-008**: System MUST NOT exponer en la página ni en su API pública el destino real (URL, IP o puerto) de ningún monitor, ni el email del propietario.
- **FR-009**: System MUST actualizar la información de la página abierta cada 60 segundos sin que el visitante recargue.
- **FR-010**: Users MUST be able to publicar y despublicar su página en cualquier momento; los cambios se ven en menos de 60 segundos.
- **FR-011**: System MUST servir la página correctamente en móvil (ancho mínimo de 360 px) y con un contraste de color AA, sin depender solo del color para indicar el estado (texto e icono acompañan al color).

### Key Entities

- **Página de estado**: pertenece a un usuario. Título, slug único, si está publicada y fechas de creación y modificación.
- **Servicio de la página**: relaciona la página con un monitor del propietario. Nombre público y posición en la lista.
- **Resumen diario**: disponibilidad de un monitor en un día (comprobaciones totales, correctas y minutos de caída). Se calcula a partir del historial de comprobaciones.
- **Incidencia**: definida en `002-alertas-caidas`. Monitor, inicio, fin y estado.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un visitante identifica si hay un problema en menos de 5 segundos desde que abre la página (estado global visible sin desplazarse).
- **SC-002**: La página carga en menos de 1 segundo con 20 servicios y 90 días de historial, medido desde la VM de producción.
- **SC-003**: La página aguanta 200 visitas por minuto sin errores y sin superar el 50 % de CPU de la VM.
- **SC-004**: Un cambio de estado de un monitor se refleja en la página abierta en menos de 2 minutos.
- **SC-005**: Ninguna respuesta pública contiene destinos reales de los monitores (comprobado con un test que busca la URL del monitor en el HTML y en el JSON).
- **SC-006**: Un usuario nuevo crea y publica su página en menos de 3 minutos sin instrucciones.

## Assumptions

- Las capacidades `user-auth` y `monitor-management` (especificadas con OpenSpec) ya existen.
- El historial de comprobaciones y las incidencias los genera `002-alertas-caidas`.
- Una página por usuario en esta versión; varias páginas por usuario quedan fuera.
- Sin dominio propio por página (por ejemplo, `status.miempresa.com`): todas cuelgan de `jjcm-daw.me/status/`.
- Sin suscripción de visitantes a avisos por email en esta versión.
