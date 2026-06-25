# Cultivo Apps - Domain Instructions

> **Purpose**: This document contains instructions for the `cultivo/apps/` directory, which houses the individual, feature-scoped sub-applications.

---

## Scope & Responsibilities

- **Feature Modularity**: Each subdirectory within `/apps/` represents a logically distinct feature or domain.
- **Encapsulation**: Apps should minimize tight coupling with other apps. They should expose clean interfaces or APIs.
- **Business Logic**: This is where core business rules, views, and services for specific features reside.

## Local Constraints

- **Single Responsibility**: Do not mix concerns. A billing app should not handle user authentication.
- **Local Rules**: If a specific app is highly complex, it should have its own `AGENTS.md` further clarifying its internal structure.
- **Database Access**: Apps should define their own models/schemas interacting with the patterns defined in `/db/AGENTS.md`.
