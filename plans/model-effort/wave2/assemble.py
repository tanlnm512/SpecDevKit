#!/usr/bin/env python3
"""
assemble.py - substitute the include markers in draft-report.body.md with the
generated pieces, writing draft-report.md. Re-run after merge.py.

Markers (each on its own line):
  <!-- INCLUDE: matrix.md#<skill> -->   the "## <skill>" section of matrix.md, heading demoted to ###
  <!-- INCLUDE: appendix-c.md -->       the whole of appendix-c.md without its top heading
Nothing else is touched, so the narrative stays hand-written and the tables stay
byte-identical to what merge.py produced.
"""
import pathlib
import re
import sys

W2 = pathlib.Path(__file__).resolve().parent


def section(text: str, name: str) -> str:
    """The '## <skill> (counts)' section of matrix.md, its heading turned into a
    plain status line (the report supplies the '### <skill>' heading itself)."""
    m = re.search(r"^## %s\b[^\n]*\n(.*?)(?=^## |\Z)" % re.escape(name), text, re.M | re.S)
    if not m:
        sys.exit("assemble: no section %r in matrix.md" % name)
    head = re.search(r"^## %s\b([^\n]*)$" % re.escape(name), text, re.M).group(1).strip()
    status = ("_" + head + "_\n") if head else ""
    return status + m.group(1).rstrip() + "\n"


def main() -> int:
    body = (W2 / "draft-report.body.md").read_text(encoding="utf-8")
    matrix = (W2 / "matrix.md").read_text(encoding="utf-8")
    appendix = (W2 / "appendix-c.md").read_text(encoding="utf-8")
    appendix = re.sub(r"^## 8\. Appendix C[^\n]*\n", "", appendix)
    body = re.sub(r"<!-- INCLUDE: matrix\.md#([a-z-]+) -->",
                  lambda m: section(matrix, m.group(1)), body)
    body = body.replace("<!-- INCLUDE: appendix-c.md -->", appendix.rstrip() + "\n")
    out = W2 / "draft-report.md"
    out.write_text(body, encoding="utf-8")
    left = re.findall(r"<!-- INCLUDE:[^>]*-->", body)
    print("wrote %s (%d lines); unresolved includes: %d" % (out, body.count("\n"), len(left)))
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
