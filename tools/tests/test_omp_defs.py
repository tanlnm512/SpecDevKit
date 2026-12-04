"""Tests for tools/omp-defs.py — the shared, skill-agnostic omp-frontmatter
generator. Run via tools/tests/run.sh (needs Python >= 3.10).

omp-defs.py derives everything (tools/model/thinking-level) by parsing
each source role's own Claude-style frontmatter directly — there is no
per-role table in the tool to test in isolation, so these tests exercise
it against every skill's real shipped agents/*.md (all 25 distinct
archetype briefs, staged into one skill dir), the same files
tools/sync.sh feeds it. The generator has no skill-specific branch;
test_second_skill_needs_no_new_code proves that on a synthetic skill.

The model step and the reasoning effort are read through the kit's
brief grammar (tools/brief_grammar.py holds the allow-lists; its own
suite is test_brief_grammar.py). Every shipped brief carries its
quality-first assignment (`model:`, optional `model-step: step-up`, and
`effort:`), and additional edge cases and the refusal gate are
exercised on synthetic briefs through the real parse()+render().
"""
import atexit
import hashlib
import importlib.util
import re
import shutil
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def staged_archetypes() -> Path:
    """Every skill's shipped briefs in one skill dir — shared briefs
    (analyst.md, auditor.md) are byte-identical across their skills."""
    root = Path(tempfile.mkdtemp(prefix="archetypes-"))
    atexit.register(shutil.rmtree, root, ignore_errors=True)
    agents = root / "agents"
    agents.mkdir()
    for skill in ("spec-discover", "spec-define", "spec-design", "spec-build",
                  "spec-review", "spec-ship", "spec-release", "spec-factory"):
        for f in (REPO_ROOT / "skills" / skill / "agents").glob("*.md"):
            shutil.copyfile(f, agents / f.name)
    return root


SKILL = staged_archetypes()

_spec = importlib.util.spec_from_file_location(
    "omp_defs", REPO_ROOT / "tools" / "omp-defs.py")
omp_defs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(omp_defs)

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)

# Every shipped role's Claude-side model/tools/effort, read once from the
# real frontmatter for the tiering assertions below — the source of
# truth is the shipped file, never a hand-duplicated table.
_ROLE_FIELDS = {}
for _f in sorted((SKILL / "agents").glob("*.md")):
    _name, _desc, _fields, _body = omp_defs.parse(_f)
    _ROLE_FIELDS[_name] = _fields


def fm_lines(name: str) -> list:
    """A role's rendered frontmatter lines, via the real parse()+render()
    on its actual shipped source file — never hand-built."""
    source = SKILL / "agents" / f"{name}.md"
    n, d, fields, body = omp_defs.parse(source)
    text = omp_defs.render(n, d, fields, body)
    return FRONTMATTER.match(text).group(1).splitlines()


def scratch_skill(root: Path, name: str, roles: list) -> Path:
    """A synthetic skill whose role set changes between test phases."""
    agents = root / name / "agents"
    if agents.is_dir():
        for f in agents.glob("*.md"):
            f.unlink()
    else:
        agents.mkdir(parents=True)
    for r in roles:
        (agents / f"{r}.md").write_text(
            f"---\nname: {r}\ndescription: does a thing\n"
            "model: inherit\ntools: Read, Grep\n---\nbody\n")
    return root / name


def brief_skill(root: Path, name: str, briefs: dict) -> Path:
    """A synthetic skill from {role: its frontmatter lines after
    name/description}."""
    agents = root / name / "agents"
    agents.mkdir(parents=True)
    for role, lines in briefs.items():
        fm = "\n".join((f"name: {role}", "description: does a thing", *lines))
        (agents / f"{role}.md").write_text(f"---\n{fm}\n---\nbody {role}\n")
    return root / name


def fm_lines_of(text: str) -> list:
    return FRONTMATTER.match(text).group(1).splitlines()


