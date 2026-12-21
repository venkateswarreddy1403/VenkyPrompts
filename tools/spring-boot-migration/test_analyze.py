import tempfile
import unittest
from pathlib import Path
from analyze import analyze, markdown_report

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

    def test_ignores_build_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "target").mkdir()
            (root / "target" / "Generated.java").write_text("RestTemplate", encoding="utf-8")
            self.assertEqual(analyze(root, RULES)["summary"]["total_findings"], 0)

    def test_report_states_candidate_limitation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pom.xml").write_text("<parent>spring-boot-starter-parent</parent>", encoding="utf-8")
            self.assertIn("does not prove migration readiness", markdown_report(analyze(root, RULES)))

if __name__ == "__main__":
    unittest.main()
