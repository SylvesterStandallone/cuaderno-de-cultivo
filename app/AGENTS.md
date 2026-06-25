# Cultivo App - Domain Instructions

> **Purpose**: This document outlines the rules and conventions for the `cultivo/app/` directory, which handles core application logic, centralized routing, and primary entry points.

---

## Scope & Responsibilities

- **Routing**: Central API and view routing happens here.
- **Bootstrapping**: App initialization logic (e.g., middleware, initial setup).
- **Core Logic**: High-level orchestrators that sit above specific feature domains (which belong in `/apps/`).

## Local Constraints

- **Minimal State**: App-level entry files should wire dependencies but avoid heavy business logic.
- **Feature Handoff**: Complex specific features should be delegated to modules in `/apps/`.
- **Verification**: Any changes to routing or middleware require verification across affected downstream routes.
