# Tasks

## 1. Configuración

- [ ] 1.1 Añadir `djangorestframework-simplejwt` a `backend/requirements.txt` y verificar que `docker compose build api` termina sin errores
- [ ] 1.2 Añadir `JWT_SIGNING_KEY` a `.env.example` y a `compose.yaml`, y verificar con `docker compose config` que la variable llega al servicio `api`

## 2. Modelo de usuario

- [ ] 2.1 Crear la app `accounts` con un usuario personalizado que use el email como identificador y verificar que `python manage.py makemigrations` y `migrate` se aplican sin errores
- [ ] 2.2 Configurar `AUTH_USER_MODEL` y los validadores de contraseña (8 caracteres, no solo numérica) y verificar con un test que una contraseña `12345678` se rechaza

## 3. Endpoints de autenticación

- [ ] 3.1 Implementar `POST /api/auth/register` y verificar con tests los escenarios de registro correcto, email duplicado, contraseña débil y datos incompletos
- [ ] 3.2 Configurar `POST /api/auth/login` y `POST /api/auth/refresh` con duraciones de 15 minutos y 7 días, y verificar con tests las credenciales correctas, incorrectas y el refresco caducado
- [ ] 3.3 Activar la lista negra de tokens e implementar `POST /api/auth/logout`, y verificar con un test que un refresco usado tras el logout devuelve `401`
- [ ] 3.4 Añadir el límite de 5 intentos por minuto en el login y verificar con un test que el sexto intento devuelve `429`
- [ ] 3.5 Implementar `GET /api/auth/me` y verificar con un test que devuelve `id`, `email` y fecha de alta

## 4. Protección de la API

- [ ] 4.1 Poner `IsAuthenticated` como permiso por defecto en DRF con excepciones para los endpoints públicos, y verificar con tests que un endpoint privado devuelve `401` sin token y `200` con token válido

## 5. Frontend

- [ ] 5.1 Crear las páginas de registro y login en React con validación de campos y verificar en el navegador que se muestran los errores del backend
- [ ] 5.2 Crear un cliente HTTP que añada `Authorization: Bearer` y renueve el token al recibir `401`, y verificar que la sesión sigue activa pasados 15 minutos
- [ ] 5.3 Añadir el botón de cerrar sesión y verificar que tras pulsarlo una ruta privada redirige al login

## Workflow follow-up

- Archivar el cambio con `/openspec-archive-change add-user-auth` cuando esté revisado.
