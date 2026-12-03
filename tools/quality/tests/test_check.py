import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import check


class TenantIsolationRules(unittest.TestCase):
    def test_unscoped_find_is_flagged(self):
        f = check.scan_controller_text("c.rb", "portfolio = Portfolio.find(params[:id])")
        self.assertEqual([x["id"] for x in f], ["TI-001"])

    def test_scoped_find_is_ok(self):
        self.assertEqual(check.scan_controller_text(
            "c.rb", "Portfolio.for_tenant(current_tenant_id).find(params[:id])"), [])

    def test_joined_skill_lookup_is_flagged(self):
        self.assertTrue(check.scan_controller_text("c.rb", "PortfolioSkill.joins(:portfolio)"))

    def test_comment_is_ignored(self):
        self.assertEqual(check.scan_controller_text("c.rb", "# Portfolio.find(1)"), [])

    def test_header_tenant_in_login_is_flagged(self):
        f = check.scan_auth_text("a.rb", "request.headers['X-Tenant-Scheme'].presence")
        self.assertEqual([x["id"] for x in f], ["TI-002"])


class ModeLogic(unittest.TestCase):
    F = [{"id": "TI-002", "severity": "P0", "where": "x", "msg": "m"}]

    def test_pr_passes_when_risk_registered(self):
        self.assertTrue(check.evaluate(self.F, {"TI-002": {}}, "pr")[0])

    def test_pr_fails_on_new_finding(self):
        self.assertFalse(check.evaluate(self.F, {}, "pr")[0])

    def test_release_blocks_even_if_registered(self):
        ok, status = check.evaluate(self.F, {"TI-002": {}}, "release")
        self.assertFalse(ok)
        self.assertEqual(status, "BLOCKED")

    def test_release_ok_when_clean(self):
        self.assertEqual(check.evaluate([], {}, "release"), (True, "RELEASABLE"))

    def test_expired_or_ownerless_risk_is_not_honored(self):
        import tempfile, json
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d); (root / "quality").mkdir()
            (root / "quality/known_risks.json").write_text(json.dumps([
                {"id": "A", "owner": "x", "expires": "2020-01-01"},
                {"id": "B", "owner": "", "expires": "2099-01-01"},
                {"id": "C", "owner": "x", "expires": "2099-01-01"}]))
            self.assertEqual(list(check.load_register(root, today="2026-12-03")), ["C"])


if __name__ == "__main__":
    unittest.main()
