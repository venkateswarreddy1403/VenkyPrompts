import tempfile
import unittest
from pathlib import Path
from analyze import analyze, markdown_report, safe_snippet

RULES = {"schemaVersion": 1, "rules": [{"id": "test-rule", "category": "test", "severity": "high", "patterns": ["RestTemplate", "spring-boot-starter-parent"], "inspect": ["src/**", "pom.xml"], "action": "Review the matched usage."}]}


class AnalyzerTests(unittest.TestCase):
    def test_finds_match_with_line_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "Client.java").write_text("RestTemplate client;\n", encoding="utf-8")
            report = analyze(root, RULES)
            self.assertEqual(report["summary"]["total_findings"], 1)
            self.assertEqual(report["findings"][0]["file"], "src/Client.java")
            self.assertEqual(report["findings"][0]["line"], 1)
            self.assertEqual(report["findings"][0]["confidence"], "candidate")

    def test_ignores_build_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "target").mkdir()
            (root / "target" / "Generated.java").write_text("RestTemplate", encoding="utf-8")
            self.assertEqual(analyze(root, RULES)["summary"]["total_findings"], 0)

    def test_custom_ignore_pattern(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "generated").mkdir()
            (root / "generated" / "Client.java").write_text("RestTemplate", encoding="utf-8")
            report = analyze(root, RULES, {"generated/**"})
            self.assertEqual(report["summary"]["total_findings"], 0)

    def test_secret_values_are_redacted_from_evidence(self):
        snippet = safe_snippet('api_key="super-secret-value"')
        self.assertNotIn("super-secret-value", snippet)
        self.assertIn("[REDACTED]", snippet)

    def test_report_states_candidate_limitation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pom.xml").write_text("<parent>spring-boot-starter-parent</parent>", encoding="utf-8")
            self.assertIn("not confirmed defects or proof of usage", markdown_report(analyze(root, RULES)))

    def test_empty_scan_is_not_a_readiness_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = analyze(Path(tmp), RULES)
            self.assertEqual(report["summary"]["total_findings"], 0)
            self.assertIn("No detector patterns matched", markdown_report(report))


if __name__ == "__main__":
    unittest.main()
