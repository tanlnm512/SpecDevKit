"""Tests for tools/brief_grammar.py — the one allow-list every
generator and the grader read a brief's model step and reasoning effort
through. Run via tools/tests/run.sh (needs Python >= 3.10).

The lists are exact. These tests walk every value beside the sanctioned
ones, the one combination rule (`model-step: step-up` only beside
`model: inherit`), the readers the omp renderer is driven by, and —
because a reader that must not exit needs its own frontmatter pass —
that this module's reader agrees with both generators' parse() on every
shipped brief.
"""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
REPO_ROOT = TOOLS.parent

sys.path.insert(0, str(TOOLS))
import brief_grammar  # noqa: E402


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, TOOLS / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


omp_defs = _load("kit_omp_defs", "omp-defs.py")
agent_defs = _load("kit_agent_defs", "agent-defs.py")

SYNTAX = {"model": ("inherit", "sonnet"),
          "model-step": ("step-up",),
          "effort": ("low", "medium", "high")}


def brief(*lines, description="does a thing") -> str:
    """A brief's text: name, description, the given frontmatter lines in
    order, a tools line, a body."""
    fm = "\n".join(("name: spec-x", f"description: {description}", *lines,
                    "tools: Read"))
    return f"---\n{fm}\n---\nbody\n"


def shipped_briefs():
    return sorted(REPO_ROOT.glob("skills/*/agents/*.md"))


class AllowListTests(unittest.TestCase):
    def test_the_lists_are_the_grammar_and_nothing_wider(self):
        self.assertEqual(brief_grammar.KEYS, tuple(SYNTAX))
        self.assertEqual(brief_grammar.MODELS, SYNTAX["model"])
        self.assertEqual(brief_grammar.MODEL_STEPS, SYNTAX["model-step"])
        self.assertEqual(brief_grammar.EFFORTS, SYNTAX["effort"])

    def test_every_sanctioned_value_is_within(self):
        for key, values in SYNTAX.items():
            for value in values:
                with self.subTest(key=key, value=value):
                    self.assertEqual(brief_grammar.problems({key: value}), [])

    def test_every_other_model_value_is_outside(self):
        # provider ids, the engine's own `{model}` token, other spellings
        for value in ("opus", "haiku", "glm-4.6", "claude-opus-5-5",
                      "inherit+1", "step-up", "Sonnet", "INHERIT",
                      '"sonnet"'):
            with self.subTest(value=value):
                found = brief_grammar.problems({"model": value})
                self.assertEqual([(p.key, p.token) for p in found],
                                 [("model", value)])

    def test_every_other_step_value_is_outside(self):
        for value in ("up", "step_up", "stepup", "Step-Up", "STEP-UP",
                      "one-step-up", '"step-up"'):
            with self.subTest(value=value):
                found = brief_grammar.problems({"model-step": value})
                self.assertEqual([(p.key, p.token) for p in found],
                                 [("model-step", value)])

    def test_every_other_effort_value_is_outside(self):
        # the wider sets two harnesses document are not the kit's ladder
        for value in ("xhigh", "max", "minimal", "off", "none", "auto",
                      "Low", "HIGH", '"high"'):
            with self.subTest(value=value):
                found = brief_grammar.problems({"effort": value})
                self.assertEqual([(p.key, p.token) for p in found],
                                 [("effort", value)])

    def test_absent_and_empty_keys_read_as_no_line(self):
        for fields in ({}, {"model": ""}, {"model-step": ""},
                       {"effort": ""}):
            with self.subTest(fields=fields):
                self.assertEqual(brief_grammar.problems(fields), [])

    def test_the_marker_is_valid_only_beside_inherit(self):
        self.assertEqual(brief_grammar.problems(
            {"model": "inherit", "model-step": "step-up"}), [])
        # a brief that names no model reads as `inherit`, as the engine
        # reads it (specstate.brief_model) — the marker is the inherit pair
        self.assertEqual(brief_grammar.problems({"model-step": "step-up"}),
                         [])
        self.assertEqual(brief_grammar.problems(
            {"model": "", "model-step": "step-up"}), [])

    def test_the_sonnet_pair_is_refused(self):
        found = brief_grammar.problems(
            {"model": "sonnet", "model-step": "step-up"})
        self.assertEqual([(p.key, p.token) for p in found],
                         [("model-step", "step-up")])
        self.assertIn("`model: inherit`", found[0].why)
        self.assertIn("`model: sonnet`", found[0].why)

    def test_the_marker_is_refused_beside_any_explicit_non_inherit_model(self):
        # the pair rule does not wait for the model's own refusal
        found = brief_grammar.problems(
            {"model": "glm-4.6", "model-step": "step-up"})
        self.assertEqual([(p.key, p.token) for p in found],
                         [("model", "glm-4.6"), ("model-step", "step-up")])

    def test_every_offence_is_reported_in_key_order(self):
        found = brief_grammar.problems(
            {"effort": "xhigh", "model-step": "up", "model": "opus"})
        self.assertEqual([p.key for p in found],
                         ["model", "model-step", "effort"])


