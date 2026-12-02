"""The brief grammar: one allow-list, read by every generator and the
grader.

A kit brief (skills/<name>/agents/*.md) states its model step and its
reasoning effort in three frontmatter keys, and nowhere else:

  model:       inherit | sonnet
  model-step:  step-up        (valid only beside `model: inherit`)
  effort:      low | medium | high

The lists are exact and case-sensitive: `Sonnet`, `"sonnet"`, `xhigh`
and `inherit+1` are outside the grammar. The kit names no model id — a
step is relative to the brief's own model — so a value the kit cannot
read is a brief defect to refuse, never a tier to guess at. An empty
value reads as no line.

One module, so no two readers can disagree on what a brief asks for:

  tools/omp-defs.py    renders the step and the effort into omp's own
                       vocabulary (`@smol`, `@slow`, thinking-level)
  tools/agent-defs.py  refuses what it cannot render; a droid, opencode
                       or kilo def carries neither line
  tools/grade.py       reports an off-grammar token as an A3 penalty —
                       the byte-copy targets (Claude Code, the committed
                       agy personas) have no generator to refuse

The generators keep their parse() total (it runs when the test modules
import) and gate in their staging loop, before the first write:
check() exits non-zero naming the file and the token, which sync.sh's
preflight turns into "PREFLIGHT FAILED — nothing was written".

Skill scripts do not import this module (skills ship alone): each reads
frontmatter with its own reader. Stdlib only.
"""
import re
import sys
from collections import namedtuple

KEYS = ("model", "model-step", "effort")

MODELS = ("inherit", "sonnet")
MODEL_STEPS = ("step-up",)
EFFORTS = ("low", "medium", "high")

# The ladder a request lands on, weakest first: `sonnet` is the economy
# step, `model-step: step-up` the step above the brief's own model, and
# everything else standard.
STEPS = ("economy", "standard", "step-up")

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)

# key is the frontmatter key the token sat under, token the value as
# written (stripped), why the rule it breaks.
Problem = namedtuple("Problem", "key token why")


def problems(fields: dict) -> list:
    """Every off-grammar value as a Problem, in KEYS order — empty when
    the brief is within the grammar."""
    found = []
    model, step, effort = (fields.get(k) for k in KEYS)
    if model and model not in MODELS:
        found.append(Problem("model", model,
                             "model takes `inherit` or `sonnet`"))
    if step and step not in MODEL_STEPS:
        found.append(Problem("model-step", step,
                             "model-step takes `step-up`"))
    elif step and model not in (None, "", "inherit"):
        # A relative step on an absolute tier is ambiguous — refused.
        # No model line reads as `inherit`, as the engine reads it.
        found.append(Problem(
            "model-step", step,
            f"valid only beside `model: inherit`, not `model: {model}`"))
    if effort and effort not in EFFORTS:
        found.append(Problem("effort", effort,
                             "effort takes `low`, `medium` or `high`"))
    return found


def validate(fields: dict, path) -> list:
    """problems() as strings, each naming the file and the token."""
    return [f"{path}: `{p.key}: {p.token}` — {p.why}"
            for p in problems(fields)]


def check(fields: dict, path) -> None:
    """The generators' gate: exit 1 naming the file and every offending
    token when a brief is off the grammar; return when it is within."""
    found = validate(fields, path)
    if found:
        sys.exit("\n".join(found))


def step_of(fields: dict) -> str:
    """The step a brief asks for: `step-up` when it carries the marker,
    `economy` when it names `sonnet`, else `standard` — `inherit`, or no
    model line, which reads as `inherit`."""
    if fields.get("model-step"):
        return "step-up"
    return "economy" if fields.get("model") == "sonnet" else "standard"


def effort_of(fields: dict):
    """The reasoning effort a brief asks for — `low`, `medium` or
    `high`; None when the brief claims none or the token is off the
    list."""
    effort = fields.get("effort")
    return effort if effort in EFFORTS else None


def read(text: str) -> dict:
    """{KEYS -> value} from a brief's text, read the way the generators'
    parse() reads a frontmatter block (top-level keys only, values
    stripped); {} when there is no frontmatter. For a reader that must
    not exit on a malformed brief — the generators keep their own
    parse()."""
    m = FM.match(text)
    if not m:
        return {}
    fields = {}
    for line in m.group(1).splitlines():
        if line and line[0] not in (" ", "\t"):
            key, _, val = line.partition(":")
            if key in KEYS:
                fields[key] = val.strip()
    return fields
