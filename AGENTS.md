# Cultivo - Domain Instructions

> **Purpose**: This is the top-level domain instructions file for the `cultivo` project. It acts as the parent document for all subdirectories within `cultivo/`, defining shared conventions, responsibilities, and routing to deeper documentation.

---

## Directory Index

- `/app/` - Core application logic, entry points, routing. See [app/AGENTS.md](file:///c:/Users/Ivan/Desktop/grow-app/cultivo/app/AGENTS.md)
- `/apps/` - Django or project-specific sub-applications. See [apps/AGENTS.md](file:///c:/Users/Ivan/Desktop/grow-app/cultivo/apps/AGENTS.md)
- `/config/` - Configuration, environment variables, and deployment settings. See [config/AGENTS.md](file:///c:/Users/Ivan/Desktop/grow-app/cultivo/config/AGENTS.md)
- `/db/` - Database schemas, models, and migrations. See [db/AGENTS.md](file:///c:/Users/Ivan/Desktop/grow-app/cultivo/db/AGENTS.md)
- `/static/` - Static assets, design system tokens, CSS/JS. See [static/AGENTS.md](file:///c:/Users/Ivan/Desktop/grow-app/cultivo/static/AGENTS.md)
- `/templates/` - HTML templates, layout, component structures. See [templates/AGENTS.md](file:///c:/Users/Ivan/Desktop/grow-app/cultivo/templates/AGENTS.md)

## Global Constraints

- Inherits all core principles from `../AGENTS.md` (e.g. Structured Reflection, verification gates, DOX framework).
- **Narrow Scope**: Fixes and feature additions should target specific subdirectories.
- Updates to cross-cutting concerns (e.g., changes to environment variables) must be reflected here or in `/config/AGENTS.md` and propagated down as needed.
