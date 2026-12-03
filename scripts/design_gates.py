#!/usr/bin/env python3
"""
design_gates.py: design-rule gates run by render_carousel.py on every slide.

They turn the rules in SKILL.md ("Copy standards" and "Layout fundamentals")
into checks on the rendered page, so a carousel that breaks them fails the
render instead of relying on an eyeball review.

Per slide:
  contrast   text vs the pixels behind it: 4.5:1, or 3:1 for large display
             text (72px+, or 56px+ bold, i.e. WCAG "large" at phone scale).
             Measured on a screenshot with the glyphs hidden, so gradients,
             photos and decor behind the text count.
  safe-zone  content text stays inside the .inner box (78px top/bottom,
             82px left/right). Chrome (topbar, footer, *-head, *-foot, meta
             rows, [data-chrome]) may sit closer, but no closer than 34px.
  collision  text of two different blocks may not overlap, and an
             absolutely positioned element that paints (decor, photo, badge,
             sticker) may not sit on top of text it does not contain.
  hierarchy  the headline (first h1/h2) is the largest text on the slide.
             Pure numbers and symbols ("01", "72%", a quote mark) are exempt,
             because big-number style patterns are built on them.
  copy       headline under 8 words, body copy under 25 words (a template
             built on paragraphs may raise it with "body_max_words" in its
             template.json, passed as --body-max-words), no em dash,
             none of the banned AI-slop phrases or Indonesian clichés
             (BANNED_ID), no "not just X, but Y" or "bukan hanya X,
             tetapi juga Y".
  photo      a raster photo shown large (540px+ on a side) has a shortest
             natural side of 900px or more, and text over a photo sits on a
             calm scrim (low luminance spread behind the text).
  color      60/30/10: the base color should cover 45%+ of the slide and base
             plus secondary 70%+ (a warning); under 30% base or over 40% for
             everything else fails. Slides that are mostly photo skip it.
Per carousel:
  fonts      at most two font families carry visible text.

Text inside .peek, [data-bleed] or [aria-hidden="true"] is decorative and
skipped by the contrast, safe-zone, hierarchy and copy gates. Use
aria-hidden only for text that carries no meaning (texture, ornaments).
"""
import io
import re

from PIL import Image, ImageFilter

MIN_CONTRAST = 4.5
MIN_CONTRAST_LARGE = 3.0
SAFE_X, SAFE_Y, CHROME_EDGE = 82, 78, 34
HEADLINE_MAX_WORDS = 7          # "under 8 words"
BODY_MAX_WORDS = 24             # "under 25 words per slide"
PHOTO_LARGE_PX = 540
PHOTO_MIN_SIDE = 900
SCRIM_MAX_SPREAD = 0.16         # stdev of relative luminance behind text on a photo
COLOR_BASE_MIN = 0.45           # below these: warning (gradients and skins blur the measure)
COLOR_BASE_SECOND_MIN = 0.70
COLOR_FAIL_BASE = 0.30          # below these: gate failure
COLOR_FAIL_REST = 0.40
BANNED = [
    "delve", "unlock", "elevate", "tapestry", "game-changer", "game changer",
    "in today's fast-paced world", "fast-paced world", "utilize", "leverage",
    "seamless", "revolutionize", "supercharge",
]
NOT_JUST = re.compile(r"\bnot (just|only|merely) [^.?!]{1,60}?,? but\b", re.I)
# Indonesian template-copy clichés (see design-system/COPY.md, "Local clichés").
BANNED_ID = [
    "yuk", "simak", "tahukah kamu", "tahukah anda", "perlu diketahui", "mari kita",
    "wajib tahu", "wajib banget", "dijamin", "kunci sukses", "rahasia sukses",
    "ini rahasianya", "rahasia di balik", "di era digital", "di era modern",
    "di zaman sekarang", "di zaman serba", "tidak dapat dipungkiri",
    "tak dapat dipungkiri", "tidak bisa dipungkiri",
]
BUKAN_HANYA = re.compile(
    r"\b(bukan|tidak|tak|nggak|gak) (hanya|cuma|sekadar|saja) [^.?!]{1,60}?,? "
    r"(tetapi|tapi|namun|melainkan)( juga)?\b", re.I)