def render_lines(*lines) -> list:
    """Rendered omp frontmatter lines for one synthetic brief carrying
    the given frontmatter lines (a falsy one stands for no line), via
    the real parse()+render()."""
    lines = [line for line in lines if line]
    with tempfile.TemporaryDirectory() as td:
        skill = brief_skill(Path(td), "sk", {"spec-one": lines})
        n, d, fields, body = omp_defs.parse(skill / "agents" / "spec-one.md")
        return fm_lines_of(omp_defs.render(n, d, fields, body))


def run_gen(skill: Path, out: Path) -> str:
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        omp_defs.main(["--skill-dir", str(skill), "--out", str(out)])
    return buf.getvalue()


def run_gen_rc(skill: Path, out: Path):
    """(exit code, stdout) — for behavior that refuses instead of raising."""
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = omp_defs.main(["--skill-dir", str(skill), "--out", str(out)])
    return rc, buf.getvalue()


class ModelTierTests(unittest.TestCase):
    def test_tiered_set_matches_quality_first_assignment(self):
        """Economy roles carry `model: sonnet`; step-up roles carry
        `model-step: step-up` beside `model: inherit`; every other
        shipped role inherits standard (spec-design D-100)."""
        self.assertEqual(len(_ROLE_FIELDS), 25)
        tiered = {n for n, f in _ROLE_FIELDS.items()
                  if f.get("model") and f["model"] != "inherit"}
        self.assertEqual(tiered, {"spec-review-scout", "factory-researcher"})
        stepped = {n for n, f in _ROLE_FIELDS.items()
                   if f.get("model-step") == "step-up"}
        self.assertEqual(stepped, {
            "spec-auditor", "spec-review-correctness",
            "spec-review-security", "spec-release-manager",
            "factory-reviewer-code", "factory-reviewer-security",
            "factory-validator"})

    def test_model_alias_is_quoted(self):
        """`@`-prefixed values are not valid unquoted YAML plain scalars
        (`@` is a reserved indicator) — an unquoted line is a parse
        hazard, not just a style nit."""
        for name in ("spec-review-scout", "factory-researcher"):
            with self.subTest(role=name):
                model_line = next(l for l in fm_lines(name)
                                  if l.startswith("model:"))
                self.assertEqual(model_line, 'model: "@smol"')
        for name in ("auditor", "spec-review-correctness",
                     "spec-review-security", "release-manager",
                     "factory-reviewer-code", "factory-reviewer-security",
                     "factory-validator"):
            with self.subTest(role=name):
                model_line = next(l for l in fm_lines(name)
                                  if l.startswith("model:"))
                self.assertEqual(model_line, 'model: "@slow"')
        # analyst and developer moved from sonnet to inherit (no model line)
        for name in ("analyst", "developer"):
            self.assertFalse(
                any(l.startswith("model:") for l in fm_lines(name)), name)

    def test_non_tiered_roles_have_no_model_line(self):
        for name in ("analyst", "developer", "architect", "tester",
                     "panelist", "researcher", "integrator",
                     "spec-review-quality", "spec-review-fixer",
                     "spec-review-confirmer", "spec-review-verifier",
                     "factory-spec-writer", "factory-test-writer",
                     "factory-builder", "factory-reviewer-ux",
                     "factory-reviewer-ui"):
            with self.subTest(role=name):
                self.assertFalse(
                    any(l.startswith("model:") for l in fm_lines(name)), name)

    def test_thinking_level_follows_effort_never_model_tier(self):
        """`thinking-level:` follows each brief's own `effort:` line —
        never the model step (`@smol`, inherit, or `@slow`)."""
        expected_effort = {
            "researcher": "medium",
            "spec-review-scout": "medium",
            "factory-researcher": "medium",
        }
        for path in sorted((SKILL / "agents").glob("*.md")):
            stem = path.stem
            want = expected_effort.get(stem, "high")
            with self.subTest(role=stem):
                levels = [l for l in fm_lines(stem)
                          if l.startswith("thinking-level:")]
                self.assertEqual(levels, [f"thinking-level: {want}"])


