"""Tests for tools/agent-defs.py — the opencode/droid/agy def generator.
Run via tools/tests/run.sh (needs Python >= 3.10).

Same philosophy as test_omp_defs.py: the generator derives everything
by parsing each source role's own Claude-style frontmatter — no
per-role table to test in isolation — so these exercise it against
every skill's real shipped agents/*.md (all 25 distinct archetype
briefs, staged into one skill dir), plus a synthetic scratch skill
for staging and no-deletion behavior sync.sh can't safely practice on
the live shared roots.

The model step and the reasoning effort are read through the kit's brief
grammar (tools/brief_grammar.py holds the allow-lists; its own suite is
test_brief_grammar.py). Every shipped brief carries its quality-first
assignment (`model:`, optional `model-step: step-up`, and `effort:`),
and additional edge cases and the refusal gate are exercised on
synthetic briefs.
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

# `bash` per read-only brief, as its `tools:` line grants it — write is
# denied for all of them, and the shell for none: spec-review's oracle hands
# a reader its diff as a file, so no shipped reader holds a shell.
REVIEW_JUDGE_BRIEFS = ("spec-review-confirmer.md", "spec-review-verifier.md")
REVIEW_LENS_BRIEFS = ("spec-review-scout.md", "spec-review-correctness.md",
                      "spec-review-security.md", "spec-review-quality.md")
FACTORY_READER_BRIEFS = ("factory-reviewer-code.md",
                         "factory-reviewer-security.md",
                         "factory-reviewer-ux.md",
                         "factory-reviewer-ui.md",
                         "factory-validator.md")
READER_BASH = {
    "auditor.md": "deny",
    "panelist.md": "deny",
    "integrator.md": "deny",
    "release-manager.md": "deny",
    **dict.fromkeys(REVIEW_LENS_BRIEFS, "deny"),
    "spec-review-confirmer.md": "deny",
    "spec-review-verifier.md": "deny",
    **dict.fromkeys(FACTORY_READER_BRIEFS, "deny"),
}
READONLY_ROLES = tuple(n for n, bash in READER_BASH.items() if bash == "deny")
SHELL_READER_ROLES = tuple(n for n, bash in READER_BASH.items() if bash == "allow")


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
    "agent_defs", REPO_ROOT / "tools" / "agent-defs.py")
agent_defs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(agent_defs)

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)
DROID_NAME = re.compile(r"^[a-z0-9-_]+$")


def run(target, skill_dir, out):
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        agent_defs.main(["--target", target, "--skill-dir", str(skill_dir),
                         "--out", str(out)])
    return Path(out)


def run_rc(target, skill_dir, out):
    """(exit code, stdout) — for behavior that refuses instead of raising."""
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = agent_defs.main(["--target", target, "--skill-dir", str(skill_dir),
                              "--out", str(out)])
    return rc, buf.getvalue()


def source_roles():
    return sorted(p for p in (SKILL / "agents").glob("*.md")
                  if not p.name.startswith("_"))


LEDGER = ".spec-dev-kit-deployed"


def make_skill(tmp, names):
    agents = tmp / "sk" / "agents"
    agents.mkdir(parents=True)
    for n in names:
        (agents / f"{n}.md").write_text(
            f"---\nname: {n}\ndescription: role {n}\ntools: Read, Bash\n---\n\nbody {n}\n")
    return tmp / "sk"


def make_briefs(tmp, briefs: dict):
    """A skill from {role: its frontmatter lines after name/description}
    — the caller's grammar lines, verbatim."""
    agents = tmp / "sk" / "agents"
    agents.mkdir(parents=True)
    for role, lines in briefs.items():
        fm = "\n".join((f"name: {role}", f"description: role {role}", *lines))
        (agents / f"{role}.md").write_text(f"---\n{fm}\n---\n\nbody {role}\n")
    return tmp / "sk"


