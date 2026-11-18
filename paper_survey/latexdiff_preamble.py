"""Mark changes in MDPI front matter that sits in the LaTeX preamble.

latexdiff never marks the preamble, but the MDPI template puts \\abstract{...} and
\\keyword{...} there. Used by `./build.sh diff` in two steps:

  python3 latexdiff_preamble.py extract OLD_MAIN NEW_MAIN OUTDIR
      writes OUTDIR/<cmd>_old.tex and OUTDIR/<cmd>_new.tex (minimal documents
      holding just that command's text), and copies OLD_MAIN / NEW_MAIN to
      main_ph.tex next to each, with every such argument replaced by the same
      placeholder -- so the main latexdiff run (on the main_ph.tex files) sees no
      preamble change there. Prints the commands handled.
  (build.sh runs latexdiff on each pair -> OUTDIR/<cmd>_diff.tex)
  python3 latexdiff_preamble.py splice DIFF_MAIN OUTDIR
      replaces each placeholder in DIFF_MAIN (main_highlighted.tex) with the
      marked-up body of OUTDIR/<cmd>_diff.tex
"""
import re
import sys
from pathlib import Path

CMDS = ["abstract", "keyword"]
WRAP = "\\documentclass{article}\n\\begin{document}\n%s\n\\end{document}\n"


def arg_span(text, cmd):
    """(start, end) of the brace-balanced argument of the first \\cmd{...}."""
    m = re.search(r"\\%s\{" % cmd, text)
    if not m:
        return None
    i = depth = m.end() - 1
    depth = 0
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return m.end(), i
        i += 1
    raise ValueError(f"unbalanced braces in \\{cmd}")


PH = "LATEXDIFFPLACEHOLDER%s"


def extract(old_main, new_main, outdir):
    old, new = Path(old_main).read_text(), Path(new_main).read_text()
    out = Path(outdir)
    for cmd in CMDS:
        so, sn = arg_span(old, cmd), arg_span(new, cmd)
        if not so or not sn:
            continue
        (out / f"{cmd}_old.tex").write_text(WRAP % old[so[0]:so[1]])
        (out / f"{cmd}_new.tex").write_text(WRAP % new[sn[0]:sn[1]])
        old = old[:so[0]] + PH % cmd + old[so[1]:]
        new = new[:sn[0]] + PH % cmd + new[sn[1]:]
        print(cmd)
    Path(old_main).with_name("main_ph.tex").write_text(old)
    Path(new_main).with_name("main_ph.tex").write_text(new)


def splice(diff_main, outdir):
    p = Path(diff_main)
    text = p.read_text()
    for cmd in CMDS:
        f = Path(outdir) / f"{cmd}_diff.tex"
        if not f.exists():
            continue
        d = f.read_text()
        body = d[d.index("\\begin{document}") + len("\\begin{document}"):d.rindex("\\end{document}")].strip()
        text = text.replace(PH % cmd, body)
    p.write_text(text)


if __name__ == "__main__":
    {"extract": lambda: extract(*sys.argv[2:5]), "splice": lambda: splice(*sys.argv[2:4])}[sys.argv[1]]()
