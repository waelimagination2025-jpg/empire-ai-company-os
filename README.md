# EMPIRE AI COMPANY OS

A modular, local-first multi-company operating system foundation for controlled AI workforce orchestration. This release provides a working MVP: company registry, departments, agent registry, task queue, workflow execution, approval gates, audit events, SQLite storage, REST API, dashboard, and tests.

## Status and honesty

- **Implemented:** company/department/agent/task/workflow/approval APIs, simple deterministic workflow executor, SQLite persistence, approval gate, audit events, dashboard, CI, tests.
- **Not claimed:** production ERP, live financial ledger, real CRM/email integrations, autonomous payments, production multi-tenancy certification, or a deployed SaaS.
- Demo agent records are role definitions, not separate running AI models. Workflow outputs are explicitly marked as local MVP execution.

## Quick start (Python 3.11+)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# Set a fresh local token before starting the API:
# PowerShell:
$env:EMPIRE_OS_OWNER_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(32))"
# Linux/macOS:
# export EMPIRE_OS_OWNER_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
uvicorn app.main:app --reload
```

Dashboard: http://127.0.0.1:8000 · API docs: http://127.0.0.1:8000/docs.

The dashboard asks for the owner token; it is held in page memory only and is not persisted. API clients must send the `X-Owner-Token` header. The health endpoint remains public. If the environment token is absent, protected API access fails closed with HTTP 503.

## Core API

- `GET/POST /api/companies`
- `GET/POST /api/companies/{id}/departments`
- `GET/POST /api/companies/{id}/agents`
- `GET/POST /api/companies/{id}/tasks`
- `POST /api/tasks/{id}/execute`
- `POST /api/tasks/{id}/approve`
- `GET/POST /api/workflows`
- `GET /api/events`

## Governance

Task execution is a deterministic MVP workflow, not an autonomous agent claim. Tasks marked high-risk require approval before execution. No payment, public publishing, contract, destructive operation, or external communication connector is included. A single shared owner token gates the local pilot API; it is not production identity management, multi-tenant authorization, RBAC, or an identity provider. Before SaaS deployment, add per-user authentication, tenant authorization, database-level isolation, secret management, security review, and penetration tests.

## Tests

```bash
pytest -q
```
