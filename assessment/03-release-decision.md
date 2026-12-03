# 03 - Release decision: v1.0.0

## Decision: **BLOCKED**

## What the gate checked
`release.yml` on tag `v1.0.0`: release notes present, unit tests of the checks, and the tenant-isolation check in release mode (any open P0/P1 blocks, risk register ignored).

## What it found
- A-01 (cross-tenant access to portfolios) is fixed; the check is green for it.
- A-02 (P0): login still signs a token for any tenant named in a client header. Open.
- Not detected by the gate but known and open: A-03 (P1), A-04 (P1), A-05 (P1), A-06 (P1) - see `01-audit.md`.

## Recommendation
Do not release to a client. Tenant isolation is the product's core promise and an authenticated admin can still cross tenants (A-02), which would make the A-01 fix moot.

To unblock: (1) add `users.tenant_id` and reject login for a tenant the user does not belong to, (2) stop trusting client-supplied tenant input, (3) make `TenantScoped` fail closed, (4) add two-tenant request specs in CI.

## If someone insists on shipping
Only with written risk acceptance by the owner below and the mitigation active: no public exposure of `/auth/login` (network allow-list), single-tenant deployment per customer, and the P1 list reviewed. Expiry of acceptance: 2026-12-31 (see `quality/known_risks.json`).

## Risk owner
Nurmawaddah (owner of TI-002 and the open P1s until reassigned).

## Where to see the status
GitHub Actions run `release-gate` for the tag and the release titled `v1.0.0 - BLOCKED` (pre-release).
