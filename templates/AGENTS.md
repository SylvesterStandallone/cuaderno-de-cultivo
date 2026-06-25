# Cultivo Templates - Domain Instructions

> **Purpose**: This document contains instructions for the `cultivo/templates/` directory, which houses the server-rendered HTML templates.

---

## Scope & Responsibilities

- **Base Layouts**: The shell templates (e.g., header, footer, generic layouts).
- **Components**: Reusable HTML fragments.
- **Views**: The main page templates that extend base layouts.

## Local Constraints

- **Semantic HTML**: Prioritize semantic HTML5 elements (nav, header, main, footer).
- **Accessibility**: Include ARIA labels, alt text, and ensure keyboard navigation.
- **Logic-less Templates**: Keep complex business logic out of the templates. Pass computed data into the context from the views.