def render_brief(target, lines):
    """(frontmatter, stdout) of one synthetic brief's def from the real
    generator; the brief carries exactly the given frontmatter lines."""
    with tempfile.TemporaryDirectory() as tmp:
        skill = make_briefs(Path(tmp), {"spec-x": lines})
        out = Path(tmp) / "out"
        rc, stdout = run_rc(target, skill, out)
        assert rc == 0, stdout
        text = (out / "spec-x.md").read_text()
        return FM.match(text).group(1), stdout


def fm_keys(fm: str) -> set:
    """Every frontmatter key, the permission map's included."""
    return {line.split(":")[0].strip() for line in fm.splitlines()
            if line.strip()}


# every frontmatter key a generated def may carry, the permission map's
# included — Kilo's map has `skill` where opencode's has none
OPENCODE_KEYS = {"description", "mode", "permission", "read", "edit",
                 "bash", "glob", "grep", "webfetch", "websearch", "task"}
KILO_KEYS = OPENCODE_KEYS | {"skill"}
DROID_KEYS = {"name", "description", "model", "tools"}
STEP_UP = ("model: inherit", "model-step: step-up", "effort: high",
           "tools: Read, Bash")


def ledger_entries(out: Path) -> dict:
    lines = (out / LEDGER).read_text().splitlines()
    return {name: sha for sha, name in (l.split(" ", 1) for l in lines)}


