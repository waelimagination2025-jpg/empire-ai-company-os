# ADR-001 — Authentication, Owner Approval and Tenant Isolation

Status: PROPOSED — NOT IMPLEMENTED
Date: 2026-12-16
Applies to: EMPIRE AI Company OS v0.1

## 1. Current security boundary

The existing repository explicitly describes a single-user local MVP. Its current API has no authenticated principal, company reads are not bound to a principal, `GET /api/events` returns events across all companies, and approval decisions are accepted without proving the approver's identity. The current design MUST NOT be exposed to an untrusted network or represented as SaaS-ready.

Until this ADR is implemented and independently tested:
- bind the development server to loopback only (`127.0.0.1`);
- do not port-forward or publish the API;
- use synthetic data only;
- do not store customer secrets, credentials, financial records or sensitive personal data;
- treat the existing approval endpoint as a workflow demo, not a genuine owner-authorization control.

## 2. Target identity model

Use a verified authentication provider (OIDC Authorization Code + PKCE for browser clients) when multi-user access is introduced. The API validates issuer, audience, signature, expiry, not-before and nonce/state at the appropriate client boundary. The API constructs an immutable request principal from verified claims:
- `subject_id`: stable provider subject;
- `tenant_id`: tenant membership resolved server-side;
- `roles`: server-side role assignments;
- `scopes`: least-privilege permissions.

Never trust `tenant_id`, `company_id`, role or owner identity supplied by request JSON as proof of authorization. A user may belong to multiple tenants only through an explicit membership table and active-tenant selection validated against that table.

For a strictly local single-user mode, prefer loopback-only access and OS account isolation over inventing a weak shared-password scheme. If a local credential is later added, store only a strong password hash or protected secret reference; never hardcode a default token in source or commit it to Git.

## 3. Authorization rules

- Company list/read: return only companies for which the authenticated subject has active membership.
- Company-scoped writes: resolve company from the route, then verify active membership and required role before mutation.
- Department, agent, task and workflow queries: include tenant/company scope in every SQL predicate; do not fetch by resource ID alone.
- Approvals: require `owner` or explicitly delegated `approver` role in the same tenant; record verified subject, timestamp, decision, reason and immutable task-version/hash.
- Execution: revalidate approval against the exact task version and required policy at execution time; reject stale approvals.
- Events: require tenant membership and scope query by tenant/company; never return a global unfiltered event feed.
- Health endpoint: expose no tenant data or secrets.

Authorization must be deny-by-default. A missing principal or missing membership is a 401/403, not an implicit local admin.

## 4. Data model changes required

Before multi-user mode:
- tenants;
- users (or external subject references);
- tenant_memberships with role, status and timestamps;
- approval records with approver subject, tenant, task version/hash, decision, timestamp and rationale;
- events with non-null tenant/company and actor subject;
- migration/version metadata.

Use foreign keys and uniqueness constraints to prevent cross-tenant references. SQLite may remain a local single-user store; multi-tenant production requires a separately assessed database and isolation strategy. Do not claim row-level security where the selected database does not provide it.

## 5. Atomic audit contract

Every security-relevant state transition must insert its audit event in the same database transaction as the business mutation:
1. open one connection/transaction;
2. perform scoped authorization and validate current state;
3. update/insert business row;
4. insert audit event with actor and tenant context;
5. commit once.

If the audit insert fails, the business mutation must roll back. Audit failure must fail closed. Do not log secrets, tokens, raw credentials or sensitive payloads. Add an append-only policy and integrity monitoring before production.

## 6. Required regression tests

| ID | Scenario | Expected |
|---|---|---|
| EOS-AUTH-01 | Request without verified principal | 401 |
| EOS-AUTH-02 | Authenticated user without tenant membership | 403 |
| EOS-TENANT-01 | User A reads company B by changing path ID | 404/403; no data |
| EOS-TENANT-02 | User A reads company B events | no events / 403 |
| EOS-TENANT-03 | User A creates agent using company B department ID | 400/403; no row |
| EOS-OWNER-01 | Non-owner approves high-risk task | 403; no approval |
| EOS-OWNER-02 | Owner approves then task changes | execution denied until reapproval |
| EOS-AUDIT-01 | Audit insert fails after business write | transaction rollback |
| EOS-AUDIT-02 | Events endpoint returns only current tenant | no cross-tenant rows |
| EOS-SECRET-01 | Source/config scan for committed credentials | no secrets |

Tests must use isolated temporary databases and deterministic fake identity claims; no real customer identities or production credentials.

## 7. Rollout gates

1. Implement schema migration and a test principal provider.
2. Implement centralized authentication/authorization dependencies.
3. Add tenant scoping to every endpoint and event query.
4. Make approvals identity-bound and version-bound.
5. Make business mutations and audit writes atomic.
6. Run full regression/security tests and static analysis.
7. Conduct independent security review.
8. Only then consider an explicitly approved pilot; public deployment is a separate owner-gated decision.

## 8. Non-goals

This ADR does not authorize a production deployment, select a commercial identity vendor, purchase a subscription, create a public SaaS, or enable autonomous external actions. It does not claim that the current code satisfies any of these controls.