class BriefGrammarRenderTests(unittest.TestCase):
    """How omp-defs.py renders the kit's brief grammar — the model step
    off `model:` + `model-step:`, the reasoning effort off `effort:`
    (tools/brief_grammar.py holds the lists)."""

    def test_sonnet_is_the_economy_alias(self):
        self.assertEqual(
            [l for l in render_lines("model: sonnet", "tools: Read")
             if l.startswith("model:")],
            ['model: "@smol"'])

    def test_inherit_and_no_model_line_render_no_model_line(self):
        for model in ("model: inherit", "model:", None):
            with self.subTest(model=model):
                lines = render_lines(model, "tools: Read")
                self.assertFalse(any(l.startswith("model:") for l in lines))

    def test_the_marker_renders_the_slow_alias_and_no_marker_key(self):
        # `@` is a reserved YAML indicator: the alias stays quoted
        for model in ("model: inherit", None):
            with self.subTest(model=model):
                lines = render_lines(model, "model-step: step-up",
                                     "tools: Read")
                self.assertEqual(
                    [l for l in lines if l.startswith("model:")],
                    ['model: "@slow"'])
                self.assertFalse(
                    any(l.startswith("model-step:") for l in lines))

    def test_thinking_level_follows_effort(self):
        for effort in ("low", "medium", "high"):
            with self.subTest(effort=effort):
                lines = render_lines("model: inherit", f"effort: {effort}",
                                     "tools: Read")
                self.assertEqual(
                    [l for l in lines if l.startswith("thinking-level:")],
                    [f"thinking-level: {effort}"])

    def test_no_effort_line_renders_no_thinking_level(self):
        for lines in (("model: inherit",), ("model: sonnet",),
                      ("model: inherit", "model-step: step-up"), ("effort:",)):
            with self.subTest(lines=lines):
                rendered = render_lines(*lines, "tools: Read")
                self.assertFalse(
                    any(l.startswith("thinking-level:") for l in rendered))

    def test_the_step_and_the_effort_are_independent_lines(self):
        # the economy step with the deepest effort, the step-up with none
        cheap_deep = render_lines("model: sonnet", "effort: high",
                                  "tools: Read")
        self.assertIn('model: "@smol"', cheap_deep)
        self.assertIn("thinking-level: high", cheap_deep)
        up_shallow = render_lines("model: inherit", "model-step: step-up",
                                  "effort: low", "tools: Read")
        self.assertEqual([l for l in up_shallow if l.startswith("model:")],
                         ['model: "@slow"'])
        self.assertIn("thinking-level: low", up_shallow)

    def test_the_whole_def_through_main(self):
        with tempfile.TemporaryDirectory() as td:
            skill = brief_skill(Path(td), "sk", {
                "spec-cheap": ("model: sonnet", "effort: low", "tools: Read"),
                "spec-std": ("model: inherit", "effort: high", "tools: Read"),
                "spec-up": ("model: inherit", "model-step: step-up",
                            "effort: medium", "tools: Read"),
            })
            out = Path(td) / "out"
            self.assertEqual(run_gen_rc(skill, out)[0], 0)

            def fm(role):
                return fm_lines_of((out / f"{role}.md").read_text())

            self.assertEqual(
                fm("spec-cheap"),
                ["name: spec-cheap", "description: 'does a thing'",
                 'model: "@smol"', "tools: read", "thinking-level: low"])
            self.assertEqual(
                fm("spec-std"),
                ["name: spec-std", "description: 'does a thing'",
                 "tools: read", "thinking-level: high"])
            self.assertEqual(
                fm("spec-up"),
                ["name: spec-up", "description: 'does a thing'",
                 'model: "@slow"', "tools: read", "thinking-level: medium"])


OFF_GRAMMAR = (  # frontmatter line -> the key, the token the refusal names
    ("model: opus", "model", "opus"),
    ("model: Sonnet", "model", "Sonnet"),
    ("model: inherit+1", "model", "inherit+1"),
    ("model: glm-4.6", "model", "glm-4.6"),
    ("model-step: up", "model-step", "up"),
    ("effort: xhigh", "effort", "xhigh"),
    ("effort: Low", "effort", "Low"),
)


