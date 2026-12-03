#!/usr/bin/env python3
"""Definition-of-Ready gate. Fails a PR that has no spec, no Given/When/Then
acceptance criteria, no design plan, or code changes without a test.
Env: PR_BODY (PR description), CHANGED_FILES (newline separated paths)."""
import os, re, sys

body = re.sub(r"<!--.*?-->", "", os.environ.get("PR_BODY", ""), flags=re.S)
changed = [f for f in os.environ.get("CHANGED_FILES", "").splitlines() if f.strip()]

def section(name):
    m = re.search(rf"^##\s*{name}[^\n]*\n(.*?)(?=^##\s|\Z)", body, flags=re.S | re.M | re.I)
    return m.group(1).strip() if m else ""

errors = []

spec = section("Spec")
if not re.search(r"https?://\S+|assessment/\S+\.md|#\d+", spec):
    errors.append("SPEC: link a spec/PRD (URL, assessment/*.md path or issue #) under '## Spec'.")

ac = section("Acceptance criteria")
if not all(re.search(rf"\b{w}\b", ac, re.I) for w in ("given", "when", "then")):
    errors.append("AC: '## Acceptance criteria' needs Given / When / Then scenarios.")

plan = section("Design plan")
if len(re.sub(r"\s+", " ", plan)) < 30:
    errors.append("PLAN: '## Design plan' is missing or under 30 chars (what changes, why, risks).")

is_code = lambda f: re.match(r"(api/(app|config|db|lib)/|web/src/|tools/quality/check\.py)", f) and not re.search(r"\.(test|spec)\.", f)
is_test = lambda f: re.match(r"(api/spec/|tools/quality/tests/)", f) or re.search(r"\.(test|spec)\.[jt]sx?$", f)
if any(is_code(f) for f in changed) and not any(is_test(f) for f in changed):
    errors.append("TEST: code changed under api/ or web/src/ but no test file was added/changed.")

if errors:
    print("❌ Definition of Ready NOT met:\n  - " + "\n  - ".join(errors))
    sys.exit(1)
print("✅ Definition of Ready met (spec, acceptance criteria, design plan, tests).")
