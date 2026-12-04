# Especificaciones de Vigía

Esta carpeta contiene las especificaciones de cuatro funcionalidades de **Vigía**, mi plataforma de monitorización de servicios web con página de estado pública (Django + React + Docker). Dos están hechas con **OpenSpec** y dos con **GitHub Spec Kit**.

| Funcionalidad | Herramienta | Carpeta |
|---|---|---|
| Autenticación de usuarios (registro, login JWT, logout) | OpenSpec | `openspec/changes/add-user-auth/` |
| Gestión de monitores (CRUD, pausa, límites) | OpenSpec | `openspec/changes/add-monitor-management/` |
| Página de estado pública | Spec Kit | `speckit/001-pagina-estado-publica/` |
| Detección de caídas, incidencias y alertas por email | Spec Kit | `speckit/002-alertas-caidas/` |

Las cuatro dependen unas de otras en este orden: autenticación → monitores → alertas → página de estado.

## Estructura

```text
specs/
├── README.md                         # Este fichero
├── openspec/                         # Raíz de OpenSpec (el CLI funciona desde specs/)
│   ├── config.yaml                   # Contexto del proyecto y reglas para la IA
│   ├── specs/                        # Specs vigentes (se rellenan al archivar)
│   └── changes/
│       ├── add-user-auth/
│       │   ├── proposal.md           # Por qué y qué cambia
│       │   ├── design.md             # Decisiones técnicas
│       │   ├── tasks.md              # Tareas con su verificación
│       │   └── specs/user-auth/spec.md            # Requisitos y escenarios
│       └── add-monitor-management/
│           └── (mismos ficheros)     # specs/monitor-management/spec.md
└── speckit/
    ├── constitution.md               # Principios del proyecto (/speckit-constitution)
    ├── 001-pagina-estado-publica/
    │   ├── spec.md                   # Historias de usuario, requisitos, criterios (/speckit-specify)
    │   ├── plan.md                   # Contexto técnico y decisiones (/speckit-plan)
    │   └── tasks.md                  # Tareas por historia de usuario (/speckit-tasks)
    └── 002-alertas-caidas/
        └── (mismos ficheros)
```

## OpenSpec

**Qué es:** un marco ligero que separa lo que el sistema ya hace (`openspec/specs/`) de lo que se propone cambiar (`openspec/changes/`). Cada cambio describe solo la diferencia (*delta*) con secciones `ADDED`, `MODIFIED` o `REMOVED Requirements`.

**Por qué lo he usado para autenticación y monitores:** son cambios sobre el backend Django que ya existe. Se apoyan en piezas que ya tengo (el usuario de Django, Django REST Framework, el modelo de monitor) y lo que más importa es dejar claro qué comportamiento añaden. El formato de requisitos con escenarios `WHEN/THEN` encaja muy bien con una API REST: cada escenario es casi un test.

**Cómo lo he usado:**

```bash
npm install -g @fission-ai/openspec@latest     # requiere Node.js 22.12 o superior
openspec init --tools claude --language es     # crea openspec/ y las skills de Claude Code
# En Claude Code:
/openspec-propose añadir autenticación de usuarios con JWT
/openspec-propose añadir la gestión de monitores
# Revisión y ajuste de los ficheros generados, y validación:
openspec validate --all --strict
```

Los dos cambios están en fase de **propuesta revisada** (pasos 1 a 3 del flujo). Los pasos siguientes son implementar (`/openspec-apply-change`) y archivar (`/openspec-archive-change`), que pasa los requisitos a `openspec/specs/` como specs vigentes. No los he archivado porque archivar significa que el código ya está hecho.

**Formato:** encabezados estructurales y palabras clave `SHALL/MUST` en inglés (los necesita el validador) y el contenido en español.

## GitHub Spec Kit

**Qué es:** un kit de GitHub (CLI `specify` y plantillas) con un flujo por fases: constitución → especificación → plan → tareas → implementación. Cada funcionalidad tiene su carpeta numerada con `spec.md`, `plan.md` y `tasks.md`.

**Por qué lo he usado para la página de estado y las alertas:** son funcionalidades nuevas desde cero, con varias historias de usuario y decisiones técnicas importantes (Celery, caché con Redis, cómo evitar falsas alarmas). Aquí me interesa separar el **qué** (`spec.md`, sin tecnología) del **cómo** (`plan.md`). La constitución también me obliga a comprobar que cada plan respeta las reglas del proyecto (stack fijo, API primero, privacidad).

**Cómo lo he usado:**

```bash
uv tool install specify-cli                    # requiere Python 3.11+ y uv
specify init --here --integration claude       # crea .specify/ y las skills de Claude Code
# En Claude Code:
/speckit-constitution principios de Vigía: Django, React, Docker, API primero, privacidad...
/speckit-specify página de estado pública de los servicios...
/speckit-plan Django REST Framework, Celery, Redis, React con polling cada 60 s
/speckit-tasks
```

Spec Kit crea las funcionalidades en `specs/NNN-nombre/` en la raíz del repositorio. Las he movido a `specs/speckit/` para seguir la estructura pedida, y he copiado la constitución (`.specify/memory/constitution.md`) a `speckit/constitution.md`.

**Formato:** encabezados de la plantilla en inglés; identificadores `FR-`, `SC-`, `US`, `T` y escenarios `Given/When/Then`.

## Comparación personal

| | OpenSpec | Spec Kit |
|---|---|---|
| Punto de partida | Código que ya existe | Funcionalidad nueva |
| Unidad de trabajo | Un cambio (*delta*) | Una funcionalidad completa |
| Ficheros por spec | proposal, design, tasks, spec | spec, plan, tasks (+ constitución común) |
| Formato de requisitos | `Requirement` + `Scenario` WHEN/THEN | User stories priorizadas + `FR-` + `SC-` |
| Validación automática | Sí (`openspec validate`) | No; revisión con `/speckit-analyze` |
| Ceremonia | Poca | Más fases, pero más completa |

**Lo que me ha gustado de OpenSpec** es que es rápido y que `openspec validate --strict` detecta errores de formato (escenarios sin `WHEN/THEN` o requisitos sin `SHALL`). También que cada cambio deja claro qué se añade y qué se modifica. Para ir añadiendo cosas a un proyecto que ya está en marcha es lo más práctico.

**Lo que me ha gustado de Spec Kit** es que obliga a pensar en las historias de usuario por prioridad, en los criterios de éxito medibles y en los casos límite antes que en la tecnología. La constitución sirve de lista de comprobación para cada plan. A cambio, tiene más ficheros y pasos, y para un cambio pequeño sería demasiado.

**Mi criterio:** OpenSpec para cambios y mejoras sobre lo que ya funciona; Spec Kit para funcionalidades grandes y nuevas en las que hay que tomar decisiones de arquitectura. En los dos casos la spec es Markdown dentro del repositorio y se revisa como el código.

## Comprobar las specs

```bash
cd specs
openspec list                     # cambios y número de tareas
openspec validate --all --strict  # valida las specs de OpenSpec
```
