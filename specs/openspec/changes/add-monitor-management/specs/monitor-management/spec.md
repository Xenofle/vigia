# Spec Delta

## Purpose

Permitir que cada usuario autenticado gestione sus propios monitores, es decir, los servicios que Vigía comprueba de forma periódica, sin acceso a los de otros usuarios.

## ADDED Requirements

### Requirement: Alta de monitor
El sistema SHALL permitir a un usuario autenticado crear un monitor con nombre, tipo (`http` o `tcp`), destino, intervalo de comprobación en segundos y tiempo de espera en segundos. El monitor MUST quedar asociado al usuario y crearse en estado `activo`.

#### Scenario: Alta de monitor HTTP correcta
- **WHEN** un usuario envía `POST /api/monitors/` con nombre `Mi web`, tipo `http`, destino `https://jjcm-daw.me`, intervalo `60` y tiempo de espera `10`
- **THEN** el sistema responde `201` con el monitor creado, su `id` y estado `activo`

#### Scenario: Alta de monitor TCP correcta
- **WHEN** un usuario crea un monitor de tipo `tcp` con destino `db.ejemplo.com:5432`
- **THEN** el sistema responde `201` y guarda host y puerto

#### Scenario: Valores por defecto
- **WHEN** un usuario crea un monitor sin indicar intervalo ni tiempo de espera
- **THEN** el sistema usa un intervalo de `60` segundos y un tiempo de espera de `10` segundos

### Requirement: Validación de los datos del monitor
El sistema MUST rechazar con `400` un monitor cuyos datos no sean válidos, indicando el error de cada campo.

#### Scenario: URL no válida en monitor HTTP
- **WHEN** el tipo es `http` y el destino no empieza por `http://` o `https://`
- **THEN** el sistema responde `400` con un error en el campo `destino`

#### Scenario: Puerto no válido en monitor TCP
- **WHEN** el tipo es `tcp` y el destino no tiene la forma `host:puerto` o el puerto no está entre 1 y 65535
- **THEN** el sistema responde `400` con un error en el campo `destino`

#### Scenario: Intervalo fuera de rango
- **WHEN** el intervalo es menor de 30 segundos o mayor de 3600 segundos
- **THEN** el sistema responde `400` con un error en el campo `intervalo`

#### Scenario: Tiempo de espera mayor que el intervalo
- **WHEN** el tiempo de espera es mayor o igual que el intervalo, o está fuera del rango de 1 a 30 segundos
- **THEN** el sistema responde `400` con un error en el campo `tiempo_espera`

#### Scenario: Nombre repetido
- **WHEN** el usuario ya tiene un monitor con el mismo nombre
- **THEN** el sistema responde `400` con un error en el campo `nombre`

### Requirement: Límite de monitores por usuario
El sistema MUST impedir que un usuario tenga más de 20 monitores.

#### Scenario: Superar el límite
- **WHEN** un usuario con 20 monitores intenta crear otro
- **THEN** el sistema responde `400` con el error `límite de 20 monitores alcanzado` y no crea el monitor

### Requirement: Listado de monitores
El sistema SHALL devolver solo los monitores del usuario autenticado, ordenados por nombre, paginados de 10 en 10 y con filtro opcional por estado.

#### Scenario: Listado de los propios monitores
- **WHEN** un usuario llama a `GET /api/monitors/`
- **THEN** el sistema responde `200` con sus monitores y nunca incluye los de otros usuarios

#### Scenario: Filtro por estado
- **WHEN** un usuario llama a `GET /api/monitors/?estado=pausado`
- **THEN** el sistema devuelve solo sus monitores pausados

#### Scenario: Usuario sin monitores
- **WHEN** un usuario sin monitores pide el listado
- **THEN** el sistema responde `200` con una lista vacía

### Requirement: Consulta, edición y borrado
El sistema SHALL permitir consultar, editar y borrar un monitor solo a su propietario. El borrado MUST eliminar también su historial de comprobaciones.

#### Scenario: Edición correcta
- **WHEN** el propietario envía `PATCH /api/monitors/{id}/` con un nuevo intervalo válido
- **THEN** el sistema responde `200` y aplica el nuevo intervalo desde la siguiente comprobación

#### Scenario: Borrado correcto
- **WHEN** el propietario envía `DELETE /api/monitors/{id}/`
- **THEN** el sistema responde `204` y el monitor y su historial dejan de existir

#### Scenario: Monitor de otro usuario
- **WHEN** un usuario intenta consultar, editar o borrar un monitor que pertenece a otro usuario
- **THEN** el sistema responde `404`, sin revelar que el monitor existe

#### Scenario: Monitor inexistente
- **WHEN** un usuario usa un `id` que no existe
- **THEN** el sistema responde `404`

### Requirement: Pausa y reanudación
El sistema SHALL permitir pausar un monitor para que deje de comprobarse sin borrar su configuración ni su historial, y reanudarlo después.

#### Scenario: Pausar un monitor
- **WHEN** el propietario envía `POST /api/monitors/{id}/pause`
- **THEN** el monitor pasa a estado `pausado` y no se realizan más comprobaciones

#### Scenario: Reanudar un monitor
- **WHEN** el propietario envía `POST /api/monitors/{id}/resume` sobre un monitor pausado
- **THEN** el monitor vuelve a estado `activo` y se comprueba en el siguiente ciclo

#### Scenario: Pausar un monitor ya pausado
- **WHEN** el propietario pausa un monitor que ya está pausado
- **THEN** el sistema responde `200` sin cambios

### Requirement: Acceso autenticado
El sistema MUST exigir un usuario autenticado en todos los endpoints de `/api/monitors/`.

#### Scenario: Petición sin autenticar
- **WHEN** un cliente llama a `GET /api/monitors/` sin token de acceso
- **THEN** el sistema responde `401`