class GrammarGateTests(unittest.TestCase):
    """A value outside the brief grammar stops the run before the first
    write, naming the file and the token — never guessed into a tier
    (the old catch-all read any non-`inherit` model as `@smol`, a step
    down)."""

    def test_parse_stays_total_on_an_off_grammar_brief(self):
        # parse() runs when this module imports: it returns the value as
        # written, and the staging loop's gate refuses it
        for line, key, token in OFF_GRAMMAR:
            with self.subTest(line=line), tempfile.TemporaryDirectory() as td:
                skill = brief_skill(Path(td), "sk", {"spec-bad": (line,)})
                name, desc, fields, body = omp_defs.parse(
                    skill / "agents" / "spec-bad.md")
                self.assertEqual((name, fields[key], body),
                                 ("spec-bad", token, "body spec-bad\n"))

    def test_an_off_grammar_token_aborts_before_the_first_write(self):
        for line, key, token in OFF_GRAMMAR:
            with self.subTest(line=line), tempfile.TemporaryDirectory() as td:
                skill = brief_skill(Path(td), "sk", {
                    "spec-good": ("model: inherit", "tools: Read"),
                    # sorted after the good role: the abort must not
                    # depend on the failure coming first
                    "spec-zzz": (line, "tools: Read"),
                })
                out = Path(td) / "out"
                with self.assertRaises(SystemExit) as cm:
                    run_gen(skill, out)
                self.assertIn(
                    f"{skill / 'agents' / 'spec-zzz.md'}: `{line}` — ",
                    str(cm.exception))
                # the good role was staged, never written, and no manifest
                self.assertFalse(out.exists())

    def test_the_sonnet_pair_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            skill = brief_skill(Path(td), "sk", {
                "spec-x": ("model: sonnet", "model-step: step-up",
                           "tools: Read")})
            out = Path(td) / "out"
            with self.assertRaises(SystemExit) as cm:
                run_gen(skill, out)
            message = str(cm.exception)
            self.assertIn(f"{skill / 'agents' / 'spec-x.md'}: "
                          "`model-step: step-up` — ", message)
            self.assertIn("`model: inherit`", message)
            self.assertIn("`model: sonnet`", message)
            self.assertFalse(out.exists())

    def test_an_existing_output_dir_is_left_byte_identical(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            skill = brief_skill(Path(td), "sk", {
                "spec-good": ("model: inherit", "tools: Read")})
            run_gen(skill, out)
            before = {p.name: p.read_bytes() for p in out.iterdir()}
            (skill / "agents" / "spec-zzz.md").write_text(
                "---\nname: spec-zzz\ndescription: does a thing\n"
                "model: haiku\n---\nbody\n")
            with self.assertRaises(SystemExit):
                run_gen(skill, out)
            self.assertEqual(
                {p.name: p.read_bytes() for p in out.iterdir()}, before)

    def test_an_unknown_key_is_dropped_not_refused(self):
        # the grammar governs three keys; any other top-level key was
        # never this generator's to judge — dropped, as before
        with tempfile.TemporaryDirectory() as td:
            skill = brief_skill(Path(td), "sk", {
                "spec-x": ("model: inherit", "tools: Read",
                           "foo: bar", "disallowedTools: Write")})
            out = Path(td) / "out"
            rc, output = run_gen_rc(skill, out)
            self.assertEqual(rc, 0, output)
            text = (out / "spec-x.md").read_text()
            self.assertNotIn("foo:", text)
            self.assertNotIn("disallowedTools", text)
            self.assertIn("tools: read", text)


class ToolMappingTests(unittest.TestCase):
    """omp_tools(): the Claude tool-name -> omp tool-name derivation the
    module docstring describes, exercised directly plus against every
    real shipped role as a parity guard."""

    def test_maps_and_lowercases_known_tools(self):
        self.assertEqual(
            omp_defs.omp_tools("Read, Grep, Glob, Bash, Write, Edit"),
            "read, grep, glob, bash, write, edit")

    def test_websearch_renamed_others_dropped(self):
        self.assertEqual(
            omp_defs.omp_tools("Read, WebSearch, WebFetch, Skill, NotebookEdit"),
            "read, web_search")

    def test_every_shipped_role_tools_line_matches_expected(self):
        expected = {
            "analyst": "read, grep, glob, bash, write, edit, web_search",
            "architect": "read, grep, glob, bash, write, edit",
            "tester": "read, grep, glob, bash, write, edit",
            "developer": "read, grep, glob, bash, write, edit",
            "auditor": "read, grep, glob",
            "researcher": "read, grep, glob, web_search",
            "factory-researcher": "read, grep, glob, web_search",
            "factory-spec-writer": "read, grep, glob, bash, write, edit, web_search",
            "factory-test-writer": "read, grep, glob, bash, write, edit",
            "factory-builder": "read, grep, glob, bash, write, edit",
            "factory-reviewer-code": "read, grep, glob",
            "factory-reviewer-security": "read, grep, glob",
            "factory-reviewer-ux": "read, grep, glob",
            "factory-reviewer-ui": "read, grep, glob",
            "factory-validator": "read, grep, glob",
        }
        for name, want in expected.items():
            tools_line = next(l for l in fm_lines(name) if l.startswith("tools:"))
            self.assertEqual(tools_line, f"tools: {want}", name)


class ManifestProvenanceTests(unittest.TestCase):
    """Stale-cleanup ownership proof: deletion requires the skill's own
    manifest naming the file with a matching content hash. A foreign
    file in a shared --out dir — even one named like this skill's roles
    — is never touched, so a hand-made `spec-foo.md` is safe."""

    def test_first_run_removes_nothing_and_establishes_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            skill = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            output = run_gen(skill, out)
            self.assertIn("stale-check skipped", output)
            self.assertTrue(
                omp_defs.manifest_path_for(out, skill).is_file())
            manifest = omp_defs.manifest_path_for(out, skill).read_text()
            self.assertIn(" alpha.md", manifest)
            self.assertIn(" beta.md", manifest)

    def test_role_dropped_from_source_is_removed(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            skill = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            run_gen(skill, out)
            scratch_skill(Path(td), "skill-a", ["alpha"])  # beta is gone
            output = run_gen(skill, out)
            self.assertIn("omp def removed beta.md", output)
            self.assertFalse((out / "beta.md").exists())
            self.assertTrue((out / "alpha.md").exists())

    def test_foreign_same_prefix_file_never_touched(self):
        """A hand-made file sharing the skill's role prefix is foreign —
        the manifest is the only ownership record that counts."""
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            skill = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            run_gen(skill, out)
            foreign = out / "beta-clone.md"
            foreign.write_text("---\nname: beta-clone\n---\nhand-made\n")
            output = run_gen(skill, out)
            self.assertTrue(foreign.exists())
            self.assertNotIn("removed beta-clone.md", output)

    def test_edited_generated_file_is_kept_with_loud_note(self):
        """A generated file edited since generation is no longer provably
        ours — kept, loudly, not silently deleted."""
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            skill = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            run_gen(skill, out)
            (out / "beta.md").write_text(
                "---\nname: beta\n---\nhand-edited body\n")
            scratch_skill(Path(td), "skill-a", ["alpha"])
            output = run_gen(skill, out)
            self.assertIn("omp def kept beta.md", output)
            self.assertIn("changed since generation", output)
            self.assertTrue((out / "beta.md").exists())

    def test_manifest_is_per_skill_in_shared_out(self):
        """Two skills sharing one --out dir each track their own files;
        one skill's stale cleanup never deletes the other's roles."""
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            a = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            b = scratch_skill(Path(td), "skill-b", ["gamma"])
            run_gen(a, out)
            run_gen(b, out)
            scratch_skill(Path(td), "skill-a", ["alpha"])
            run_gen(a, out)
            self.assertFalse((out / "beta.md").exists())
            self.assertTrue((out / "gamma.md").exists())
            self.assertTrue(
                omp_defs.manifest_path_for(out, b).is_file())


class WriteGateTests(unittest.TestCase):
    """On the omp deploy root the per-skill manifest is the
    provenance ledger, so a role destination is replaced only when its
    current hash is recorded there — a foreign file at a role name,
    byte-different or byte-identical, with or without a manifest yet, is
    refused before any write, never clobbered or silently adopted."""

    def test_unledgered_role_named_file_is_refused_and_kept(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            out.mkdir()
            intruder = out / "alpha.md"
            intruder.write_text("---\nname: alpha\n---\nhand-made\n")
            skill = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            rc, output = run_gen_rc(skill, out)
            self.assertEqual(rc, 1)
            self.assertIn("REFUSE", output)
            self.assertIn("hand-made", intruder.read_text())
            # planned before any write: the refusal leaves the whole
            # destination untouched and establishes no manifest
            self.assertFalse((out / "beta.md").exists())
            self.assertFalse(
                omp_defs.manifest_path_for(out, skill).exists())

    def test_drifted_generated_file_is_refused_and_manifest_untouched(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            skill = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            run_gen(skill, out)
            manifest_before = (
                omp_defs.manifest_path_for(out, skill).read_bytes())
            dest = out / "alpha.md"
            dest.write_text(dest.read_text() + "\nhand-edited\n")
            rc, output = run_gen_rc(skill, out)
            self.assertEqual(rc, 1)
            self.assertIn("REFUSE", output)
            self.assertIn("hand-edited", dest.read_text())
            self.assertEqual(
                omp_defs.manifest_path_for(out, skill).read_bytes(),
                manifest_before)

    def test_owned_update_is_applied_and_remanifested(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            skill = scratch_skill(Path(td), "skill-a", ["alpha"])
            run_gen(skill, out)
            src = skill / "agents" / "alpha.md"
            src.write_text(
                "---\nname: alpha\ndescription: does a thing\n"
                "model: inherit\ntools: Read, Grep\n---\nbody v2\n")
            rc, output = run_gen_rc(skill, out)
            self.assertEqual(rc, 0, output)
            self.assertIn("body v2", (out / "alpha.md").read_text())
            manifest = omp_defs.manifest_path_for(out, skill).read_text()
            want = hashlib.sha256((out / "alpha.md").read_bytes()).hexdigest()
            self.assertEqual(manifest, f"{want} alpha.md\n")

    def test_role_handed_to_a_sibling_skill_is_taken_over_and_kept(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            a = scratch_skill(Path(td), "skill-a", ["alpha", "beta"])
            run_gen(a, out)
            b = scratch_skill(Path(td), "skill-b", ["beta"])
            rc, output = run_gen_rc(b, out)
            self.assertEqual(rc, 0, output)
            self.assertNotIn(
                "beta.md", omp_defs.manifest_path_for(out, a).read_text())
            scratch_skill(Path(td), "skill-a", ["alpha"])
            run_gen(a, out)
            self.assertTrue((out / "beta.md").exists())


class GenerationEndToEndTests(unittest.TestCase):
    """main()'s file-generation + scoped stale-removal loop."""

    def test_generates_one_file_per_source_role(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            omp_defs.main(["--skill-dir", str(SKILL), "--out", str(out)])
            produced = sorted(p.name for p in out.glob("*.md"))
            source = sorted(p.name for p in (SKILL / "agents").glob("*.md"))
            self.assertEqual(produced, source)

    def test_second_skill_needs_no_new_code(self):
        """A skill whose agents/ dir shares no naming convention with
        the real skill still generates correctly through the same parse()
        / render() path — the tool has no skill-specific branch."""
        with tempfile.TemporaryDirectory() as td:
            skill = Path(td) / "other-skill"
            (skill / "agents").mkdir(parents=True)
            (skill / "agents" / "other-role.md").write_text(
                "---\nname: other-role\ndescription: does a thing\n"
                "model: inherit\ntools: Read, Grep\n---\nbody\n")
            out = Path(td) / "out"
            omp_defs.main(["--skill-dir", str(skill), "--out", str(out)])
            rendered = (out / "other-role.md").read_text()
            self.assertIn("tools: read, grep", rendered)
            self.assertNotIn("model:", rendered)


if __name__ == "__main__":
    unittest.main(verbosity=2)
