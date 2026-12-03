#!/usr/bin/env python3
"""Tenant-isolation check (static, no Ruby/DB needed, runs in seconds).

Why: portfolio/fit-gap/override tables carry no tenant_id of their own, so the
default TenantScoped scope does not protect them. Any controller that loads them
directly (Portfolio.find(params[:id])) can read/modify another tenant's data.

Rules
  TI-001  controller loads Portfolio/PortfolioSkill/AssessorOverride/FitGapReport
          without going through `.for_tenant(...)`            (data isolation)
  TI-002  login takes the tenant (scheme) from a client-supplied header
          (any admin can mint a token for any tenant)

Modes
  --mode pr       fail only on findings NOT in quality/known_risks.json
  --mode release  fail on ANY open P0/P1 finding, even if risk-accepted
"""
import argparse, datetime, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
UNSCOPED_MODELS = r"(?:Portfolio|PortfolioSkill|AssessorOverride|FitGapReport)"
LOAD_CALL = re.compile(rf"\b{UNSCOPED_MODELS}\s*\.\s*(?:find|find_by|find_by!|where|joins|all|first|last|includes|order)\b")


def scan_controller_text(label, text):
    out = []
    for no, line in enumerate(text.splitlines(), 1):
        code = line.split("#", 1)[0]
        if LOAD_CALL.search(code) and "for_tenant" not in code:
            out.append({"id": "TI-001", "severity": "P0", "where": f"{label}:{no}",
                        "msg": f"unscoped load: {line.strip()}"})
    return out


def scan_auth_text(label, text):
    out = []
    for no, line in enumerate(text.splitlines(), 1):
        if "X-Tenant-Scheme" in line.split("#", 1)[0]:
            out.append({"id": "TI-002", "severity": "P0", "where": f"{label}:{no}",
                        "msg": "login derives tenant from client-supplied header"})
    return out


def scan_repo(root=ROOT):
    findings = []
    for p in sorted((root / "api/app/controllers").rglob("*.rb")):
        rel = p.relative_to(root).as_posix()
        findings += scan_controller_text(rel, p.read_text(encoding="utf-8"))
    auth = root / "api/app/controllers/api/v1/authentication_controller.rb"
    if auth.exists():
        findings += scan_auth_text(auth.relative_to(root).as_posix(), auth.read_text(encoding="utf-8"))
    return findings


def load_register(root=ROOT, today=None):
    path = root / "quality/known_risks.json"
    today = today or datetime.date.today().isoformat()
    if not path.exists():
        return {}
    return {r["id"]: r for r in json.loads(path.read_text(encoding="utf-8"))
            if r.get("owner") and r.get("expires", "") >= today}


def evaluate(findings, register, mode):
    """Returns (ok, status_line)."""
    if mode == "release":
        blocking = [f for f in findings if f["severity"] in ("P0", "P1")]
        return (not blocking), ("RELEASABLE" if not blocking else "BLOCKED")
    new = [f for f in findings if f["id"] not in register]
    return (not new), ("PASS" if not new else "FAIL")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["pr", "release"], default="pr")
    a = ap.parse_args(argv)
    findings, register = scan_repo(), load_register()
    ok, status = evaluate(findings, register, a.mode)

    lines = [f"### Tenant-isolation check ({a.mode}) -> **{status}**", ""]
    for f in findings:
        acc = register.get(f["id"])
        tag = f"accepted risk, owner={acc['owner']}" if acc else "NEW"
        lines.append(f"- [{f['severity']}] {f['id']} {f['where']} - {f['msg']} ({tag})")
    if not findings:
        lines.append("- no findings")
    text = "\n".join(lines)
    print(text)
    if a.mode == "release":
        print(f"\nRELEASE STATUS: {status}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
