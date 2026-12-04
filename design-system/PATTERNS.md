# Pattern catalog

Twenty structural patterns. The first twelve are full slides in `patterns.html`; the newer eight (below) are demonstrated by templates 07 to 14
(`data-pattern` marks the name). Copy the `<section>` block into the working
carousel file. Never edit the structure per carousel. Only the copy, images,
and token values change.

Each pattern has a short CSS class on the `<section>`, next to `slide`. Templates and
`patterns.html` mark the name with `data-pattern`. `template.json` uses the name.

| Pattern name | Section class |
|---|---|
| cover-big-type | `p-cover-bt` |
| cover-split | `p-cover-split` |
| kicker-statement | `p-statement` |
| stat-band | `p-stats` |
| concept-number | `p-concept` |
| quote | `p-quote` |
| two-cards | `p-cards` |
| image-hero | `p-imghero` |
| process-steps | `p-process` |
| myth-fact | `p-mythfact` |
| big-number | `p-bignumber` |
| takeaway | `p-takeaway` |
| cover-poster | `p-poster` |
| cover-hook | `p-hook` |
| cover-label | `p-label` |
| cover-object | `p-objcover` |
| pointer | `p-pointer` |
| showcase | `p-showcase` |
| note | `p-note` |
| cover-news | `p-news` |

Example: `<section class="slide p-cards mode-dark" data-pattern="two-cards">`.

Patterns are structural, not topical. The sample psychology copy is placeholder.
Reuse any pattern for any niche.

## Covers (pick one per carousel)

### cover-big-type
Centered monumental headline, kicker, one-line promise, decorative ring and gold line.
Use when: the hook is a bold claim or a curiosity gap and no image is needed.

### cover-split
Image on one side, headline on the other, divided by a gradient edge.
Use when: a strong photo can carry half the cover.

## Openers

### kicker-statement
Kicker, accent rule, oversized editorial statement, one supporting paragraph.
Use when: opening with a strong opinion or reframing the topic.

## Body

### stat-band
Three statistics on a ruled band.
Use when: the slide's point is carried by numbers or research findings.

### concept-number
Oversized numeral plus a bordered explanation block.
Use when: one big idea deserves the whole slide.

### quote
Giant serif quote mark, large serif quote, source line.
Use when: a single memorable line is the message.

### two-cards
Two dark cards side by side, each with a label, headline, and line.
Use when: comparing two options, or pairing do and don't.

### image-hero
16:10 image frame with scrim and caption. Swap the `empty` class for a real
`<img>` when a verified image is placed.
Use when: a photo carries the slide's meaning.

### process-steps
Numbered rows with titles, one-liners, and right-side tags.
Use when: the content is a sequence, routine, or how-to.

### myth-fact
Two-column bordered grid: myth on the left, fact on the right.
Use when: correcting a misconception.

### big-number
One giant outlined figure plus a short headline and line.
Use when: a single jaw-dropping number makes the point alone.

## Closers (pick one per carousel)

### takeaway
Dot list of takeaways plus a centered CTA line.
Use when: closing with a recap and an action.

## Photo slot (any body pattern)

Not a pattern but an add-on. Drop `<figure class="photo"><img src="images/x.jpg" alt=""></figure>`
at the end of a slide's `.content` to add a picture under the copy.

- `.photo` is 16:10, `.photo.wide` is 5:2, `.photo.band` is 3:1. Use the flatter ones
  on dense slides (`myth-fact`, `big-number`, `two-cards`).
- `style="--focus:50% 40%"` sets which part of the photo survives the crop.
- A `<figcaption>` gets a scrim automatically and stays legible on any photo.
- Radius, border, and background come from the template tokens, so the frame matches
  every template without extra CSS.
- Two photos: `<div class="photos">` with two `<figure class="photo">` inside. Square, side by side,
  24px gutter (the same as `two-cards`). Add `short` (4:3) on dense slides such as `myth-fact`
  and `big-number`. Each figure takes its own `--focus` and optional `<figcaption>`.
- Full-bleed on top: add `photo-top` and `style="--bleed-h:600px"` to the `<section>`, and put
  `<figure class="photo-bleed"><img src="images/x.jpg" alt=""></figure>` first inside it. The photo runs
  edge to edge with rounded bottom corners (from the template radius), the topbar turns white on a scrim,
  and `.content` starts 64px below the photo. Use about 440px on dense slides. Optional `<figcaption>`.
- Slides that are the photo itself use `image-hero` or `cover-split` instead.

## One-photo slide layouts

Same markup as `photo-top`: one `<figure class="photo-bleed"><img src="images/x.jpg" alt=""></figure>` as the
first child of the `<section>`, and one layout class next to the pattern class. The pattern inside stays as it is.
Give each photo slide in a carousel a different layout so the photos do not repeat the same shape.

