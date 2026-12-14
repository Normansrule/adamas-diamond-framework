"""The talk as a web deck: paper/talk.tex converted to slide data for web/talk.html.

The Beamer source stays the only copy of the slides. This module reads it, fills every number macro from
paper.numbers() (the generator behind paper/numbers.tex), and attaches the speaker notes from docs/TALK_NOTES.md.
It handles the small LaTeX subset the talk uses; anything it does not know raises, so the deck cannot silently drift.

    python -m adamas.talk        prints the slide titles
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "paper" / "talk.tex"
NOTES = ROOT / "docs" / "TALK_NOTES.md"
IMG = ROOT / "docs" / "img"

MATH = {"times": "×", "rightarrow": "→", "div": "÷", "le": "≤", "Lambda": "Λ", "eta": "η"}   # whole command names only
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
WEB_DATE = "Every number on these slides is computed by the package when this site is built"   # the PDF's line names make talk
TEXT = [(r"\%", "%"), ("{,}", ","), (r"\,", "\u202f"), (r"\quad", " "), ("``", "“"), ("''", "”"), ("--", "–")]
DROP = (r"\small", r"\footnotesize", r"\scriptsize", r"\centering", r"\maketitle")


def _arg(s: str, i: int) -> tuple[str, int]:
    """The brace group starting at s[i] == '{', and the index after it."""
    if s[i] != "{":
        raise ValueError(f"expected '{{' at {s[i:i + 30]!r}")
    depth = 0
    for j in range(i, len(s)):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0:
            return s[i + 1:j], j + 1
    raise ValueError("unbalanced braces")


def _wrap(s: str, cmd: str, tag: str) -> str:
    """Replace every \\cmd{...} (nesting allowed) with <tag>...</tag>."""
    out, i = [], 0
    while (k := s.find(cmd + "{", i)) >= 0:
        body, end = _arg(s, k + len(cmd))
        out += [s[i:k], tag.format(_wrap(body, cmd, tag))]
        i = end
    return "".join(out + [s[i:]])


def _table(spec: str) -> str:
    rows = [r.strip() for r in re.sub(r"\\(top|mid|bottom)rule", "", spec).split(r"\\") if r.strip()]
    cells = [[c.strip() for c in r.split("&")] for r in rows]
    head = "".join(f"<th>{c}</th>" for c in cells[0])
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:])
    return f'<table class="tk-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def _figures() -> dict:
    from .site import gallery_items
    return {Path(i["src"]).name: i["caption"] or i["title"] for i in gallery_items()}


def convert(tex: str, N: dict, figs: dict | None = None) -> str:
    """LaTeX fragment of the talk → safe HTML. Raises on any command it does not handle."""
    figs = figs or {}
    s = tex.replace("&", "\x01")                                        # table separators survive escaping
    s = html.escape(s, quote=False).replace("\x01", "&")
    s = re.sub(r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", lambda m: "\x02" + m.group(1) + "\x03", s, flags=re.S)
    s = re.sub(r"\\([A-Z][A-Za-z]+)(\{\})?", lambda m: html.escape(N[m.group(1)]) if m.group(1) in N else m.group(0), s)
    s = s.replace(r"\$", "\x04")                                       # a dollar sign, not math
    s = re.sub(r"\$([^$]+)\$", lambda m: _math(m.group(1)), s)
    s = re.sub(r"\\textmu\s*", "µ", s)                                # LaTeX drops the space after a command word
    s = re.sub(r"(?<!\\)\\ ", " ", s)                                # an explicit interword space, not a row break
    for a, b in TEXT:
        s = s.replace(a, b)
    for d in DROP:
        s = s.replace(d, "")
    s = re.sub(r"\\vspace\{[^}]*\}", "", s)
    s = re.sub(r"\\includegraphics(\[[^\]]*\])?\{([^}]+)\}",
               lambda m: f'<figure class="tk-fig"><img src="img/{html.escape(m.group(2))}" alt="{html.escape(figs.get(m.group(2), "Figure " + m.group(2)))}" loading="lazy"></figure>', s)
    s = _wrap(s, r"\alert", '<em class="hl">{}</em>')
    s = _wrap(s, r"\textbf", "<b>{}</b>")
    s = _wrap(s, r"\texttt", "<code>{}</code>")
    s = re.sub(r"\\begin\{columns\}(\[[^\]]*\])?", '<div class="tk-cols">', s).replace(r"\end{columns}", "</div>")
    s = re.sub(r"\\begin\{column\}\{\.(\d+)\\textwidth\}", lambda m: f'<div class="tk-col" style="flex:0.{m.group(1)}">', s)
    s = s.replace(r"\end{column}", "</div>")
    s = s.replace(r"\begin{center}", '<div class="tk-center">').replace(r"\end{center}", "</div>")
    for env, tag in (("itemize", "ul"), ("enumerate", "ol")):
        s = s.replace(rf"\begin{{{env}}}", f'<{tag} class="tk-pts"><li-open>').replace(rf"\end{{{env}}}", f"</li></{tag}>")
    s = s.replace(r"\item", "</li><li>")
    s = re.sub(r"<li-open>\s*</li>", "", s).replace("<li-open>", "")
    s = re.sub(r"\x02(.*?)\x03", lambda m: _table(m.group(1)), s, flags=re.S)
    s = re.sub(r"\\\\(\[[^\]]*\])?", "<br>", s)
    s = re.sub(r"(?<!\w)\{([^{}<]*(?:<[^{}]*>[^{}<]*)*)\}", r"\1", s)     # bare grouping braces, e.g. {\scriptsize ...}
    s = re.sub(r"[ \t]*\n[ \t]*", " ", s).strip()
    s = re.sub(r"(<br>\s*)+(</div>)", r"\2", s)
    text = re.sub(r"<[^>]+>", "", s)                                   # file names in tags may hold underscores
    left = re.findall(LEFTOVER, text)
    if left:
        where = [text[max(0, m.start() - 30):m.end() + 30] for m in re.finditer(LEFTOVER, text)][:3]
        raise ValueError(f"talk.tex uses LaTeX the web deck does not convert: {sorted(set(left))} near {where}")
    return s.replace("\x04", "$")


LEFTOVER = r"\\.|[{}$^_]"     # any backslash command or escape, brace, dollar, superscript or subscript mark


def _math(m: str) -> str:
    m = re.sub(r"\\(" + "|".join(MATH) + r")(?![A-Za-z])", lambda k: MATH[k.group(1)], m.strip())
    m = m.replace("^\\circ", "°")
    m = re.sub(r"\^\{?(\d+)\}?", lambda k: k.group(1).translate(SUP), m)
    m = re.sub(r"\s*=\s*", " = ", m)
    return m.replace(" ", "\u202f").replace("\u202f=\u202f", " = ").strip("\u202f")


def notes(path: Path = NOTES) -> list[dict]:
    """Speaker notes per slide, from the table in docs/TALK_NOTES.md (prose; numbers there are rounded)."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0].isdigit():
            say, ask = (_md(c) for c in cells[2:])
            rows.append({"n": int(cells[0]), "slide": cells[1], "say": say, "ask": ask})
    return rows


