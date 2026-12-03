# v1.0.0

## What this version claims to deliver
- Cross-tenant access to portfolios, fit/gap reports and assessor overrides is closed (finding A-01 / TI-001): every lookup goes through `for_tenant`, derived from the owning session.
- A quality net: Definition-of-Ready PR gate, tenant-isolation check with a risk register, and a release gate bound to the tag.

## What this version does NOT claim
- Login still takes the tenant from a client header (A-02 / TI-002, P0, open, risk-accepted with owner).
- Tenant context is still resolved from unverified input (A-04) and `TenantScoped` still fails open (A-03).
- No runtime (rspec) tests; the web app was not reviewed.

See `assessment/01-audit.md` and `assessment/03-release-decision.md`.
