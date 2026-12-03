#!/usr/bin/env python3
"""
check_templates.py: static consistency check for every template in templates/
and every carousel built in carousels/.

For each templates/NN-slug/ it verifies:
  - template.json has the required keys and its number and id match the folder
  - every font is declared in fonts/fonts.css
  - the preview image exists
  - sample.html has one <section class="slide ..."> per sequence entry, and each
    one carries the listed pattern (data-pattern + its p-* class) and mode
  - modes alternate when modes_alternate is true
  - (warning only) no two adjacent slides share a pattern

For each carousels/<slug>/index.html it verifies:
  - the tokens.css link points at an existing template (or a custom system)
  - 5 to 10 slides, every slide has a known pattern (data-pattern + p-* class)
  - no two adjacent slides share a pattern or a mode (hard variety rules)
  - every <img> is a local file that exists (no hotlinking), and each one is
    logged in provenance.log
  - once rendered, exactly one slide_NN.jpg per slide

For each examples/photo-layouts/*.html (the photo layout demo) it verifies the
template link and that every image is a local file that exists.

Exit 1 on any problem. Pass --render-cmd to print the matching render commands
(one per line) for CI, carousels included, so they go through the same
render and design gates as the templates.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["number", "id", "name", "vibe", "fonts", "size", "sequence", "preview"]
PATTERN_CLASS = {
    "cover-big-type": "p-cover-bt", "cover-split": "p-cover-split",
    "kicker-statement": "p-statement", "stat-band": "p-stats",
    "concept-number": "p-concept", "quote": "p-quote", "two-cards": "p-cards",
    "image-hero": "p-imghero", "process-steps": "p-process",
    "myth-fact": "p-mythfact", "big-number": "p-bignumber",
    "takeaway": "p-takeaway", "cover-poster": "p-poster", "cover-hook": "p-hook",
    "cover-label": "p-label", "cover-object": "p-objcover",
    "pointer": "p-pointer", "showcase": "p-showcase", "note": "p-note",
    "cover-news": "p-news",
}
SECTION_TAG = re.compile(r'<section\b[^>]*>')
CLASS_ATTR = re.compile(r'\sclass="([^"]*)"')
DATA_PATTERN = re.compile(r'\sdata-pattern="([^"]+)"')


def slide_sections(html: str) -> list:
    out = []
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    for tag in SECTION_TAG.findall(html):
        m = CLASS_ATTR.search(tag)
        classes = m.group(1).split() if m else []
        if "slide" in classes:
            out.append((classes, tag))
    return out


def check(tdir: Path, fonts_declared: set) -> list:
    errs = []
    try:
        t = json.loads((tdir / "template.json").read_text())
    except Exception as e:
        return [f"template.json unreadable: {e}"]
    missing = [k for k in REQUIRED if k not in t]
    if missing:
        return [f"template.json missing keys: {missing}"]

    if t["id"] != tdir.name:
        errs.append(f"id {t['id']!r} does not match folder")
    if not re.match(rf"^{t['number']:02d}[A-Za-z]?-", tdir.name):
        errs.append(f"number {t['number']} does not match folder")
    for f in t["fonts"]:
        if f not in fonts_declared:
            errs.append(f"font {f!r} not declared in fonts/fonts.css")
    if "body_max_words" in t and not (isinstance(t["body_max_words"], int) and 24 < t["body_max_words"] <= 80):
        errs.append("body_max_words must be a whole number from 25 to 80")
    if not (ROOT / t["preview"]).exists():
        errs.append(f"preview {t['preview']} not found")

    html = (tdir / "sample.html").read_text()
    sections = slide_sections(html)
    seq = t["sequence"]
    if len(sections) != len(seq):
        errs.append(f"sample.html has {len(sections)} slides, sequence has {len(seq)}")
    for s, (classes, tag) in zip(seq, sections):
        n, pat, mode = s["slide"], s["pattern"], s["mode"]
        dp = DATA_PATTERN.search(tag)
        if not dp or dp.group(1) != pat:
            errs.append(f"slide {n}: data-pattern {dp.group(1) if dp else None!r}, expected {pat!r}")
        want = PATTERN_CLASS.get(pat)
        if want is None:
            errs.append(f"slide {n}: unknown pattern {pat!r}")
        elif want not in classes:
            errs.append(f"slide {n}: class {want!r} missing for {pat!r}")
        extra = [c for c in classes if c in PATTERN_CLASS.values() and c != want]
        if extra:
            errs.append(f"slide {n}: extra pattern classes {extra}")
        if mode not in ("light", "dark"):
            errs.append(f"slide {n}: unknown mode {mode!r}")
        elif (mode == "dark") != ("mode-dark" in classes):
            errs.append(f"slide {n}: mode {mode!r} does not match markup")
    if t.get("modes_alternate"):
        modes = [s["mode"] for s in seq]
        for i in range(1, len(modes)):
            if modes[i] == modes[i - 1]:
                errs.append(f"slides {i} and {i + 1} share mode {modes[i]!r}")
    return errs


def warnings(tdir: Path) -> list:
    seq = json.loads((tdir / "template.json").read_text())["sequence"]
    pats = [s["pattern"] for s in seq]
    return [f"slides {i} and {i + 1} share pattern {pats[i]!r}"
            for i in range(1, len(pats)) if pats[i] == pats[i - 1]]


LINK_HREF = re.compile(r'<link\b[^>]*\bhref="([^"]+)"', re.I)
IMG_SRC = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"', re.I)
FONT_VAR = re.compile(r'--font-(?:display|body):\s*"([^"]+)"')


def carousel_source(cdir: Path, page: str = "index.html"):
    """Return (template dict or None, fonts list) for a carousel (or another page in cdir)."""
    html = (cdir / page).read_text()
    t, fonts = None, []
    for href in LINK_HREF.findall(html):
        if href.startswith(("http:", "https:", "//")):
            continue
        css = (cdir / href).resolve()
        m = re.search(r"templates/([^/]+)/tokens\.css$", css.as_posix())
        if m and (ROOT / "templates" / m.group(1) / "template.json").exists():
            t = json.loads((ROOT / "templates" / m.group(1) / "template.json").read_text())
        if css.exists() and css.suffix == ".css":
            for f in FONT_VAR.findall(css.read_text()):
                if f not in fonts:
                    fonts.append(f)
    if t:
        fonts = t["fonts"]
    return t, fonts


def check_carousel(cdir: Path) -> list:
    errs = []
    page = cdir / "index.html"
    if not page.exists():
        return ["index.html missing"]
    html = page.read_text()
    for href in LINK_HREF.findall(html):
        if href.endswith(".css") and not href.startswith(("http:", "https:", "//")) and not (cdir / href).exists():
            errs.append(f"stylesheet {href} not found")
    t, fonts = carousel_source(cdir)
    if not re.search(r'href="[^"]*(templates/[^"/]+|design-systems/[^"/]+)/(tokens|system)\.css"', html):
        errs.append("no template tokens.css or design-systems system.css linked")
    if not fonts:
        errs.append("no fonts found in the linked tokens (render needs --check-fonts)")

    sections = slide_sections(html)
    if not 5 <= len(sections) <= 10:
        errs.append(f"{len(sections)} slides (allowed 5 to 10)")
    pats, modes = [], []
    for n, (classes, tag) in enumerate(sections, 1):
        dp = DATA_PATTERN.search(tag)
        pat = dp.group(1) if dp else None
        if pat not in PATTERN_CLASS:
            errs.append(f"slide {n}: unknown or missing data-pattern {pat!r}")
        elif PATTERN_CLASS[pat] not in classes:
            errs.append(f"slide {n}: class {PATTERN_CLASS[pat]!r} missing for {pat!r}")
        pats.append(pat)
        modes.append("dark" if "mode-dark" in classes else "light")
    for i in range(1, len(sections)):
        if pats[i] and pats[i] == pats[i - 1]:
            errs.append(f"slides {i} and {i + 1} share pattern {pats[i]!r}")
        if modes[i] == modes[i - 1]:
            errs.append(f"slides {i} and {i + 1} share mode {modes[i]!r}")

    body = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    srcs = sorted(set(IMG_SRC.findall(body)))
    prov = cdir / "provenance.log"
    logged = prov.read_text() if prov.exists() else ""
    for src in srcs:
        if src.startswith(("http:", "https:", "//")):
            errs.append(f"image {src} is hotlinked; copy it into images/")
            continue
        if src.startswith("data:"):
            continue
        if not (cdir / src).exists():
            errs.append(f"image {src} not found")
        local = (cdir / src).resolve()
        if cdir.resolve() in local.parents and Path(src).name not in logged:
            errs.append(f"image {src} not logged in provenance.log")

    jpgs = sorted(cdir.glob("slide_*.jpg"))
    if jpgs and len(jpgs) != len(sections):
        errs.append(f"{len(jpgs)} slide_NN.jpg files for {len(sections)} slides; re-render")
    return errs


def example_pages() -> list:
    """Demo pages in examples/photo-layouts/ (source of assets/photo-layouts.jpg)."""
    base = ROOT / "examples" / "photo-layouts"
    return sorted(base.glob("*.html")) if base.is_dir() else []


def check_example(page: Path) -> list:
    errs = []
    t, _ = carousel_source(page.parent, page.name)
    if not t:
        errs.append("no link to a templates/NN-slug/tokens.css")
    html = re.sub(r"<!--.*?-->", "", page.read_text(), flags=re.S)
    if not slide_sections(html):
        errs.append("no slides")
    for src in IMG_SRC.findall(html):
        if src.startswith(("http:", "https:", "//", "data:")):
            errs.append(f"hotlinked image {src}")
        elif not (page.parent / src).resolve().exists():
            errs.append(f"missing image {src}")
    return errs


def carousel_dirs() -> list:
    base = ROOT / "carousels"
    return sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--render-cmd", action="store_true",
                    help="print one render command per template instead of a report")
    args = ap.parse_args()

    fonts_declared = set(re.findall(r'font-family:\s*"([^"]+)"',
                                    (ROOT / "fonts/fonts.css").read_text()))
    tdirs = sorted(p for p in (ROOT / "templates").iterdir() if p.is_dir())
    if args.render_cmd:
        for d in tdirs:
            t = json.loads((d / "template.json").read_text())
            print(f'python3 scripts/render_carousel.py --html templates/{d.name}/sample.html '
                  f'--out out/{d.name} --width {t["size"]["width"]} --height {t["size"]["height"]} '
                  f'--slides {len(t["sequence"])} --check-fonts "{",".join(t["fonts"])}"'
                  + (f' --body-max-words {t["body_max_words"]}' if "body_max_words" in t else ""))
        for page in example_pages():
            t, fonts = carousel_source(page.parent, page.name)
            n = len(slide_sections(page.read_text()))
            rel = page.relative_to(ROOT).as_posix()
            print(f'python3 scripts/render_carousel.py --html {rel} '
                  f'--out out/examples/{page.stem} --width 1080 --height 1440 '
                  f'--slides {n} --check-fonts "{",".join(fonts)}"')
        for c in carousel_dirs():
            if not (c / "index.html").exists():
                continue
            t, fonts = carousel_source(c)
            size = t["size"] if t else {"width": 1080, "height": 1440}
            n = len(slide_sections((c / "index.html").read_text()))
            print(f'python3 scripts/render_carousel.py --html carousels/{c.name}/index.html '
                  f'--out out/carousels/{c.name} --width {size["width"]} --height {size["height"]} '
                  f'--slides {n} --check-fonts "{",".join(fonts)}"'
                  + (f' --body-max-words {t["body_max_words"]}' if t and "body_max_words" in t else ""))
        return 0

    failed = False
    for d in tdirs:
        errs = check(d, fonts_declared)
        print(f"{d.name}: {'OK' if not errs else 'FAILED'}")
        for e in errs:
            print(f"  {e}")
        if not errs:
            for w in warnings(d):
                print(f"  warning: {w}")
        failed |= bool(errs)
    for page in example_pages():
        errs = check_example(page)
        rel = page.relative_to(ROOT).as_posix()
        print(f"{rel}: {'OK' if not errs else 'FAILED'}")
        for e in errs:
            print(f"  {e}")
        failed |= bool(errs)
    for c in carousel_dirs():
        errs = check_carousel(c)
        print(f"carousels/{c.name}: {'OK' if not errs else 'FAILED'}")
        for e in errs:
            print(f"  {e}")
        failed |= bool(errs)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
