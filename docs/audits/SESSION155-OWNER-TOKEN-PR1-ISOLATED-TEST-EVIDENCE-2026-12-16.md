# EMPIRE AI Company OS — PR #1 Owner Token Gate Test Evidence
Date: 2026-12-16 (owner local date)
Repository: waelimagination2025-jpg/empire-ai-company-os
PR: #1 — Fail closed on unauthenticated owner API access
Candidate branch: security/owner-token-gate-20261216
Candidate head: a4e0b16e3e84502ba1318a23cf88e86c7beb562a
Read-back source blobs:
- app/main.py: 848fab4c6de7b1cb91947676f885c6ca24f61eb5
- tests/test_api.py: 44c003e37f2084a527cb90bd8ad8f3b55a4232e5
Audit branch: audit/owner-token-pr1-isolated-tests-20261216

## Test run
A local isolated project was reconstructed from GitHub-read-back source for app/main.py, app/db.py, app/schemas.py, and tests/test_api.py. The tests were executed with the locally installed FastAPI/TestClient/httpx/pytest runtime.

Command: `python -m pytest -q`
Result: 4 passed, 0 failed, 2 deprecation warnings, exit code 0.

## Coverage
- Existing company/task/approval path remains functional under a valid synthetic owner token.
- Department-to-company scoping rejects a department belonging to a different company.
- Public health endpoint remains accessible while protected API access fails closed with HTTP 503 when no owner token is configured.
- Missing and incorrect owner token values are rejected with HTTP 401.

## Limits
- This was a reconstructed isolated project, not a Git clone or full repository-native checkout.
- The owner-token branch is a shared single-owner pilot gate; it is not per-user authentication, RBAC, tenant identity, database-level tenant isolation, or an identity provider.
- No production data, external APIs, payments, real credentials, merge, deployment or publication were used.
- Two FastAPI `on_event` deprecation warnings occurred; no test failures.
- The PR remains Draft/Open/Unmerged. CI on its later candidate commits has succeeded, but no PR merge or release is implied.

## Acceptance
ISOLATED OWNER-TOKEN API TESTS 4/4 PASS / SINGLE-OWNER PILOT SECURITY GATE ONLY / MULTI-TENANT SECURITY NOT VERIFIED / NOT PRODUCTION READY.
