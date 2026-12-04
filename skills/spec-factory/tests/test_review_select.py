"""Pins reviewer selection against contracts/run.md § Reviewer selection."""
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import review_select  # noqa: E402


class ReviewSelectTests(unittest.TestCase):
    def test_api_surface_medium_risk_excludes_ui(self):
        self.assertEqual(
            review_select.select_reviewers(("api",), "medium", ()),
            [
                ("code", "always"),
                ("security", "surface: api"),
                ("ux", "surface: api"),
            ],
        )

    def test_high_risk_selects_all_four_in_order(self):
        self.assertEqual(
            review_select.select_reviewers((), "high", ()),
            [
                ("code", "risk: high"),
                ("security", "risk: high"),
                ("ux", "risk: high"),
                ("ui", "risk: high"),
            ],
        )

    def test_auth_path_selects_security(self):
        self.assertEqual(
            review_select.select_reviewers(
                (), "medium", ("src/auth/login.py",)),
            [
                ("code", "always"),
                ("security", "path: src/auth/login.py"),
            ],
        )

    def test_path_patterns_for_ui_ux_and_markdown_exclusion(self):
        cases = [
            (("styles/main.css",),
             [("code", "always"), ("ui", "path: styles/main.css")]),
            (("templates/index.html",),
             [("code", "always"), ("ux", "path: templates/index.html")]),
            (("README.md",), [("code", "always")]),
            (("docs/spec.md",), [("code", "always")]),
        ]
        for paths, expected in cases:
            with self.subTest(paths=paths):
                self.assertEqual(
                    review_select.select_reviewers((), "medium", paths),
                    expected,
                )

    def test_empty_surfaces_and_paths_always_selects_code(self):
        for risk in ("medium", "low", "", None):
            with self.subTest(risk=risk):
                panel = review_select.select_reviewers((), risk, ())
                self.assertTrue(panel)
                self.assertEqual(panel, [("code", "always")])

    def test_order_is_always_code_security_ux_ui(self):
        by_surface = review_select.select_reviewers(
            ("ui", "cli", "auth"), "medium", ())
        self.assertEqual(
            [r for r, _ in by_surface],
            ["code", "security", "ux", "ui"],
        )

        by_path = review_select.select_reviewers(
            (), "medium",
            ("styles/main.css", "templates/index.html", "src/auth/login.py"),
        )
        self.assertEqual(
            by_path,
            [
                ("code", "always"),
                ("security", "path: src/auth/login.py"),
                ("ux", "path: templates/index.html"),
                ("ui", "path: styles/main.css"),
            ],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
