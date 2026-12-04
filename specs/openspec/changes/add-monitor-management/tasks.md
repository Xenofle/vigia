# Tasks

## 1. Modelo de datos

- [ ] 1.1 Crear la app `monitors` con el modelo `Monitor` (usuario, nombre, tipo, destino, intervalo, tiempo de espera, estado, fechas) y la restricción única `(usuario, nombre)`, y verificar que la migración se aplica con `python manage.py migrate`
- [ ] 1.2 Registrar el modelo en el admin de Django y verificar que se puede crear un monitor desde `/admin`

## 2. Validación

- [ ] 2.1 Crear el serializer con la validación del destino según el tipo, los rangos de intervalo y tiempo de espera y los valores por defecto, y verificar con tests cada escenario de "Validación de los datos del monitor"
- [ ] 2.2 Añadir la comprobación del límite de 20 monitores y verificar con un test que el monitor número 21 devuelve `400`

## 3. API REST

- [ ] 3.1 Implementar el `ModelViewSet` en `/api/monitors/` filtrado por usuario y verificar con tests el alta, la consulta, la edición y el borrado
- [ ] 3.2 Verificar con un test que un usuario recibe `404` al acceder al monitor de otro usuario y `401` sin token
- [ ] 3.3 Añadir la paginación de 10 y el filtro `?estado=` y verificar con tests el listado vacío y el filtrado
- [ ] 3.4 Implementar las acciones `pause` y `resume` y verificar con tests los cambios de estado y que pausar dos veces devuelve `200`

## 4. Frontend

- [ ] 4.1 Crear la página de listado con estado, filtro y paginación y verificar en el navegador que solo aparecen los monitores del usuario
- [ ] 4.2 Crear el formulario de alta y edición con los errores por campo del backend y verificar que un intervalo de 10 segundos muestra el error en su campo
- [ ] 4.3 Añadir los botones de pausar, reanudar y borrar (con confirmación) y verificar que el estado cambia sin recargar la página

## Workflow follow-up

- Archivar el cambio con `/openspec-archive-change add-monitor-management` cuando esté revisado.