class ValidateTests(unittest.TestCase):
    def test_a_string_names_the_file_and_the_token(self):
        self.assertEqual(
            brief_grammar.validate({"model": "inherit+1"},
                                   Path("skills/s/agents/a.md")),
            ["skills/s/agents/a.md: `model: inherit+1` — model takes "
             "`inherit` or `sonnet`"])

    def test_every_string_names_the_file_and_its_token(self):
        path = "skills/s/agents/a.md"
        for fields, key in (({"model": "opus"}, "model"),
                            ({"model-step": "up"}, "model-step"),
                            ({"model": "sonnet", "model-step": "step-up"},
                             "model-step"),
                            ({"effort": "xhigh"}, "effort")):
            with self.subTest(fields=fields):
                strings = brief_grammar.validate(fields, path)
                self.assertEqual(len(strings), 1)
                self.assertTrue(strings[0].startswith(
                    f"{path}: `{key}: {fields[key]}` — "), strings[0])

    def test_a_clean_brief_validates_to_nothing(self):
        self.assertEqual(brief_grammar.validate(
            {"model": "inherit", "model-step": "step-up", "effort": "high"},
            "a.md"), [])

    def test_check_exits_with_every_offence(self):
        with self.assertRaises(SystemExit) as cm:
            brief_grammar.check(
                {"model": "opus", "effort": "xhigh"}, "a.md")
        self.assertEqual(str(cm.exception).splitlines(), [
            "a.md: `model: opus` — model takes `inherit` or `sonnet`",
            "a.md: `effort: xhigh` — effort takes `low`, `medium` or "
            "`high`"])

    def test_check_returns_on_a_clean_brief(self):
        self.assertIsNone(brief_grammar.check(
            {"model": "sonnet", "effort": "low"}, "a.md"))

    def test_check_is_a_nonzero_exit_when_uncaught(self):
        # what sync.sh's preflight sees: the message on stderr, status 1
        code = ("import sys; sys.path.insert(0, sys.argv[1]); "
                "import brief_grammar; "
                "brief_grammar.check({'model': 'opus'}, 'a.md')")
        r = subprocess.run([sys.executable, "-c", code, str(TOOLS)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stderr.strip(),
                         "a.md: `model: opus` — model takes `inherit` or "
                         "`sonnet`")
        self.assertEqual(r.stdout, "")


class ReaderTests(unittest.TestCase):
    def test_step_of_reads_the_ladder(self):
        inherit = {"model": "inherit"}
        self.assertEqual(brief_grammar.step_of(inherit), "standard")
        self.assertEqual(brief_grammar.step_of({}), "standard")
        self.assertEqual(brief_grammar.step_of({"model": ""}), "standard")
        self.assertEqual(brief_grammar.step_of({"model": "sonnet"}),
                         "economy")
        self.assertEqual(brief_grammar.step_of(
            {"model": "inherit", "model-step": "step-up"}), "step-up")
        # no model line reads as `inherit`: still a step above it
        self.assertEqual(brief_grammar.step_of({"model-step": "step-up"}),
                         "step-up")
        self.assertEqual(brief_grammar.step_of(
            {"model": "inherit", "model-step": ""}), "standard")

    def test_step_of_never_leaves_the_ladder(self):
        for fields in ({}, {"model": "opus"}, {"model-step": "up"},
                       {"effort": "xhigh"}):
            with self.subTest(fields=fields):
                self.assertIn(brief_grammar.step_of(fields),
                              brief_grammar.STEPS)

    def test_effort_of_reads_the_list_and_claims_nothing_otherwise(self):
        for value in ("low", "medium", "high"):
            with self.subTest(value=value):
                self.assertEqual(brief_grammar.effort_of({"effort": value}),
                                 value)
        for fields in ({}, {"effort": ""}, {"effort": "xhigh"},
                       {"effort": "Low"}):
            with self.subTest(fields=fields):
                self.assertIsNone(brief_grammar.effort_of(fields))

    def test_a_step_never_implies_an_effort_and_neither_way_round(self):
        self.assertIsNone(brief_grammar.effort_of(
            {"model-step": "step-up"}))
        self.assertEqual(brief_grammar.step_of({"effort": "high"}),
                         "standard")


class FrontmatterReaderTests(unittest.TestCase):
    def test_reads_the_grammar_keys_and_nothing_else(self):
        fields = brief_grammar.read(brief("model: inherit", "tools: Read",
                                          "effort: high"))
        self.assertEqual(fields, {"model": "inherit", "effort": "high"})

    def test_top_level_lines_only(self):
        # an indented `model:` under a folded description is description
        text = brief("model: inherit", "effort: low",
                     description=">-\n  model: opus\n  model-step: step-up")
        self.assertEqual(brief_grammar.read(text),
                         {"model": "inherit", "effort": "low"})
        # ... and a continuation after a grammar line resets on it
        text = brief("model: sonnet", description=">-\n  effort: xhigh")
        self.assertEqual(brief_grammar.read(text), {"model": "sonnet"})

    def test_values_are_stripped_and_taken_whole(self):
        self.assertEqual(brief_grammar.read(brief("model:\tsonnet")),
                         {"model": "sonnet"})
        # an inline comment makes the token something else — never read as
        # a sanctioned value with a note beside it
        self.assertEqual(brief_grammar.read(brief("model: sonnet  # cheap")),
                         {"model": "sonnet  # cheap"})

    def test_a_body_line_is_not_frontmatter(self):
        text = brief("model: inherit") + "model: opus\neffort: xhigh\n"
        self.assertEqual(brief_grammar.read(text), {"model": "inherit"})

    def test_no_frontmatter_reads_as_no_fields(self):
        for text in ("", "# a bare brief\n", "---\nname: x\n---body"):
            with self.subTest(text=text):
                self.assertEqual(brief_grammar.read(text), {})

    def test_agrees_with_both_generators_parse_on_every_shipped_brief(self):
        for path in shipped_briefs():
            with self.subTest(brief=str(path.relative_to(REPO_ROOT))):
                mine = brief_grammar.read(path.read_text())
                self.assertEqual(mine, {
                    k: v for k, v in omp_defs.parse(path)[2].items()
                    if k in brief_grammar.KEYS})
                self.assertEqual(mine, {
                    k: v for k, v in agent_defs.parse(path)[2].items()
                    if k in brief_grammar.KEYS})

    def test_specstate_reader_agrees_with_brief_grammar_on_every_shipped_brief(self):
        specstate_path = (REPO_ROOT / "skills" / "spec-design" / "scripts"
                          / "specstate.py")
        spec = importlib.util.spec_from_file_location(
            "kit_specstate_agreement", specstate_path)
        specstate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(specstate)
        briefs = shipped_briefs()
        self.assertGreaterEqual(len(briefs), 15)
        for path in briefs:
            with self.subTest(brief=str(path.relative_to(REPO_ROOT))):
                fields = brief_grammar.read(path.read_text())
                self.assertEqual(specstate.brief_model_step(path),
                                 brief_grammar.step_of(fields))
                self.assertEqual(specstate.brief_effort(path),
                                 brief_grammar.effort_of(fields))

    def test_agrees_with_both_generators_parse_on_synthetic_briefs(self):
        cases = [
            brief("model: inherit"),
            brief("model-step: step-up", "effort: high", "model: inherit"),
            brief("model: sonnet", "model-step: step-up"),
            # off-grammar values come back as written — parse() stays total
            brief("model: inherit+1", "effort: xhigh", "model-step: up"),
            brief("model: inherit", "effort: low",
                  description=">-\n  model: opus\n  effort: xhigh"),
            brief("model: sonnet",
                  description="|-\n  a long one\n  model: opus"),
            brief("model:\tsonnet", "effort:  high "),
            brief("tools: Read", "model: inherit", "effort: low",
                  "model-step: step-up"),
            brief("model: inherit", "effort: low", "tools: Read, Bash"),
        ]
        with tempfile.TemporaryDirectory() as td:
            scratch = Path(td) / "brief.md"
            for text in cases:
                scratch.write_text(text)
                mine = brief_grammar.read(text)
                for gen in (omp_defs, agent_defs):
                    with self.subTest(generator=gen.__name__, text=text):
                        parsed = gen.parse(scratch)[2]
                        self.assertEqual(mine, {
                            k: v for k, v in parsed.items()
                            if k in brief_grammar.KEYS})

    def test_every_shipped_brief_is_within_the_grammar(self):
        self.assertEqual(len(shipped_briefs()), 21)
        for path in shipped_briefs():
            with self.subTest(brief=str(path.relative_to(REPO_ROOT))):
                fields = brief_grammar.read(path.read_text())
                self.assertEqual(
                    brief_grammar.validate(fields, path.name), [])
                self.assertIn(brief_grammar.step_of(fields),
                              brief_grammar.STEPS)


if __name__ == "__main__":
    unittest.main()
