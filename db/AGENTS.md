# Cultivo Database - Domain Instructions

> **Purpose**: This document contains instructions for the `cultivo/db/` directory, dealing with database schemas, ORM configurations, migrations, and the data access layer.

---

## Scope & Responsibilities

- **Models**: Database models representing the schema.
- **Migrations**: Automated schema migration scripts.
- **Data Access**: Query builders or repository layers to isolate the rest of the application from direct database calls.

## Local Constraints

- **Migration Discipline**: Never manually alter the database schema without a corresponding migration script.
- **Query Optimization**: Be mindful of N+1 query problems. Use joins or eager loading where appropriate.
- **Testing**: All complex queries and repository functions must be unit tested against a test database.