| Class | Layout | Knobs | Best patterns |
|---|---|---|---|
| `photo-top` | Photo on top, copy below, topbar on the photo | `--bleed-h` (600px, 440px on dense slides) | any body pattern |
| `photo-bottom` | Copy on top, photo at the foot with rounded top corners, footer on the photo | `--bleed-h` (620px; 480px on denser slides) | `kicker-statement`, `quote`, `concept-number` |
| `photo-left` | Photo fills the left column top to bottom, copy in the right column | `--split` (46%) | `kicker-statement`, `quote`, short `concept-number` |
| `photo-right` | Mirror of `photo-left` | `--split` (46%) | same as `photo-left` |
| `photo-full` | Photo fills the slide, copy at the foot on a dark scrim, all text white | none | `kicker-statement`, `quote`, `big-number` |
| `photo-card` | Photo fills the slide, copy in a solid rounded card (slide background) at the foot | none | `kicker-statement`, `concept-number`, `quote` |

Rules:
- `--focus` sets the crop on every layout. Pick a photo with a calm top edge for `photo-top`, `photo-full` and `photo-card` (the topbar sits on it) and a calm bottom edge for `photo-bottom`, `photo-full` and `photo-card` (the footer sits on it).
- `photo-left` and `photo-right` leave a column of about 445px for the copy, so the headline and body shrink a step. Keep the headline to two or three short lines and the body to one or two sentences. Skip wide patterns there (`process-steps`, `myth-fact`, `two-cards`, `stat-band`).
- Use `photo-full` on a `mode-dark` slide so the accent is the template's dark-mode accent, which reads on the scrim.
- A portrait photo (taller than wide) suits `photo-left`, `photo-right`, `photo-full` and `photo-card`. A landscape photo suits `photo-top`, `photo-bottom` and the framed `photo`.
- Each layout takes an optional `<figcaption>` inside the figure, on its own scrim.
- `examples/photo-layouts/` shows every layout in templates 01 to 06 and goes through the design gates in CI.
- Checked through the design gates with standard markup on templates 01 to 07, 09 to 11, 16, 24, 28, 31 to 34 and 36. The other themed skins (08, 12 to 15, 17 to 23, 25 to 27, 29, 30, 35) restyle text color, borders or the `.inner` box, so a photo layout there can fail contrast or overflow. Use the framed `photo` slot on those, or render and fix before shipping.

## Composition rules

- A carousel opens with one cover pattern and closes with one closer pattern.
- No two adjacent slides use the same pattern.
- Never run the same cover pattern on two consecutive carousels for one brand.
- Match the pattern to the content: numbers go to stat-band or big-number,
  sequences go to process-steps, a single line goes to quote. Do not force
  content into a pattern that fights it.
- Track usage per design system in `last-used.json` (cover pattern plus full
  sequence). Read it before composing the next carousel.

## Two modes

Every slide can be light or dark. Add the `mode-dark` class to the
`<section class="slide ...">` to flip that slide to the system's dark
tokens. All patterns read tokens, so the flip needs no other changes.

Rules:
- Alternate modes: no two adjacent slides share a mode.
- Each new carousel starts with the opposite mode of the previous
  carousel's first slide (recorded in `last-used.json` as `modes`).
- Use the flip deliberately: contrast pairs (myth vs fact, problem vs
  solution, before vs after) read naturally as mode changes.

`system.css` must define `.slide.mode-dark` with the brand's dark
tokens. The shipped file's block matches its dark theme; light systems
override it with their own dark palette.

## Newer patterns (used by templates 07 to 14)

These read extra tokens (`--hl`, `--hl-ink`, `--cta-bg`, `--btn-bg`, `--ink`, `--out`, `--hot`) and an `.object` slot that the template fills with default art. Each template's `sample.html` shows the markup.

### cover-poster
Hero object on top, centered headline stack, URL and arrow button at the foot, handle in a pill. Use when the topic has a tool, product or object to show.

### cover-hook
Headline and one-line promise up top, gradient CTA pill, object below, slide number and arrow button at the foot. Use when the cover is a question or a pain point.

### cover-label
Brand tag row, headline on a label with a CTA badge, object below, URL line at the foot. Use for friendly tips and creative topics.

### cover-object
Left-aligned headline, highlight pill row, object standing on a ground. Use when one object carries the cover.

### pointer
Headline and short copy on the left, object bleeding off the right edge, full-width CTA pill. Use for a story beat that ends in a "but try this" turn.

### showcase
Numbered headline over a gallery of cards that run off the right and bottom edges. Use to show examples or references (cards can hold your own screenshots).

### note
Editorial note: sticky number tab, two-column meta, indented paragraphs and a marker highlight. Use for long-form tips in a personal voice.

### cover-news
Full-bleed news photo with a scrim, brand row, then tag, headline, dek and meta stacked at the foot. The photo is required (`figure.news-photo`, crop set with `--focus`). Templates 12 to 14 restyle the same markup three ways. Use for news, announcements and photo-led stories.
