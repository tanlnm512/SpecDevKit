#!/usr/bin/env python3
"""Contract tests for the kit grading rubric (rubrics/kit-grading-rubric.md)
and its mechanical half (tools/grade.py).

Gates the grading tooling itself; the rubric's session protocol is the
judgment half.
"""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parent.parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import grade  # noqa: E402


RUBRIC = ROOT / "rubrics" / "kit-grading-rubric.md"


class RubricContractTests(unittest.TestCase):
    """The rubric doc and the grader must name the same dimensions,
    weights, and mechanical/judgment splits — the doc-tool pair is
    drift-checked exactly like the kit's other contract surfaces."""

    def test_rubric_exists_and_pins_every_dimension(self):
        text = RUBRIC.read_text(encoding="utf-8")
        for dims in (grade.SKILL_DIMS, grade.AGENT_DIMS):
            for did, name, weight, mech in dims:
                self.assertIn(did, text)
                self.assertIn(name, text)
                self.assertIn(f"| {did} | {name} | {weight} | {mech} |", text)

    def test_weights_sum_to_one_hundred_per_unit_type(self):
        for dims in (grade.SKILL_DIMS, grade.AGENT_DIMS):
            self.assertEqual(sum(d[2] for d in dims), 100)

    def test_mechanical_points_never_exceed_dimension_weight(self):
        for dims in (grade.SKILL_DIMS, grade.AGENT_DIMS):
            for _, _, weight, mech in dims:
                self.assertLessEqual(mech, weight)

    def test_rubric_carries_anchors_protocol_and_revision_log(self):
        text = RUBRIC.read_text(encoding="utf-8")
        for anchor in ("Score anchors", "Grading-session protocol",
                       "Mechanical inventory", "Judgment checklist", "Maintenance"):
            self.assertIn(anchor, text)


class HelperTests(unittest.TestCase):
    def test_hardcoded_model_detection(self):
        hit = "---\nmodel: opus\n---\nbody"
        tier = "---\nmodel: sonnet\n---\nbody"
        miss = "---\nmodel: inherit\n---\nbody"
        # a step written as a `model:` value is no provider name: the
        # regex's blind spot, which the allow-list closes (GrammarPenaltyTests)
        step = "---\nmodel: inherit+1\n---\nbody"
        self.assertEqual(grade.HARDCODED_MODEL.findall(hit), ["opus"])
        self.assertEqual(grade.HARDCODED_MODEL.findall(tier), [])
        self.assertEqual(grade.HARDCODED_MODEL.findall(miss), [])
        self.assertEqual(grade.HARDCODED_MODEL.findall(step), [])

    def test_agent_sections_accept_both_brief_grammars(self):
        spec_style = "---\nname: x\ndescription: y\n---\n# X\n\n**Mission**: m\n\n## Method\n\n## Done when\n\ndigest: task T001\n\n## Guardrails\n"
        panel_style = "---\nname: x\ndescription: y\n---\n# X\n\n**Mission**: m\n\n## How to work\n\n## Output\n\nA findings list.\n\n## Readers never edit\n"
        spine_style = "---\nname: x\ndescription: y\n---\n# X\n\n**Mission**: m\n\n## Evidence discipline\n\n## Done when\n\ndigest: statuses 1 DONE\n\n## Guardrails\n"
        for text in (spec_style, panel_style, spine_style):
            missing = [n for n, rx, _ in grade.AGENT_SECTIONS if not rx.search(text)]
            self.assertEqual(missing, [], f"sections missed in brief grammar: {missing}")

    def test_composite_text_carries_lens_sections(self):
        composite = grade.skill_protocol_text("spec-design")
        self.assertIn("## Lens: tech", composite)
        self.assertIn("digest:", composite)

    def test_bucket_boundaries(self):
        self.assertEqual(grade.bucket(300, [(300, 5), (600, 4)], 2), 5)
        self.assertEqual(grade.bucket(301, [(300, 5), (600, 4)], 2), 4)
        self.assertEqual(grade.bucket(9999, [(300, 5), (600, 4)], 2), 2)