# Hides glyphs while keeping every box, background and decor, so the screenshot
# shows exactly what sits behind the text.
HIDE_TEXT_CSS = """
.slide, .slide *, .slide *::before, .slide *::after {
  -webkit-text-fill-color: transparent !important; text-shadow: none !important;
  -webkit-text-stroke-color: transparent !important; text-decoration-color: transparent !important;
}
.slide [data-gate-clip-text] { background: none !important; }
"""

COLLECT_JS = r"""
(i) => {
  const slides = [...document.querySelectorAll('.slide')];
  const s = slides[i];
  s.scrollIntoView({block: 'start'});
  const sb = s.getBoundingClientRect();
  const rel = r => ({x: r.left - sb.left, y: r.top - sb.top, w: r.width, h: r.height});
  const CHROME = '.topbar,.footer,[class*="-head"],[class*="-foot"],[class*="-meta"],.label-url,.note-tab,[data-chrome]';
  const DECOR = '.peek,[data-bleed],[aria-hidden="true"]';
  const ids = new Map();
  const idOf = el => { if (!ids.has(el)) ids.set(el, ids.size); return ids.get(el); };
  const desc = el => el.tagName.toLowerCase() +
    (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).join('.') : '');
  const visible = el => {
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
    }
    return true;
  };
  const opacity = el => { let o = 1; for (let e = el; e && e !== document.body; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity); return o; };
  const rgba = c => { const m = (c || '').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(parseFloat); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };

  // ---- text runs ----
  const texts = [];
  const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const n = w.currentNode;
    if (!n.textContent.trim()) continue;
    const el = n.parentElement;
    if (!visible(el)) continue;
    const cs = getComputedStyle(el);
    const r = document.createRange(); r.selectNodeContents(n);
    const rects = [...r.getClientRects()].filter(q => q.width > 0.5 && q.height > 0.5).map(rel);
    if (!rects.length) continue;
    let blk = el;
    while (blk !== s && getComputedStyle(blk).display.startsWith('inline')) blk = blk.parentElement;
    let clip = null;
    for (let e = el; e && e !== s; e = e.parentElement) {
      const c = getComputedStyle(e);
      if (c.backgroundClip === 'text' || c.webkitBackgroundClip === 'text') { clip = e; break; }
    }
    if (clip) clip.setAttribute('data-gate-clip-text', '');
    const head = el.closest('h1,h2');
    // safe box: the content box of the .inner that holds the text (78/82px in
    // system.css; a template may set its own inset), else the default inset.
    const inner = el.closest('.inner');
    let safe = {x: 82, y: 78, w: sb.width - 164, h: sb.height - 156};
    if (inner && s.contains(inner)) {
      const ir = rel(inner.getBoundingClientRect()), ic = getComputedStyle(inner);
      const pl = parseFloat(ic.paddingLeft), pr = parseFloat(ic.paddingRight);
      const pt = parseFloat(ic.paddingTop), pb = parseFloat(ic.paddingBottom);
      safe = {x: ir.x + pl, y: ir.y + pt, w: ir.w - pl - pr, h: ir.h - pt - pb};
    }
    texts.push({safe, 
      el: idOf(el), block: idOf(blk), desc: desc(el), text: n.textContent.replace(/\s+/g, ' ').trim(), rects,
      size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight) || 400,
      family: cs.fontFamily.split(',')[0].trim().replace(/^["']|["']$/g, ''),
      color: rgba(cs.webkitTextFillColor) || rgba(cs.color), stroke: parseFloat(cs.webkitTextStrokeWidth) || 0,
      clip: !!clip, opacity: opacity(el), chrome: !!el.closest(CHROME), decor: !!el.closest(DECOR),
      head: head && s.contains(head) ? idOf(head) : null,
    });
  }

  // ---- headings, body copy ----
  const heads = [...s.querySelectorAll('h1,h2')].filter(visible);
  const headline = heads.length ? {el: idOf(heads[0]), text: heads[0].innerText.replace(/\s+/g, ' ').trim()} : null;
  const bodyEls = [...s.querySelectorAll('p,li,blockquote,figcaption,.desc,.sub,.dek,.quote')]
    .filter(e => visible(e) && !e.closest(CHROME) && !e.closest(DECOR) && !e.parentElement.closest('p,li,blockquote,figcaption,.desc,.sub,.dek,.quote'));
  const body = bodyEls.map(e => e.innerText.replace(/\s+/g, ' ').trim()).filter(Boolean);

  // ---- photos ----
  const photos = [...s.querySelectorAll('img')].filter(visible).map(img => {
    const src = img.currentSrc || img.src || '';
    const raster = !/\.svg(\?|#|$)/i.test(src) && !src.startsWith('data:image/svg');
    return {src: img.getAttribute('src'), raster, nw: img.naturalWidth, nh: img.naturalHeight,
            box: rel(img.getBoundingClientRect()), el: idOf(img)};
  }).filter(p => p.raster && p.box.w > 0 && p.box.h > 0);

  // ---- collisions: painted absolute elements on top of text ----
  const painted = el => {
    if (['IMG', 'svg', 'CANVAS', 'VIDEO', 'PICTURE'].includes(el.tagName)) return true;
    const cs = getComputedStyle(el);
    if (cs.backgroundImage !== 'none') return true;
    const bg = rgba(cs.backgroundColor); if (bg && bg[3] > 0.1) return true;
    for (const side of ['Top', 'Right', 'Bottom', 'Left']) {
      const bc = rgba(cs['border' + side + 'Color']);
      if (parseFloat(cs['border' + side + 'Width']) >= 2 && bc && bc[3] > 0.1) return true;
    }
    return false;
  };
  const area = sb.width * sb.height;
  const abs = [...s.querySelectorAll('*')].filter(e => {
    const p = getComputedStyle(e).position;
    if (p !== 'absolute' && p !== 'fixed') return false;
    if (!visible(e) || opacity(e) < 0.15) return false;
    const r = e.getBoundingClientRect();
    if (r.width < 6 || r.height < 6 || r.width * r.height > 0.5 * area) return false;
    return painted(e) || [...e.querySelectorAll('img,svg')].some(painted);
  });
  const byId = [...ids.keys()];
  const style = document.createElement('style');
  style.textContent = '.slide, .slide * { pointer-events: auto !important; }';
  document.head.appendChild(style);
  const collisions = [];
  const seen = new Set();
  for (const a of abs) {
    const ar = a.getBoundingClientRect();
    for (const t of texts) {
      const tel = byId[t.el];
      if (a.contains(tel) || tel.contains(a)) continue;
      const key = idOf(a) + ':' + t.block;
      if (seen.has(key)) continue;
      for (const q of t.rects) {
        const pad = q.h * 0.18;
        const x0 = Math.max(ar.left, q.x + sb.left), x1 = Math.min(ar.right, q.x + q.w + sb.left);
        const y0 = Math.max(ar.top, q.y + sb.top + pad), y1 = Math.min(ar.bottom, q.y + q.h + sb.top - pad);
        if (x1 - x0 < 4 || y1 - y0 < 4) continue;
        let onTop = false;
        for (const fx of [0.2, 0.5, 0.8]) for (const fy of [0.3, 0.7]) {
          const stack = document.elementsFromPoint(x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy);
          const ia = stack.findIndex(e => e === a || a.contains(e));
          const it = stack.findIndex(e => e === tel || e.contains(tel));
          if (ia >= 0 && (it < 0 || ia < it)) onTop = true;
        }
        if (onTop) {
          seen.add(key);
          if (!a.hasAttribute('data-gate-cand')) a.setAttribute('data-gate-cand', String(collisions.length));
          collisions.push({cand: a.getAttribute('data-gate-cand'), what: desc(a), text: t.text.slice(0, 28),
                           box: {x: x0 - sb.left, y: y0 - sb.top, w: x1 - x0, h: y1 - y0}});
          break;
        }
      }
    }
  }
  style.remove();
  return {w: sb.width, h: sb.height, texts, headline, body, photos, collisions};
}
"""


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


