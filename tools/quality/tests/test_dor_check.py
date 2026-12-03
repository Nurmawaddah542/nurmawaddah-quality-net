import os, pathlib, subprocess, sys, unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[3] / ".github/scripts/dor_check.py"
GOOD = ("## Spec\nassessment/02-quality-system.md\n"
        "## Acceptance criteria\nGiven a PR without a spec\nWhen the gate runs\nThen it fails\n"
        "## Design plan\nAdd a regression test so the gate cannot be weakened silently.\n")


def run(body, changed):
    env = dict(os.environ, PR_BODY=body, CHANGED_FILES="\n".join(changed))
    p = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, text=True)
    return p.returncode, p.stdout


class DefinitionOfReady(unittest.TestCase):
    def test_empty_template_is_blocked(self):
        code, out = run("## Spec\n<!-- link -->\n## Acceptance criteria\n\n## Design plan\n", ["api/app/x.rb"])
        self.assertEqual(code, 1)
        for tag in ("SPEC", "AC", "PLAN", "TEST"):
            self.assertIn(tag + ":", out)

    def test_code_without_test_is_blocked(self):
        code, out = run(GOOD, ["api/app/x.rb"])
        self.assertEqual(code, 1)
        self.assertIn("TEST:", out)

    def test_complete_pr_passes(self):
        code, _ = run(GOOD, ["api/app/x.rb", "api/spec/x_spec.rb"])
        self.assertEqual(code, 0)

    def test_docs_only_change_needs_no_test(self):
        code, _ = run(GOOD, ["assessment/01-audit.md"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
