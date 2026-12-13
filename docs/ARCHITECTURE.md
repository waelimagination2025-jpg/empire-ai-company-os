# Architecture

- FastAPI control plane and REST APIs.
- SQLite persistence with company-scoped entities.
- Company registry, departments, agent role registry, task queue, workflow registry.
- Explicit approval records for high/critical risk tasks.
- Audit events for key mutations.
- Static executive dashboard.

This is a single-user local MVP. SaaS readiness requires authenticated principals, tenant-aware authorization, database isolation, secret management, migrations, backups, rate limits, observability, and independent security assessment.