_LUT = [_lin(v) for v in range(256)]


def _lum(rgb):
    r, g, b = rgb[:3]
    return 0.2126 * _LUT[int(r)] + 0.7152 * _LUT[int(g)] + 0.0722 * _LUT[int(b)]


def _ratio(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _pixels(img, q, step=2):
    x0, y0 = max(0, int(q["x"])), max(0, int(q["y"]))
    x1, y1 = min(img.width, int(q["x"] + q["w"])), min(img.height, int(q["y"] + q["h"]))
    if x1 - x0 < 1 or y1 - y0 < 1:
        return []
    crop = img.crop((x0, y0, x1, y1))
    if step > 1 and crop.width > 4 and crop.height > 4:
        crop = crop.resize((max(1, crop.width // step), max(1, crop.height // step)), Image.NEAREST)
    return list(crop.getdata())


def _overlap(a, b):
    w = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    h = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return max(0, w) * max(0, h)


def _words(s):
    return [w for w in s.split() if re.search(r"\w", w)]


def _short(t):
    t = t["text"]
    return t if len(t) <= 28 else t[:27] + "…"


def _is_symbolic(text):
    return not re.search(r"[^\W\d_]", text)   # no letters at all: "01", "72%", "“"


def _is_ornament(text):
    return not re.search(r"\w", text)          # punctuation only: a quote mark, a bullet


def _is_stat(text):
    """Short display figures and labels: "01", "3s", "2h", "1st", "CAC", "Mon"."""
    t = text.strip()
    return _is_symbolic(t) or len(t) <= 3 or (len(t) <= 4 and re.search(r"\d", t))


async def collect(page, i, slide_el):
    """Screenshot the slide with glyphs hidden, then gather the DOM facts."""
    data = await page.evaluate(COLLECT_JS, i)
    tag = await page.add_style_tag(content=HIDE_TEXT_CSS)
    bg_png = await slide_el.screenshot(type="png")
    await tag.evaluate("t => t.remove()")
    await page.evaluate("document.querySelectorAll('[data-gate-clip-text]').forEach(e=>e.removeAttribute('data-gate-clip-text'))")
    data["bg"] = Image.open(io.BytesIO(bg_png)).convert("RGB")
    # A box can overlap text while its painted pixels do not (transparent PNG or
    # SVG art with empty corners). Keep a collision only when hiding the element
    # changes the pixels behind the text.
    real = []
    for c in data["collisions"]:
        tag = await page.add_style_tag(content=HIDE_TEXT_CSS +
                                       f'.slide [data-gate-cand="{c["cand"]}"]{{visibility:hidden !important}}')
        without = Image.open(io.BytesIO(await slide_el.screenshot(type="png"))).convert("RGB")
        await tag.evaluate("t => t.remove()")
        a, b = _pixels(data["bg"], c["box"], 1), _pixels(without, c["box"], 1)
        changed = sum(1 for p, q in zip(a, b) if sum(abs(p[k] - q[k]) for k in range(3)) > 24)
        if a and changed / len(a) > 0.03:
            real.append(f'{c["what"]} covers "{c["text"]}"')
    await page.evaluate("document.querySelectorAll('[data-gate-cand]').forEach(e=>e.removeAttribute('data-gate-cand'))")
    data["collisions"] = real
    data["bg"] = data["bg"].filter(ImageFilter.GaussianBlur(2))   # average out grain textures
    return data


def check_slide(d, shot_png, body_max=BODY_MAX_WORDS):
    """Return a list of (gate, message) for one slide. Gates starting with "warn:" do not fail."""
    out = []
    W, H = d["w"], d["h"]
    bg = d["bg"]
    texts = d["texts"]
    photos = d["photos"]

    # contrast + scrim
    by_el = {}
    for t in texts:
        if t["decor"] or t["clip"] or _is_ornament(t["text"]):
            continue
        col = t["color"]
        if not col or (col[3] * t["opacity"] < 0.05):
            continue   # outline-only or invisible text is decoration
        by_el.setdefault(t["el"], []).append(t)
    for runs in by_el.values():
        t0 = runs[0]
        col = t0["color"]
        alpha = col[3] * t0["opacity"]
        large = t0["size"] >= 72 or (t0["size"] >= 56 and t0["weight"] >= 700)
        need = MIN_CONTRAST_LARGE if large else MIN_CONTRAST
        px = [p for t in runs for q in t["rects"] for p in _pixels(bg, q)]
        if not px:
            continue
        ratios = []
        for p in px:
            fg = [col[k] * alpha + p[k] * (1 - alpha) for k in range(3)]
            ratios.append(_ratio(_lum(fg), _lum(p)))
        ratios.sort()
        worst = ratios[int(len(ratios) * 0.20)]   # 80% of the pixels behind the text must pass
        if worst < need * 0.98:   # 2% for anti-aliasing at the glyph-box edges
            out.append(("contrast", f'{t0["desc"]} "{_short(t0)}" {worst:.2f}:1 (needs {need}:1)'))
        on_photo = any(_overlap(q, ph["box"]) > 0.5 * q["w"] * q["h"] for t in runs for q in t["rects"] for ph in photos)
        if on_photo:
            lums = [_lum(p) for p in px]
            m = sum(lums) / len(lums)
            sd = (sum((v - m) ** 2 for v in lums) / len(lums)) ** 0.5
            if sd > SCRIM_MAX_SPREAD:
                out.append(("photo", f'{t0["desc"]} "{_short(t0)}" sits on a busy photo (spread {sd:.2f}); add a scrim or card'))

    # safe zone: content inside its .inner content box, chrome no closer than 34px,
    # and nothing at all closer than 34px to an edge.
    flagged = set()
    for t in texts:
        if t["decor"] or t["el"] in flagged:
            continue
        floor = {"x": CHROME_EDGE, "y": CHROME_EDGE, "w": W - 2 * CHROME_EDGE, "h": H - 2 * CHROME_EDGE}
        # chrome and giant display numerals (their side bearings overhang) only keep the floor
        loose = t["chrome"] or (_is_symbolic(t["text"]) and t["size"] >= 120)
        boxes = [floor] if loose else [floor, t["safe"]]
        for q in t["rects"]:
            pad = q["h"] * 0.15   # glyph boxes include line-gap padding; allow a little of it
            bad = next((b for b in boxes if
                        q["x"] < b["x"] - 2 or q["x"] + q["w"] > b["x"] + b["w"] + 2 or
                        q["y"] + pad < b["y"] - 2 or q["y"] + q["h"] - pad > b["y"] + b["h"] + 2), None)
            if bad:
                zone = "34px edge" if bad is floor else (
                    f'.inner ({bad["x"]:.0f}px left, {bad["y"]:.0f}px top, '
                    f'{W - bad["x"] - bad["w"]:.0f}px right, {H - bad["y"] - bad["h"]:.0f}px bottom)')
                out.append(("safe-zone", f'{t["desc"]} "{_short(t)}" outside the {zone} safe zone '
                            f'(x {q["x"]:.0f}-{q["x"] + q["w"]:.0f}, y {q["y"]:.0f}-{q["y"] + q["h"]:.0f})'))
                flagged.add(t["el"])
                break

    # collision: text vs text of different blocks
    hit = set()
    for a_i, a in enumerate(texts):
        for b in texts[a_i + 1:]:
            if a["block"] == b["block"] or (a["block"], b["block"]) in hit:
                continue
            if _is_ornament(a["text"]) or _is_ornament(b["text"]):
                continue   # a decorative quote mark may tuck behind its quote
            for qa in a["rects"]:
                for qb in b["rects"]:
                    sa = dict(qa, y=qa["y"] + qa["h"] * .18, h=qa["h"] * .64)
                    sb = dict(qb, y=qb["y"] + qb["h"] * .18, h=qb["h"] * .64)
                    ow = min(sa["x"] + sa["w"], sb["x"] + sb["w"]) - max(sa["x"], sb["x"])
                    oh = min(sa["y"] + sa["h"], sb["y"] + sb["h"]) - max(sa["y"], sb["y"])
                    if ow > 4 and oh > 4:
                        hit.add((a["block"], b["block"]))
                        out.append(("collision", f'"{_short(a)}" overlaps "{_short(b)}"'))
                        break
                if (a["block"], b["block"]) in hit:
                    break
    for c in d["collisions"]:
        out.append(("collision", c))

    # hierarchy
    hl = d["headline"]
    if hl:
        hsize = max((t["size"] for t in texts if t["head"] == hl["el"]), default=0)
        for t in texts:
            if t["decor"] or t["head"] == hl["el"] or _is_stat(t["text"]):
                continue
            if t["size"] > hsize + 0.5:
                out.append(("hierarchy", f'{t["desc"]} "{_short(t)}" is {t["size"]:.0f}px, larger than the headline ({hsize:.0f}px)'))
                break

    # copy
    if hl:
        n = len(_words(hl["text"]))
        if n > HEADLINE_MAX_WORDS:
            out.append(("copy", f'headline has {n} words (max {HEADLINE_MAX_WORDS}): "{hl["text"][:60]}"'))
    nb = sum(len(_words(b)) for b in d["body"])
    if nb > body_max:
        out.append(("copy", f"body copy has {nb} words (max {body_max})"))
    all_text = " ".join(t["text"] for t in texts)
    if "—" in all_text:
        frag = next(t["text"] for t in texts if "—" in t["text"])
        out.append(("copy", f'em dash in "{frag[:40]}"'))
    low = all_text.lower()
    for w in BANNED + BANNED_ID:
        if re.search(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", low):
            out.append(("copy", f'banned phrase "{w}"'))
    if NOT_JUST.search(all_text):
        out.append(("copy", 'uses a "not just X, but Y" construction'))
    if BUKAN_HANYA.search(all_text):
        out.append(("copy", 'uses a "bukan hanya X, tetapi juga Y" construction'))

    # photo resolution
    for ph in photos:
        b = ph["box"]
        if max(b["w"], b["h"]) >= PHOTO_LARGE_PX and min(ph["nw"], ph["nh"]) < PHOTO_MIN_SIDE:
            out.append(("photo", f'{ph["src"]} is {ph["nw"]}x{ph["nh"]}; large use needs a shortest side of {PHOTO_MIN_SIDE}px'))

    # 60/30/10 color balance
    photo_area = sum(min(p["box"]["w"], W) * min(p["box"]["h"], H) for p in photos)
    if photo_area < 0.25 * W * H:
        img = Image.open(io.BytesIO(shot_png)).convert("RGB").resize((108, 144), Image.BILINEAR)
        q = img.quantize(colors=8, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()[:24]
        counts = sorted(((c, idx) for c, idx in q.getcolors()), reverse=True)
        groups = []   # merge near-identical palette entries (anti-aliasing, texture)
        for c, idx in counts:
            rgb = pal[idx * 3: idx * 3 + 3]
            for g in groups:
                if sum(abs(rgb[k] - g[1][k]) for k in range(3)) < 48:
                    g[0] += c
                    break
            else:
                groups.append([c, rgb])
        total = sum(g[0] for g in groups)
        shares = sorted((g[0] / total for g in groups), reverse=True) + [0, 0]
        rest = 1 - shares[0] - shares[1]
        msg = (f"60/30/10 off: base {shares[0]:.0%}, secondary {shares[1]:.0%}, rest {rest:.0%} "
               f"(aim for base 45%+, base+secondary 70%+)")
        if shares[0] < COLOR_FAIL_BASE or rest > COLOR_FAIL_REST:
            out.append(("color", msg))
        elif shares[0] < COLOR_BASE_MIN or shares[0] + shares[1] < COLOR_BASE_SECOND_MIN:
            out.append(("warn:color", msg))
    return out


def check_fonts(all_texts):
    fams = {}
    for t in all_texts:
        if t["decor"]:
            continue
        fams.setdefault(t["family"], _short(t))
    if len(fams) > 2:
        return [("fonts", f"{len(fams)} font families carry text (max 2): " +
                 ", ".join(f'{f} ("{s}")' for f, s in fams.items()))]
    return []