class OpencodeDefsTests(unittest.TestCase):
    def gen(self, tmp):
        return run("opencode", SKILL, tmp / "oc")

    def test_every_role_is_subagent_and_never_spawns(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for src in source_roles():
                text = (out / src.name).read_text()
                fm = FM.match(text).group(1)
                self.assertIn("mode: subagent", fm, src.name)
                self.assertIn("  task: deny", fm, src.name)

    def test_readonly_role_denies_edit_and_bash(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for name in READONLY_ROLES:
                with self.subTest(role=name):
                    fm = FM.match((out / name).read_text()).group(1)
                    self.assertIn("  edit: deny", fm)
                    self.assertIn("  bash: deny", fm)
                    self.assertIn("  read: allow", fm)

    def test_shell_reader_keeps_bash_and_never_gets_a_write(self):
        # no shipped reader holds a shell; a brief that did keeps it, without a write
        self.assertEqual(SHELL_READER_ROLES, ())
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            out = run("opencode", make_skill(tmp, ["spec-shell"]), tmp / "oc")
            fm = FM.match((out / "spec-shell.md").read_text()).group(1)
            self.assertIn("  bash: allow", fm)
            self.assertIn("  edit: deny", fm)
            self.assertIn("  read: allow", fm)

    def test_body_is_verbatim(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for src in source_roles():
                _, _, _, body = agent_defs.parse(src)
                self.assertTrue(
                    (out / src.name).read_text().endswith(body))

    def test_researcher_gets_web_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for name in ("analyst.md", "factory-spec-writer.md"):
                fm = FM.match((out / name).read_text()).group(1)
                self.assertIn("  websearch: allow", fm, name)
                self.assertIn("  webfetch: allow", fm, name)
                self.assertIn("  edit: allow", fm, name)
            factory_res = FM.match(
                (out / "factory-researcher.md").read_text()).group(1)
            self.assertIn("  websearch: allow", factory_res)
            self.assertIn("  webfetch: allow", factory_res)
            self.assertIn("  edit: deny", factory_res)
            self.assertIn("  bash: deny", factory_res)

    def test_no_model_line_whatever_the_step(self):
        # opencode wants provider-qualified ids the briefs don't carry:
        # no step renders a model line, and neither grammar line is a key
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            self.assertEqual(len(source_roles()), 25)
            for src in source_roles():
                fm = FM.match((out / src.name).read_text()).group(1)
                self.assertNotIn("model:", fm, src.name)
                self.assertEqual(fm_keys(fm), OPENCODE_KEYS, src.name)
        for lines in (("model: sonnet",), ("model: inherit",),
                      ("model-step: step-up",), STEP_UP):
            with self.subTest(lines=lines):
                fm, _ = render_brief("opencode", lines)
                self.assertNotIn("model:", fm)
                self.assertEqual(fm_keys(fm), OPENCODE_KEYS)

    def test_an_omitted_marker_is_said_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, stdout = run_rc("opencode", SKILL, Path(tmp) / "oc")
            self.assertEqual(rc, 0, stdout)
            notices = sorted(line for line in stdout.splitlines()
                             if line.startswith("notice "))
            self.assertEqual(notices, [
                f"notice opencode def {name}: `model-step: step-up` omitted "
                "— not expressible in an opencode def; it rides the spawn "
                "call"
                for name in ("auditor.md", "factory-reviewer-code.md",
                             "factory-reviewer-security.md",
                             "factory-validator.md", "release-manager.md",
                             "spec-review-correctness.md",
                             "spec-review-security.md")])
        _, stdout = render_brief("opencode", STEP_UP)
        self.assertEqual(
            [line for line in stdout.splitlines()
             if line.startswith("notice ")],
            ["notice opencode def spec-x.md: `model-step: step-up` omitted "
             "— not expressible in an opencode def; it rides the spawn "
             "call"])
        for lines in (("model: inherit",), ("model: sonnet", "effort: high")):
            with self.subTest(lines=lines):
                _, stdout = render_brief("opencode", lines)
                self.assertNotIn("notice", stdout)


class DroidDefsTests(unittest.TestCase):
    def gen(self, tmp):
        return run("droid", SKILL, tmp / "dr")

    def test_readonly_set_collapses_to_category(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for name in READONLY_ROLES:
                with self.subTest(role=name):
                    self.assertIn("tools: read-only", (out / name).read_text())

    def test_shell_reader_keeps_execute_and_never_gets_a_write(self):
        # no shipped reader holds a shell; a brief that did keeps it, without a write
        self.assertEqual(SHELL_READER_ROLES, ())
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            out = run("droid", make_skill(tmp, ["spec-shell"]), tmp / "dr")
            fm = FM.match((out / "spec-shell.md").read_text()).group(1)
            self.assertIn('tools: ["Read", "Execute"]', fm)
            self.assertNotIn("Create", fm)
            self.assertNotIn('"Edit"', fm)

    def test_tool_ids_map_to_factory_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for name in ("developer.md", "factory-builder.md"):
                imp = (out / name).read_text()
                for tid in ("Read", "Execute", "Create", "Edit"):
                    self.assertIn(f'"{tid}"', imp, name)
                self.assertNotIn('"Bash"', imp, name)
                self.assertNotIn('"Write"', imp, name)

    def test_names_valid_and_model_inherits(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            self.assertEqual(len(source_roles()), 25)
            for src in source_roles():
                p = out / src.name
                fm = FM.match(p.read_text()).group(1)
                name = next(l.split(":", 1)[1].strip()
                            for l in fm.splitlines() if l.startswith("name:"))
                self.assertRegex(name, DROID_NAME)
                self.assertIn("model: inherit", fm, p.name)
                self.assertNotIn("reasoningEffort", fm, p.name)

    def test_grammar_lines_never_reach_the_def(self):
        # model: inherit ALWAYS — whatever the brief's step; the step
        # rides the Task call's complexity and reasoningEffort is ignored
        # under inherit, so neither line is written
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for src in source_roles():
                p = out / src.name
                fm = FM.match(p.read_text()).group(1)
                self.assertEqual(fm_keys(fm), DROID_KEYS, p.name)
        fm, _ = render_brief("droid", ("model: inherit", "model-step: step-up",
                                       "effort: high", "tools: Read"))
        self.assertEqual(fm, "name: spec-x\ndescription: 'role spec-x'\n"
                              "model: inherit\ntools: read-only")
        for lines in (("model-step: step-up",),
                      ("model: inherit", "effort: low"),
                      ("model: inherit", "model-step: step-up",
                       "tools: Read, Bash")):
            with self.subTest(lines=lines):
                fm, _ = render_brief("droid", lines)
                # no key outside the four a droid def is made of (a brief
                # with no `tools:` line renders no `tools` key)
                self.assertLessEqual(fm_keys(fm), DROID_KEYS)
                self.assertIn("model: inherit", fm)

    def test_an_omitted_grammar_line_is_said_in_one_notice(self):
        cases = ((STEP_UP, "`model-step: step-up` and `effort: high`"),
                 (("model: inherit", "effort: low"), "`effort: low`"),
                 (("model-step: step-up",), "`model-step: step-up`"))
        for lines, omitted in cases:
            with self.subTest(lines=lines):
                _, stdout = render_brief("droid", lines)
                self.assertEqual(
                    [line for line in stdout.splitlines()
                     if line.startswith("notice ")],
                    [f"notice droid def spec-x.md: {omitted} omitted — inert "
                     "in a droid def under model: inherit; the step rides "
                     "the Task call's complexity"])
        for lines in (("model: sonnet",), ("model: inherit",)):
            with self.subTest(lines=lines):
                _, stdout = render_brief("droid", lines)
                self.assertNotIn("notice", stdout)


class KiloDefsTests(unittest.TestCase):
    def gen(self, tmp):
        return run("kilo", SKILL, tmp / "ki")

    def test_every_role_is_subagent_and_never_spawns(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for src in source_roles():
                text = (out / src.name).read_text()
                fm = FM.match(text).group(1)
                self.assertIn("mode: subagent", fm, src.name)
                self.assertIn("  task: deny", fm, src.name)

    def test_readonly_role_denies_edit_and_bash(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for name in READONLY_ROLES:
                with self.subTest(role=name):
                    fm = FM.match((out / name).read_text()).group(1)
                    self.assertIn("  edit: deny", fm)
                    self.assertIn("  bash: deny", fm)
                    self.assertIn("  read: allow", fm)
                    self.assertIn("  glob: allow", fm)
                    self.assertIn("  grep: allow", fm)

    def test_shell_reader_keeps_bash_and_never_gets_a_write(self):
        # no shipped reader holds a shell; a brief that did keeps it, without a write
        self.assertEqual(SHELL_READER_ROLES, ())
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            out = run("kilo", make_skill(tmp, ["spec-shell"]), tmp / "ki")
            fm = FM.match((out / "spec-shell.md").read_text()).group(1)
            self.assertIn("  bash: allow", fm)
            self.assertIn("  edit: deny", fm)
            self.assertIn("  read: allow", fm)

    def test_model_omitted_and_body_verbatim(self):
        # Kilo wants provider-prefixed model IDs the briefs don't
        # carry, so the def carries none and the agent inherits the
        # session default; the body is the brief, verbatim.
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for src in source_roles():
                _, _, _, body = agent_defs.parse(src)
                fm = FM.match((out / src.name).read_text()).group(1)
                self.assertNotIn("model:", fm)
                self.assertTrue(
                    (out / src.name).read_text().endswith(body))

    def test_qa_keeps_skill_allow(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.gen(Path(tmp))
            for name in ("tester.md", "factory-test-writer.md"):
                fm = FM.match((out / name).read_text()).group(1)
                self.assertIn("  skill: allow", fm, name)
                self.assertIn("  edit: allow", fm, name)  # writes test(s).md

    def test_grammar_keys_are_never_forwarded(self):
        # Kilo passes a key it does not know on to the provider: the def
        # is built from nothing but the lines render_kilo writes, so the
        # exact key set is the proof — no model, no step, no effort
        fm, stdout = render_brief(
            "kilo", ("model: inherit", "model-step: step-up", "effort: high",
                     "tools: Read, Bash"))
        self.assertEqual(fm_keys(fm), KILO_KEYS)
        self.assertEqual(
            [line for line in stdout.splitlines()
             if line.startswith("notice ")],
            ["notice kilo def spec-x.md: `model-step: step-up` omitted — "
             "not expressible in a kilo def and never forwarded (Kilo "
             "passes an unknown key on to the provider); it rides the "
             "spawn call"])
        for lines in (("model: inherit", "effort: high"), ("model: sonnet",)):
            with self.subTest(lines=lines):
                fm, stdout = render_brief("kilo", lines)
                self.assertEqual(fm_keys(fm), KILO_KEYS)
                self.assertNotIn("notice", stdout)


class AgyDefsTests(unittest.TestCase):
    def test_personas_are_byte_verbatim_copies(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = run("agy", SKILL, Path(tmp) / "ag")
            for src in source_roles():
                self.assertEqual((out / src.name).read_bytes(),
                                 src.read_bytes())

    def test_agy_writes_no_ledger(self):
        # agy output is committed repo content — git is its provenance,
        # so no destination ledger file is created beside the personas.
        with tempfile.TemporaryDirectory() as tmp:
            out = run("agy", SKILL, Path(tmp) / "ag")
            self.assertFalse((out / LEDGER).exists())

    def test_grammar_lines_are_carried_verbatim_and_nothing_is_refused(self):
        # agy is a byte copy: it validates nothing and renders nothing,
        # so an off-grammar brief passes it too — the gate ahead of it is
        # omp-defs.py's preflight, which sync.sh runs first
        with tempfile.TemporaryDirectory() as tmp:
            skill = make_briefs(Path(tmp), {
                "spec-up": STEP_UP,
                "spec-off": ("model: inherit+1", "effort: xhigh",
                             "model-step: step-up"),
            })
            out = run("agy", skill, Path(tmp) / "ag")
            for role in ("spec-up", "spec-off"):
                source = (skill / "agents" / f"{role}.md").read_bytes()
                self.assertEqual((out / f"{role}.md").read_bytes(), source)


class GrammarGateTests(unittest.TestCase):
    """A value outside the brief grammar (tools/brief_grammar.py holds
    the lists) stops every generated dialect before the first write,
    naming the file and the token — the same gate as omp-defs.py's, so a
    sync refuses it whole. agy is the exception by design: a byte copy
    that validates nothing (AgyDefsTests)."""

    OFF_GRAMMAR = (  # frontmatter line -> the token the refusal names
        ("model: opus", "opus"),
        ("model: Sonnet", "Sonnet"),
        ("model: inherit+1", "inherit+1"),
        ("model: glm-4.6", "glm-4.6"),
        ("model-step: up", "up"),
        ("effort: xhigh", "xhigh"),
        ("effort: Low", "Low"),
    )
    DIALECTS = ("opencode", "droid", "kilo")

    def test_parse_stays_total_on_an_off_grammar_brief(self):
        # parse() runs for every staged role at this module's import: it
        # returns the value as written, and the staging loop refuses it
        for line, token in self.OFF_GRAMMAR:
            with self.subTest(line=line):
                with tempfile.TemporaryDirectory() as tmp:
                    skill = make_briefs(Path(tmp), {"spec-bad": (line,)})
                    name, desc, fields, body = agent_defs.parse(
                        skill / "agents" / "spec-bad.md")
                    key = line.split(": ", 1)[0]
                    self.assertEqual((name, fields),
                                     ("spec-bad", {key: token}))

    def test_an_off_grammar_token_aborts_before_the_first_write(self):
        for target in self.DIALECTS:
            for line, token in self.OFF_GRAMMAR:
                with self.subTest(target=target, line=line):
                    with tempfile.TemporaryDirectory() as tmp:
                        skill, out = self.deployed(target, Path(tmp))
                        before = {p.name: p.read_bytes()
                                  for p in out.iterdir()}
                        # sorted after the good role: the abort must not
                        # depend on the failure coming first
                        (skill / "agents" / "spec-zzz.md").write_text(
                            f"---\nname: spec-zzz\ndescription: x\n{line}\n"
                            "---\n\nbody\n")
                        self.refused(target, skill, out, "spec-zzz.md",
                                     f"`{line}` — ")
                        self.assertEqual(
                            {p.name: p.read_bytes() for p in out.iterdir()},
                            before)

    def test_the_sonnet_pair_is_refused_on_every_dialect(self):
        for target in self.DIALECTS:
            with self.subTest(target=target):
                with tempfile.TemporaryDirectory() as tmp:
                    skill, out = self.deployed(target, Path(tmp))
                    (skill / "agents" / "spec-x.md").write_text(
                        "---\nname: spec-x\ndescription: x\nmodel: sonnet\n"
                        "model-step: step-up\n---\n\nbody\n")
                    self.refused(
                        target, skill, out, "spec-x.md",
                        "`model-step: step-up` — valid only beside "
                        "`model: inherit`, not `model: sonnet`")

    @staticmethod
    def deployed(target, tmp: Path):
        """(skill, out) after a prior deploy of one good brief that
        carries both grammar lines — so an aborted rerun has a notice it
        could have printed."""
        skill = make_briefs(tmp, {"spec-good": STEP_UP})
        return skill, run(target, skill, tmp / "out")

    def refused(self, target, skill, out, role, expected):
        """The rerun exits naming the file and then exactly `expected`,
        and prints nothing: an omitted line's notice is staged, never
        said on a refused run."""
        import contextlib, io
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            with self.assertRaises(SystemExit) as cm:
                agent_defs.main(["--target", target, "--skill-dir", str(skill),
                                 "--out", str(out)])
        self.assertTrue(str(cm.exception).startswith(
            f"{skill / 'agents' / role}: {expected}"), str(cm.exception))
        self.assertEqual(said.getvalue(), "")


class StagingAndNoDeletionTests(unittest.TestCase):
    def test_regeneration_deletes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-aaa", "spec-bbb"])
            out = run("droid", skill, tmp / "out")
            (out / "spec-stale.md").write_text("stale\n")  # same prefix, never generated
            (out / "other-skill.md").write_text("foreign\n")
            (skill / "agents" / "spec-bbb.md").unlink()  # role dropped upstream
            stale_bbb = (out / "spec-bbb.md").read_bytes()  # this tool's previous output
            run("droid", skill, tmp / "out")
            self.assertEqual((out / "spec-stale.md").read_text(), "stale\n")
            self.assertEqual((out / "other-skill.md").read_text(), "foreign\n")
            self.assertEqual((out / "spec-bbb.md").read_bytes(), stale_bbb)
            self.assertIn("name: spec-aaa", (out / "spec-aaa.md").read_text())

    def test_bad_role_aborts_before_first_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-good"])
            out = run("opencode", skill, tmp / "out")
            (out / "foreign.md").write_text("foreign\n")
            before = {p.name: p.read_bytes() for p in out.iterdir()}
            # sorted after the good role: the abort must not depend on
            # the failure coming first
            (skill / "agents" / "spec-zzz.md").write_text(
                "---\nname: Bad_Name\ndescription: x\ntools: Read\n---\n\nbody\n")
            with self.assertRaises(SystemExit):
                run("droid", skill, tmp / "out")
            after = {p.name: p.read_bytes() for p in out.iterdir()}
            self.assertEqual(after, before)

    def test_apply_leaves_no_temp_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-aaa", "spec-bbb"])
            out = run("droid", skill, tmp / "out")
            self.assertEqual(sorted(p.name for p in out.iterdir()),
                             [LEDGER, "spec-aaa.md", "spec-bbb.md"])

    def test_rerun_output_is_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-aaa", "spec-bbb"])
            out = run("opencode", skill, tmp / "out")
            first = {p.name: p.read_bytes() for p in out.iterdir()}
            run("opencode", skill, tmp / "out")
            self.assertEqual(
                {p.name: p.read_bytes() for p in out.iterdir()}, first)


class OwnershipLedgerTests(unittest.TestCase):
    """Deployment ownership across the opencode/droid roots: a
    destination belongs to this generator only when its current hash
    sits in the destination's .spec-dev-kit-deployed ledger — a foreign
    file at a generated name, byte-different or byte-identical, is
    refused with nothing written, never clobbered or adopted."""

    def test_ledger_records_deployed_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-aaa", "spec-bbb"])
            out = run("opencode", skill, tmp / "out")
            entries = ledger_entries(out)
            self.assertEqual(sorted(entries), ["spec-aaa.md", "spec-bbb.md"])
            for name, sha in entries.items():
                self.assertEqual(
                    hashlib.sha256((out / name).read_bytes()).hexdigest(), sha)

    def test_unledgered_same_path_file_is_refused_and_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-aaa", "spec-bbb"])
            out = tmp / "out"
            out.mkdir()
            intruder = out / "spec-aaa.md"
            intruder.write_text("---\nname: spec-aaa\n---\nhand-made\n")
            rc, output = run_rc("opencode", skill, out)
            self.assertEqual(rc, 1)
            self.assertIn("REFUSE", output)
            self.assertIn("hand-made", intruder.read_text())  # never clobbered
            # planned before any write: the refusal leaves the whole
            # destination untouched, and no ledger claims anything
            self.assertFalse((out / "spec-bbb.md").exists())
            self.assertFalse((out / LEDGER).exists())

    def test_drifted_deployed_file_is_refused_and_ledger_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-aaa", "spec-bbb"])
            out = run("droid", skill, tmp / "out")
            ledger_before = (out / LEDGER).read_bytes()
            dest = out / "spec-aaa.md"
            dest.write_text(dest.read_text() + "\nhand-edited\n")
            rc, output = run_rc("droid", skill, out)
            self.assertEqual(rc, 1)
            self.assertIn("REFUSE", output)
            self.assertIn("hand-edited", dest.read_text())
            self.assertEqual((out / LEDGER).read_bytes(), ledger_before)

    def test_owned_update_is_applied_and_reledgered(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            skill = make_skill(tmp, ["spec-aaa"])
            out = run("droid", skill, tmp / "out")
            src = skill / "agents" / "spec-aaa.md"
            src.write_text(
                "---\nname: spec-aaa\ndescription: role spec-aaa\n"
                "tools: Read, Bash\n---\n\nbody v2\n")
            rc, output = run_rc("droid", skill, out)
            self.assertEqual(rc, 0, output)
            self.assertIn("body v2", (out / "spec-aaa.md").read_text())
            self.assertEqual(
                ledger_entries(out)["spec-aaa.md"],
                hashlib.sha256((out / "spec-aaa.md").read_bytes()).hexdigest())

    def test_shared_root_ledger_merges_other_skills_deployments(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            a = make_skill(tmp, ["spec-aaa"])
            agents_b = tmp / "sk2" / "agents"
            agents_b.mkdir(parents=True)
            (agents_b / "other-role.md").write_text(
                "---\nname: other-role\ndescription: role other\n"
                "tools: Read\n---\n\nbody other\n")
            b = tmp / "sk2"
            out = run("droid", a, tmp / "out")
            rc, output = run_rc("droid", b, out)
            self.assertEqual(rc, 0, output)
            self.assertIn("name: spec-aaa", (out / "spec-aaa.md").read_text())
            self.assertTrue((out / "other-role.md").is_file())
            self.assertEqual(sorted(ledger_entries(out)),
                             ["other-role.md", "spec-aaa.md"])
            # regenerating the first skill never prunes the second's entry
            run("droid", a, out)
            self.assertEqual(sorted(ledger_entries(out)),
                             ["other-role.md", "spec-aaa.md"])


if __name__ == "__main__":
    unittest.main()
