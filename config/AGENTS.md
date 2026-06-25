# Cultivo Config - Domain Instructions

> **Purpose**: This document contains instructions for the `cultivo/config/` directory, which centralizes all configuration, environment loading, and deployment settings.

---

## Scope & Responsibilities

- **Environment Management**: Loading variables from `.env` and parsing them into typed structures.
- **Deployment Profiles**: Development, staging, and production settings.
- **Integrations**: Configuration for third-party services (e.g., cloud storage, external APIs).

## Local Constraints

- **No Secrets in Code**: Never hardcode secrets. All secrets must be pulled from environment variables.
- **Fail Fast**: The application should fail at startup if required configuration is missing or malformed.
- **12-Factor Compliance**: Strictly adhere to 12-factor app methodology for configuration.
