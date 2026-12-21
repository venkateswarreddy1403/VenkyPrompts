import tempfile
import unittest
from pathlib import Path
from resolve_dependencies import clean, discover, execute

class ResolverTests(unittest.TestCase):
    def test_redacts_common_secret_assignments(self):
        self.assertNotIn("abc123", clean('password="abc123"'))
        self.assertIn("[REDACTED]", clean("api_key=abc123"))

    def test_detects_maven_wrapper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pom.xml").write_text("<project/>", encoding="utf-8")
            (root / "mvnw").write_text("#!/bin/sh\n", encoding="utf-8")
            tool, command = discover(root, "auto")
            self.assertEqual(tool, "maven")
            self.assertTrue(command[0].endswith("mvnw"))

    def test_requires_explicit_choice_for_mixed_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pom.xml").write_text("<project/>", encoding="utf-8")
            (root / "settings.gradle").write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                discover(root, "auto")

    def test_reports_command_exit_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = execute(["python", "-c", "print('resolved')"], root, 10)
            self.assertEqual(result["exit_code"], 0)
            self.assertIn("resolved", result["output"])

if __name__ == "__main__":
    unittest.main()
