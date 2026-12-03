# 02 - Quality system

## What it is
Three small checks, each catching one class of failure. Everything runs in GitHub Actions on Python 3 only (no Ruby/DB), in seconds.

| Check | Where | Protects | Blocks |
|-------|-------|----------|--------|
| Definition of Ready | `.github/pull_request_template.md`, `.github/scripts/dor_check.py`, job `definition-of-ready` | No spec link, no Given/When/Then, no design plan, or code changed without a test file | PR merge (when marked required) |
| Tenant-isolation check | `tools/quality/check.py`, job `quality-checks` | A-01 class: controllers loading tenant-less models without `for_tenant`; A-02: tenant taken from a client header at login | PR on any finding not in the risk register |
| Release gate | `.github/workflows/release.yml` | Any open P0/P1 finding, even if risk-accepted | The tag: release is titled `RELEASABLE` or `BLOCKED` |

Risk register: `quality/known_risks.json`. An entry needs an owner and an unexpired date, otherwise it is ignored. It lets a PR pass with a disclosed risk but never lets a release pass.

## Run it
python3 -m unittest discover -s tools/quality/tests -v # tests of the checks themselves
python3 tools/quality/check.py --mode pr # PR view
python3 tools/quality/check.py --mode release # release view (RELEASABLE/BLOCKED)python3 -m unittest discover -s tools/quality/tests -v # tests of the checks themselvespython3 tools/quality/check.py --mode pr # PR viewpython3 tools/quality/check.py --mode release # release view (RELEASABLE/BLOCKED)
Extend: add a rule function in `check.py` (return findings with id/severity), a unit test in `tools/quality/tests/`, and, if you accept a risk, an entry in `known_risks.json`.

## Red to green
| Run | Commit | Result | Why |
|-----|--------|--------|-----|
| gate #1 | `test: add tenant-isolation check...` | RED | 10 real TI-001 findings (unscoped loads) |
| gate #2 | `fix(api): scope portfolio/fit-gap/override...` | GREEN | Root cause fixed: `for_tenant` scopes (tenant via the owning session) used by every controller. No check was weakened or deleted. |
TI-002 is not fixed: it needs `users.tenant_id` (data-model decision). It is registered with owner and mitigation, so PRs stay green and the release stays BLOCKED.

PR gate demo: one PR blocked by the Definition of Ready (no spec/AC/plan/test) and one passing (all inputs linked) are left visible in the Pull requests tab.

## What it deliberately does not cover
- Runtime behaviour: the check is static (regex), so it proves the unsafe pattern is gone, not that Ruby executes correctly. The Ruby fix was not run in CI. Next step: request specs with two tenants against a real DB.
- A-03, A-04, A-05, A-06 are not detected automatically yet.
- The web app has no checks.
- The DoR check verifies that inputs exist, not that they are good.
