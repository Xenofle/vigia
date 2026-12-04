# Design

## Context

El backend ya autentica a los usuarios con JWT (capacidad `user-auth`). La comprobación periódica de los servicios se hará en un proceso aparte que leerá los monitores activos de la base de datos. Ver `proposal.md` para la motivación.

## Goals / Non-Goals

**Goals:**
- API REST completa para los monitores, aislada por usuario.
- Un modelo de datos que sirva tanto para monitores HTTP como TCP.

**Non-Goals:**
- Ejecutar las comprobaciones: aquí solo se gestiona la configuración.
- Otros tipos de monitor (ping ICMP, DNS, palabra clave en la página).
- Monitores compartidos entre usuarios o equipos.

## Decisions

- **Un solo modelo `Monitor` con campo `tipo`** en lugar de un modelo por tipo. Los dos tipos comparten casi todos los campos; la validación del destino según el tipo se hace en el serializer. Alternativa descartada: herencia multitabla de Django, que añade complejidad y consultas extra.
- **`ModelViewSet` de DRF con `get_queryset()` filtrado por `request.user`**. Así un monitor ajeno nunca está en el queryset y el resultado natural es `404` en vez de `403`, que es lo que pide la spec para no revelar su existencia.
- **Acciones `pause` y `resume` con `@action`** en lugar de editar el estado con `PATCH`. Son operaciones con significado propio e idempotentes, y quedan más claras en la API.
- **Restricción única `(usuario, nombre)`** en la base de datos, además de la validación del serializer, para evitar duplicados en peticiones simultáneas.
- **Borrado en cascada (`on_delete=CASCADE`)** del historial de comprobaciones al borrar un monitor.
- **Paginación `PageNumberPagination` de 10** y filtro por estado con `django-filter`.

## Risks / Trade-offs

- [Un usuario podría saturar a un tercero con intervalos muy bajos] → intervalo mínimo de 30 segundos y máximo de 20 monitores por usuario.
- [Usar Vigía para escanear puertos de redes ajenas] → el límite de monitores y el intervalo mínimo lo hacen poco práctico; se revisará antes de abrir el registro al público.
- [El borrado en cascada elimina historial que podría interesar] → el frontend pide confirmación y propone pausar en lugar de borrar.

## Migration Plan

1. Aplicar la migración que crea la tabla de monitores.
2. Desplegar el frontend con las nuevas páginas.
3. Rollback: revertir la migración con `python manage.py migrate monitors zero` y volver a la imagen anterior.