def a3_brief(*lines) -> str:
    """A brief's text carrying exactly the given frontmatter lines."""
    fm = "\n".join(("name: spec-x", "description: y", *lines))
    return f"---\n{fm}\n---\n# X\n\n**Mission**: m\n"


def a3(*lines) -> dict:
    """grade_agent's A3 for a3_brief(*lines)."""
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "brief.md"
        path.write_text(a3_brief(*lines))
        return grade.grade_agent("spec-x", path)["checks"]["A3"]


CLEAN = {"earned": 10, "max": 10,
         "detail": "no hardcoded model names, grammar within the allow-list"}


class GrammarPenaltyTests(unittest.TestCase):
    """A3's positive half: a token outside the brief grammar
    (tools/brief_grammar.py holds the lists) costs 3 and is reported —
    for the byte-copy targets that have no generator to refuse.
    HARDCODED_MODEL stays the named rule for provider ids."""

    def test_the_allow_list_catches_what_the_regex_misses(self):
        for line in ("model: inherit+1", "model: step-up", "model: Step-Up"):
            with self.subTest(line=line):
                self.assertEqual(
                    grade.HARDCODED_MODEL.findall(a3_brief(line)), [])
                self.assertEqual(a3(line),
                                 {"earned": 7, "max": 10,
                                  "detail": f"brief grammar: `{line}`"})

    def test_the_sanctioned_lines_cost_nothing(self):
        for lines in (("model: inherit",), ("model: sonnet",),
                      ("model: inherit", "model-step: step-up",
                       "effort: high"),
                      ("model-step: step-up",), ("effort: low",),
                      ("effort: medium",), ("effort: high",), ()):
            with self.subTest(lines=lines):
                self.assertEqual(a3(*lines), CLEAN)

    def test_the_sonnet_pair_costs_three(self):
        self.assertEqual(
            a3("model: sonnet", "model-step: step-up"),
            {"earned": 7, "max": 10,
             "detail": "brief grammar: `model-step: step-up`"})

    def test_an_off_list_effort_costs_three(self):
        for line in ("effort: xhigh", "effort: max", "effort: Low"):
            with self.subTest(line=line):
                self.assertEqual(
                    a3("model: inherit", line),
                    {"earned": 7, "max": 10,
                     "detail": f"brief grammar: `{line}`"})

    def test_a_provider_name_is_one_defect_counted_once(self):
        # the regex's find and the allow-list's refusal are the same
        # token: 3 points, never 6
        for line, token in (("model: opus", "opus"),
                            ("model: Opus", "Opus"),
                            ("model: haiku", "haiku"),
                            ("model: glm-4.6", "glm-4.6")):
            with self.subTest(line=line):
                self.assertEqual(
                    a3(line),
                    {"earned": 7, "max": 10,
                     "detail": f"hardcoded model: {token}"})

    def test_a_provider_name_beside_an_off_grammar_line_costs_six(self):
        self.assertEqual(
            a3("model: opus", "effort: xhigh"),
            {"earned": 4, "max": 10,
             "detail": "hardcoded model: opus; brief grammar: "
                       "`effort: xhigh`"})

    def test_each_off_grammar_token_costs_three_in_key_order(self):
        self.assertEqual(
            a3("effort: xhigh", "model-step: up", "model: inherit+1"),
            {"earned": 1, "max": 10,
             "detail": "brief grammar: `model: inherit+1`, `model-step: up`, "
                       "`effort: xhigh`"})

    def test_a_body_line_is_not_frontmatter(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "brief.md"
            path.write_text(a3_brief("model: inherit") + "model: opus\n")
            self.assertEqual(
                grade.grade_agent("spec-x", path)["checks"]["A3"]["earned"], 7)

    def test_the_penalty_never_fails_the_run(self):
        # a penalty is the report, not a gate: an off-grammar brief in
        # the tree still grades to rc 0, with the token named in A3
        with tempfile.TemporaryDirectory() as td:
            skills = Path(td) / "skills"
            skill = skills / "spec-x"
            (skill / "agents").mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: spec-x\ndescription: >-\n  d\n---\nbody\n")
            bad = a3_brief("model: inherit+1")
            (skill / "agents" / "bad.md").write_text(bad)
            import contextlib
            import io
            buf = io.StringIO()
            with mock.patch.object(grade, "SKILLS_DIR", skills):
                with contextlib.redirect_stdout(buf):
                    rc = grade.main(["--skip-suites", "--skip-sync"])
        self.assertEqual(rc, 0)
        self.assertIn("| A3 Cost tiering & portability | 7/10 | "
                      "brief grammar: `model: inherit+1` |", buf.getvalue())


class DogfoodMappingTests(unittest.TestCase):
    """A branch in skill_dogfood_targets must resolve a known skill to
    its own-type artifacts: for spec-factory that is a spec dir whose
    spec.md carries the parser-exact **Checks** header, gated by the
    skill's own checker. A non-UTF-8 body byte must not crash the
    walk — the header match is ASCII."""

    def test_spec_factory_dogfood_targets_are_factory_spec_dirs(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            checker = root / "skills" / "spec-factory" / "scripts" / "check.py"
            checker.parent.mkdir(parents=True)
            shutil.copy(ROOT / "skills" / "spec-factory" / "scripts"
                        / "check.py", checker)
            demo = root / "specs" / "factory-demo"
            demo.mkdir(parents=True)
            (demo / "spec.md").write_text(
                "# factory demo\n\n**Checks**: `true`\n", encoding="utf-8")
            latin1 = root / "specs" / "latin1-demo"
            latin1.mkdir(parents=True)
            # written as bytes: a Latin-1 body byte under the same header
            (latin1 / "spec.md").write_bytes(
                b"**Checks**: `true`\n<!-- caf\xe9 -->\n")
            legacy = root / "specs" / "legacy-spec"
            legacy.mkdir(parents=True)
            (legacy / "spec.md").write_text(
                "# legacy spec\n\n**Tier**: tiny\n", encoding="utf-8")
            with mock.patch.object(grade, "ROOT", root), \
                    mock.patch.object(grade, "SKILLS_DIR", root / "skills"):
                targets = grade.skill_dogfood_targets("spec-factory")
            self.assertEqual([name for name, _ in targets],
                             ["specs/factory-demo", "specs/latin1-demo"])
            self.assertEqual(targets[0][1],
                             [sys.executable, str(checker), str(demo)])


class RepoSmokeTests(unittest.TestCase):
    """Grader runs against the real repo (fast checks only) and its
    report names every unit the kit actually ships."""

    @classmethod
    def setUpClass(cls):
        cls.rc, cls.report = cls._run()

    @staticmethod
    def _run():
        import io
        import contextlib

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = grade.main(["--skip-suites", "--skip-sync"])
        return rc, buf.getvalue()

    def test_grader_exits_clean_and_reports_every_unit(self):
        self.assertEqual(self.rc, 0)
        for unit in ("skill:spec-define", "skill:spec-design",
                     "skill:spec-build", "skill:spec-review",
                     "skill:spec-discover", "skill:spec-ship",
                     "skill:spec-release", "agent:integrator",
                     "agent:release-manager",
                     "agent:analyst", "agent:spec-review-correctness",
                     "agent:panelist", "agent:researcher"):
            self.assertIn(unit, self.report)

    def test_report_discloses_skipped_checks_and_judgment_worksheet(self):
        self.assertIn("skipped (--skip-suites)", self.report)
        self.assertIn("Judgment (fill, with verbatim evidence):", self.report)
        self.assertIn("Defects found this session", self.report)

    def test_mechanical_composites_land_in_range(self):
        scores = re.findall(r"mechanical ([\d.]+)/10", self.report)
        self.assertTrue(scores, "no mechanical composites rendered")
        for s in scores:
            self.assertGreaterEqual(float(s), 0.0)
            self.assertLessEqual(float(s), 10.0)

    def test_every_shipped_brief_is_within_the_grammar(self):
        # A3 over the real tree: no provider name and no token outside
        # the allow-list — the only check the byte-copy targets get
        self.assertNotIn("hardcoded model:", self.report)
        self.assertNotIn("brief grammar:", self.report)


if __name__ == "__main__":
    unittest.main()
