# Quality Net

Quality engineering work on a two-service app (`api/` Rails, `web/` React).

- `assessment/` – audit, quality-system write-up, release decision
- `.github/` – PR template (Definition of Ready) and CI gates
- Run instructions: `api/README.md`, `web/README.md`

## Quality net (how to run / extend)
python3 -m unittest discover -s tools/quality/tests -v
python3 tools/quality/check.py --mode pr # PR view
python3 tools/quality/check.py --mode release # RELEASABLE / BLOCKED
- PRs must fill `.github/pull_request_template.md` (spec link, Given/When/Then, design plan, test) - enforced by `dor_check.py`.
- Accepted risks live in `quality/known_risks.json` (owner + expiry required).
- Details: `assessment/02-quality-system.md`.
