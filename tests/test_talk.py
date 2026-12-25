"""The web talk is converted from paper/talk.tex: same slides, every number from the package, no LaTeX left over."""
import re

import pytest

from adamas import paper, talk


@pytest.fixture(scope="module")
def N():
    return paper.numbers()


@pytest.fixture(scope="module")
def D(N):
    return talk.deck(N)


def test_one_web_slide_per_beamer_frame_plus_the_title(D):
    tex = talk.TEX.read_text(encoding="utf-8")
    frames = tex.count(r"\begin{frame}")
    assert len(D["slides"]) == frames + 1 == 12
    assert D["slides"][0]["kind"] == "title" and D["slides"][0]["title"] == "Diamond chips, from wafer to qubit"
    titles = [re.sub(r"\\\$", "$", t) for t in re.findall(r"\\begin\{frame\}\{([^}]*)\}", tex)]
    assert [s["title"] for s in D["slides"][1:]] == titles


def test_no_latex_survives_and_every_figure_exists(D):
    for s in D["slides"]:
        text = re.sub(r"<[^>]+>", " ", s["title"] + s["html"]).replace("US$", "US")   # a dollar amount, not math
        assert not re.search(talk.LEFTOVER, text), (s["n"], text[:200])
        for f in s["figures"]:
            assert (talk.IMG / f).exists(), f
            assert f'src="img/{f}"' in s["html"]


def test_numbers_come_from_the_package(N, D):
    tex = talk.TEX.read_text(encoding="utf-8")
    frames = [tex[m.end():tex.index(r"\end{frame}", m.end())] for m in re.finditer(r"\\begin\{frame\}", tex)]
    checked = 0
    for frame, slide in zip(frames, D["slides"][1:]):
        text = re.sub(r"<[^>]+>", " ", slide["html"] + " " + slide["title"])
        for k in set(re.findall(r"\\([A-Z][A-Za-z]+)", frame)) & set(N):
            assert re.search(rf"(?<![\d.]){re.escape(N[k])}(?![\d])", text), (slide["n"], k, N[k])   # on its own slide, as a whole number
            checked += 1
    assert checked > 30


def test_notes_cover_every_slide_in_order(D):
    assert [s["notes"]["n"] for s in D["slides"]] == list(range(1, 13))
    assert all(s["notes"]["say"] and s["notes"]["ask"] for s in D["slides"])
    words = lambda t: set(re.findall(r"[a-z][a-z-]+", re.sub(r"<[^>]+>", "", t).lower())) - {"the", "a", "is", "at", "all", "how", "you", "it", "an"}
    for s in D["slides"][1:]:                  # each notes row belongs to its slide: they share a content word
        assert words(s["notes"]["slide"]) & words(s["title"]), (s["n"], s["notes"]["slide"], s["title"])


def test_unknown_latex_fails_loudly(N):
    for bad in (r"\unknowncommand{y}", r"$\leq$", r"$x_1$"):
        with pytest.raises(ValueError, match="does not convert"):
            talk.convert(bad, N)
    assert talk.convert(r"1\,mm$^2$, 25\,\textmu s, \RSAYears\ years", N) == f"1\u202fmm², 25\u202fµs, {N['RSAYears']} years"
    assert talk.convert(r"\alert{\BFOMratio$\times$} \textbf{a} 1{,}000 US\$5 <b>", N) == \
        f'<em class="hl">{N["BFOMratio"]}×</em> <b>a</b> 1,000 US$5 &lt;b&gt;'


def test_the_offline_app_vendors_the_pinned_anime_js():
    from adamas import site
    urls = [u for u, *_ in site.VENDOR if "animejs@" in u]
    assert len(urls) == 1 and "animejs@4.5.0/" in urls[0]


def test_one_motion_layer_no_gsap_left():
    """Every page animates through motion.js (anime.js); the GreenSock library is gone from pages, package and vendor list."""
    import json
    from pathlib import Path
    from adamas import site
    web = Path(site.__file__).resolve().parents[1] / "web"
    files = [p for p in web.rglob("*") if p.suffix in (".html", ".js", ".mjs") and "node_modules" not in p.parts and "tests" not in p.parts]
    assert files and not [p.name for p in files if re.search(r"gsap|scrolltrigger|greensock", p.read_text(encoding="utf-8"), re.I)]
    assert "gsap" not in json.loads((web / "package.json").read_text())["devDependencies"]
    assert not [u for u, *_ in site.VENDOR if "gsap" in u]


def test_speaker_notes_numbers_come_from_the_package(N):
    """v0.66.0: each package number a note uses is printed exactly as paper.numbers() gives it, and every other
    number in the notes has a listed source; a typed number that drifts from the code fails here."""
    assert talk.check_notes(N) == []
    rows = talk.notes()
    assert {r["n"] for r in rows} == set(range(1, 13)) and all(k in N for ks in talk.NOTE_KEYS.values() for k in ks)
    bad = [dict(r, say=r["say"].replace(N["RSAYears"], "9.9")) if r["n"] == 10 else r for r in rows]
    assert any("RSAYears" in b for b in talk.check_notes(N, bad)) and any("9.9" in b for b in talk.check_notes(N, bad))
    new = [dict(r, ask=r["ask"] + " about 42 more") if r["n"] == 3 else r for r in rows]
    assert talk.check_notes(N, new) == ["slide 3: 42 has no source"]