def _md(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def _field(tex: str, name: str, N: dict) -> str:
    m = re.search(rf"\\{name}\{{", tex)
    return convert(_arg(tex, m.end() - 1)[0], N) if m else ""


def deck(N: dict | None = None, tex_path: Path = TEX) -> dict:
    """Title page plus one entry per frame, with notes. N defaults to paper.numbers()."""
    if N is None:
        from . import paper
        N = paper.numbers()
    tex = tex_path.read_text(encoding="utf-8")
    figs = _figures()
    title = {k: _field(tex, k, N) for k in ("title", "subtitle", "author", "institute", "date")}
    title["date"] = WEB_DATE
    frames = []
    for m in re.finditer(r"\\begin\{frame\}", tex):
        t, end = _arg(tex, m.end())
        body = tex[end:tex.index(r"\end{frame}", end)]
        frames.append({"title": convert(t, N), "html": convert(body, N, figs),
                       "figures": re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body)})
    slides = [{"kind": "title", "title": title["title"], "html": "", "figures": [], **{k: title[k] for k in ("subtitle", "author", "institute", "date")}}]
    slides += [{"kind": "frame", **f} for f in frames]
    nts = notes()
    for i, s in enumerate(slides):
        s["n"] = i + 1
        s["notes"] = next((x for x in nts if x["n"] == i + 1), None)
    return {"slides": slides, "source": "paper/talk.tex", "pdf": "paper/talk.pdf", "notes_source": "docs/TALK_NOTES.md"}


if __name__ == "__main__":
    for s in deck()["slides"]:
        print(s["n"], re.sub("<[^>]+>", "", s["title"]))
