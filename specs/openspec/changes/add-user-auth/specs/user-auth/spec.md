# Spec Delta

## Purpose

Identificar a cada usuario de Vigía mediante email y contraseña y proteger la API privada para que cada usuario solo pueda acceder a sus propios datos.

## ADDED Requirements

### Requirement: Registro de usuario
El sistema SHALL permitir crear una cuenta con un email único y una contraseña de al menos 8 caracteres que no sea solo numérica. El email MUST guardarse en minúsculas y la contraseña MUST almacenarse cifrada, nunca en texto plano.

#### Scenario: Registro correcto
- **WHEN** un visitante envía `POST /api/auth/register` con un email no registrado y una contraseña válida
- **THEN** el sistema crea la cuenta y responde `201` con el `id` y el `email`, sin incluir la contraseña

#### Scenario: Email ya registrado
- **WHEN** un visitante se registra con un email que ya existe, aunque esté escrito con otras mayúsculas
- **THEN** el sistema responde `400` con el error `email ya registrado` y no crea otra cuenta

#### Scenario: Contraseña débil
- **WHEN** un visitante se registra con una contraseña de menos de 8 caracteres o solo numérica
- **THEN** el sistema responde `400` indicando qué regla no cumple

#### Scenario: Datos incompletos
- **WHEN** falta el email o la contraseña, o el email no tiene formato válido
- **THEN** el sistema responde `400` con un error por cada campo incorrecto

### Requirement: Inicio de sesión
El sistema SHALL autenticar al usuario con email y contraseña y devolver un token de acceso válido durante 15 minutos y un token de refresco válido durante 7 días.

#### Scenario: Credenciales correctas
- **WHEN** un usuario envía `POST /api/auth/login` con su email y contraseña correctos
- **THEN** el sistema responde `200` con un token `access` y un token `refresh`

#### Scenario: Credenciales incorrectas
- **WHEN** el email no existe o la contraseña no coincide
- **THEN** el sistema responde `401` con el mismo mensaje genérico en ambos casos, sin revelar si el email está registrado

#### Scenario: Demasiados intentos fallidos
- **WHEN** se producen 5 intentos fallidos desde la misma IP en menos de 1 minuto
- **THEN** el sistema responde `429` a los siguientes intentos hasta que pase el minuto

### Requirement: Renovación del token de acceso
El sistema SHALL emitir un nuevo token de acceso a partir de un token de refresco válido, sin pedir de nuevo la contraseña.

#### Scenario: Refresco válido
- **WHEN** el cliente envía `POST /api/auth/refresh` con un token de refresco válido y no caducado
- **THEN** el sistema responde `200` con un nuevo token `access`

#### Scenario: Refresco caducado o inválido
- **WHEN** el token de refresco está caducado, mal formado o ha sido invalidado
- **THEN** el sistema responde `401` y el cliente MUST volver a iniciar sesión

### Requirement: Cierre de sesión
El sistema SHALL invalidar el token de refresco del usuario al cerrar sesión, de forma que no pueda volver a usarse.

#### Scenario: Logout correcto
- **WHEN** un usuario autenticado envía `POST /api/auth/logout` con su token de refresco
- **THEN** el sistema responde `205` y ese token de refresco deja de ser aceptado en `/api/auth/refresh`

### Requirement: Protección de la API privada
El sistema MUST rechazar cualquier petición a los endpoints privados de `/api/` que no incluya un token de acceso válido en la cabecera `Authorization: Bearer`. Los endpoints de registro, login, refresco y la página de estado pública quedan excluidos.

#### Scenario: Petición sin token
- **WHEN** un cliente llama a un endpoint privado sin cabecera `Authorization`
- **THEN** el sistema responde `401` sin devolver datos

#### Scenario: Token caducado
- **WHEN** un cliente usa un token de acceso caducado
- **THEN** el sistema responde `401` con el código `token_not_valid`

#### Scenario: Token válido
- **WHEN** un cliente llama a un endpoint privado con un token de acceso válido
- **THEN** el sistema procesa la petición en nombre de ese usuario

### Requirement: Datos del usuario autenticado
El sistema SHALL devolver los datos básicos del usuario que hace la petición.

#### Scenario: Consulta del perfil
- **WHEN** un usuario autenticado llama a `GET /api/auth/me`
- **THEN** el sistema responde `200` con su `id`, `email` y fecha de alta
