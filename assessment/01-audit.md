# 01 - Audit

## Method and limits (read first)
Static review of `api/` (controllers, middleware, models, schema, seeds, k8s). Nothing was executed end to end and the `web/` app was not reviewed. Product spec lives only in an external wiki, which was not used as ground truth (assumption: no spec = every finding below is "built wrong against intent" unless marked MISSING SPEC). Severity per the brief: P0 objective unreachable/unsafe, P1 wrong data/logic underneath, P2 limited, P3 cosmetic. Ranked highest first.

## Ship / do-not-ship
**Do not ship.** Tenant isolation is the product's core promise and 3 of its layers are weak. A-01 is fixed; A-02, A-03, A-04 are open. Gate before any client sees it: bind users to a tenant, never trust client-supplied tenant input, make scoping fail closed, add runtime request specs.

## Systemic pattern
Tenant isolation is opt-in per model (`default_scope`), tables without their own `tenant_id` (portfolios, skills, fit/gap, overrides) fall outside it, controllers load records with `Model.find(params[:id])`, and the tenant itself is taken from client-controlled input (header, unverified JWT claim, referer). Every new endpoint or table re-creates the same hole unless a check forces the scoped path.

## Findings
| ID | Sev | Type | Finding | Impact | How found | Status |
|----|-----|------|---------|--------|-----------|--------|
| A-01 | P0 | built wrong | `Portfolio/PortfolioSkill/FitGapReport.find(params[:id])` unscoped in `portfolios_controller` and `portfolio_skills_controller` (fitgap, export, regenerate, override) | An assessor of tenant A can read, export, regenerate and **override levels of tenant B's candidates** (data integrity) | Read controllers + models: these models are not `TenantScoped` and have no `tenant_id` (schema.rb) | **Fixed** (`for_tenant`, check TI-001) |
| A-02 | P0 | built wrong | `authentication#resolve_scheme` signs a JWT for the tenant in header `X-Tenant-Scheme`; `users` has no tenant column | Any admin can mint a token for any tenant, defeating all isolation | Read `authentication_controller.rb`, `schema.rb` (users) | **Open**, risk-accepted (TI-002, owner Nurmawaddah) |
| A-03 | P1 | built wrong | `TenantScoped` default_scope returns `all` when no tenant is set | Any code path without tenant context (jobs, sockets, bugs) sees every tenant's rows; fails open. Likely relied on by background code (not verified) | Read `tenant_scoped.rb` | **Open** |
| A-04 | P1 | built wrong | `TenantResolverMiddleware` sets tenant from an **unverified** JWT claim, then header, then referer | On endpoints without JWT (candidate flow) tenant is attacker-chosen; elsewhere tenant is set before the token is verified | Read middleware (`decode_without_verification`) | **Open** |
| A-05 | P1 | built wrong | `sessions#audio_complete` (invite token only, no JWT) ends the session as `all_covered` without re-checking coverage (comment admits it) | Sessions can be closed early and stored with a false `end_reason`, producing portfolios from incomplete coverage | Read `sessions_controller.rb` | **Open** |
| A-06 | P1 | built wrong | Override flow destroys the fit/gap report then enqueues regeneration | If the worker fails the report is gone: data loss until regenerated | Read `portfolio_skills_controller.rb` | **Open** |
| A-07 | P1 | MISSING INPUTS | No tests, no CI, no PR template, no PRD/acceptance criteria in the repo (spec only in external wiki) | Nobody can say if anything is correct; regressions ship silently | Repo inventory | **Partly fixed**: DoR gate + CI added; runtime tests still missing |
| A-08 | P2 | MISSING SPEC | Roles undefined: login admits `admin` only, `ASSESSOR_ROLES` includes `assessor` which `User::ROLES` cannot hold, seeds print a `student` token | Unclear who may do what; assessor role unreachable | Read auth, user model, seeds | **Open** |
| A-09 | P2 | built wrong | Sample config `ALLOWED_ORIGINS: "*"`; JWT secret deliberately shared with another product; login falls back to tenant `'test-corp'` | Larger blast radius if the secret leaks; unsafe defaults | Read sample config, `json_web_token.rb`, login | **Open** |
| A-10 | P2 | built wrong | Committed internal identifiers (container registry path, internal hostnames, company name in comments and `k8s/`) | Information leak in a public repo | grep | **Fixed** (removed, history rewritten) |
