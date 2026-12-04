# Design

## Context

Vigía tiene un backend Django con Django REST Framework (DRF) y un frontend React servido aparte, ambos en contenedores con Docker Compose. El frontend y la API se comunican por HTTP con JSON. Ver `proposal.md` para la motivación.

## Goals / Non-Goals

**Goals:**
- Autenticación sin estado entre React y la API, válida también para futuros clientes (por ejemplo, una app móvil).
- Reutilizar el sistema de usuarios y de contraseñas de Django.

**Non-Goals:**
- Inicio de sesión con Google o GitHub.
- Recuperación de contraseña por email (cambio posterior).
- Roles y permisos de equipo: en esta versión cada usuario solo ve lo suyo.

## Decisions

- **JWT con `djangorestframework-simplejwt`** en lugar de sesiones con cookie. El frontend y la API van en contenedores distintos, y con JWT se evita configurar CSRF y cookies entre orígenes. Alternativa descartada: `TokenAuthentication` de DRF, porque sus tokens no caducan.
- **Usuario personalizado con email como identificador** (`AbstractUser` con `USERNAME_FIELD = "email"`). Se hace al principio porque cambiar el modelo de usuario después obliga a rehacer migraciones.
- **Lista negra de tokens de refresco** (`token_blacklist` de simplejwt) para que el logout invalide de verdad el token de refresco.
- **Limitación de intentos** con el `throttling` de DRF (`5/min` por IP en el login), sin dependencias nuevas.
- **Token de acceso en memoria y token de refresco en `localStorage`** en el frontend. Es la opción más sencilla para el alcance del proyecto; el riesgo se recoge abajo.

## Risks / Trade-offs

- [Un XSS podría leer el token de refresco de `localStorage`] → React escapa el contenido por defecto, no se usa `dangerouslySetInnerHTML` y el token de acceso dura solo 15 minutos.
- [Cambiar el modelo de usuario con datos ya creados] → se aplica antes de tener datos reales; en desarrollo se recrea la base de datos.
- [La clave de firma de los JWT expuesta en el repositorio] → se lee de la variable de entorno `JWT_SIGNING_KEY` del fichero `.env`, que no se versiona.

## Migration Plan

1. Desplegar el backend con el nuevo modelo de usuario y aplicar migraciones.
2. Desplegar el frontend con las pantallas de login y registro.
3. Rollback: volver a la imagen anterior de ambos contenedores; las tablas nuevas no afectan a la versión anterior.
