# Copy guide: sentence structure per slide

How to write the words of a carousel. `SKILL.md` sets the hard limits (headline
under 8 words, body under 25, no em dash, no banned phrases) and the render gate
enforces them. This file says what each slide's sentences should do and how to
build them, in English and in Indonesian.

Examples are written in the language the brief uses. Each example below is
shown in both, so pick the one that matches the brief. Never mix the two
versions into one carousel.

## 1. The arc of a carousel

Every carousel tells one argument in four beats. Slide counts change how many
body slides there are, never the beats.

| Beat | Slides | Job of the copy | Reader thinks |
| --- | --- | --- | --- |
| Hook | 1 (cover) | Stop the scroll with one tension | "Wait, is that me?" |
| Setup | 2 | Name the problem or reframe the topic | "Yes, that is my problem" |
| Payoff | 3 to N-1 | One concrete answer per slide | "I can use this" |
| Close | N | Recap and one action | "Save this" |

Write the whole arc as one line per slide before writing any slide in full. If
a slide's line cannot be said in one sentence, the slide has no idea yet (see
"Before writing copy" in `SKILL.md`).

## 2. Hooks (cover headline)

Use exactly one of the three hook patterns from `SKILL.md`. Each has a sentence
formula.

### Curiosity gap
Formula: **[familiar thing] + [unexpected verdict or missing piece]**. Hint at
the answer, hold it back.

- EN: "Your cold brew is too weak." / "The step every beginner skips."
- ID: "Cold brew kamu kurang kuat." / "Langkah yang selalu dilewati pemula."

### Specific number
Formula: **[exact number] + [concrete unit] + [result or mistake]**. The number
must be real and odd beats round ("7", "93 degrees", "3 minutes", not "many").

- EN: "3 grinder settings that fix bitterness." / "93 degrees, not 100."
- ID: "3 setelan grinder untuk kopi tidak pahit." / "93 derajat, bukan 100."

### Direct address
Formula: **[you / kamu] + [specific situation the reader is in]**. Describe the
reader's moment so precisely they recognise it.

- EN: "You rinse the filter and still taste paper."
- ID: "Filter sudah dibilas, rasa kertasnya masih ada."

### Cover subhead (the promise)
One line under the headline that says what swiping gives. Formula: **[what the
reader gets] + [how fast or how many]**.

- EN: "Fix it with one change, in 6 slides."
- ID: "Cukup satu perubahan. Lihat caranya di 6 slide."

Weak covers to avoid: a topic label ("Tips kopi", "Coffee tips"), a question with
an obvious answer ("Mau kopi enak?"), a vague promise ("Rahasia sukses
bisnis").

## 3. Formulas per slide role

Each pattern has a role. The formulas below fill its fields. Word counts are
the gate limits, so stay inside them.

### Setup slide (`kicker-statement`)
- Kicker: 1 to 3 words naming the topic area. "Masalahnya", "The problem".
- Statement: **[common belief or habit] + [why it fails]**, as one sentence.
  - EN: "Boiling water burns the coffee."
  - ID: "Air mendidih membuat kopi gosong."
- Paragraph: one or two sentences with the cause, a number or a mechanism.

### Explanation (`concept-number`, `big-number`)
- Figure: the single number that carries the slide. "93°", "2:1", "40%".
- Headline: **[what the number means]**, stated as a fact.
  - ID: "Suhu ideal untuk seduh manual."
- Line: **[what to do with it]**. "Diamkan air 30 detik setelah mendidih."

### Correction (`myth-fact`)
- Myth: the belief, quoted as people say it. "Makin halus, makin kuat."
- Fact: the correction plus the reason, in one sentence. "Terlalu halus membuat
  rasanya pahit, bukan kuat."
- Keep both sides parallel in length and grammar.

### Comparison (`two-cards`)
- Labels: two short opposites. "Sebelum / Sesudah", "Do / Don't", "Pemula /
  Pro".
- Each card: **[action] + [result]** in the same sentence shape on both sides.

### Steps (`process-steps`)
- Each step title starts with a verb in the imperative. "Timbang 15 gram",
  "Tuang perlahan", "Weigh 15 grams".
- Each line says the detail that makes the step work (amount, time, signal).
- Tags are units or durations: "30 dtk", "2 min", "15 g".

### Evidence (`stat-band`)
- Three numbers, each with a label of 2 to 4 words.
- Same unit family across the three, or a clear before, during, after.
- Name the source in the paragraph or footer when the numbers are research.

### Punchline (`quote`)
- One sentence that can stand alone as a screenshot. Under 15 words.
- Attribute it to a real source or to the brand. Never invent a quote.

### Transition (any body slide past slide 4)
In carousels of 7 slides or more, one middle slide re-hooks the reader before
the last payoff. Formula: **[signal that the best part is next]**, said
concretely.
- EN: "The last step matters most."
- ID: "Langkah terakhir paling menentukan."

### Close (`takeaway`)
- Recap: 3 points, each a short imperative that repeats one payoff slide.
- CTA: one action, one reason. Formula: **[verb] + [object] + [benefit]**.
  - EN: "Save this for your next brew."
  - ID: "Simpan untuk seduhan berikutnya."
- Pick one action per carousel: save, share, comment or follow. Asking for all
  four reads as spam.

| Goal | EN | ID |
| --- | --- | --- |
| Save | "Save this for your next brew." | "Simpan untuk seduhan berikutnya." |
| Share | "Send this to the friend who brews." | "Kirim ke teman yang suka seduh kopi." |
| Comment | "Which step do you skip? Tell us." | "Langkah mana yang sering kamu lewati?" |
| Follow | "Follow for one brewing fix a week." | "Follow untuk satu tips seduh tiap minggu." |

## 4. Tone

Tone comes from the brand brief (onboarding question 5, "Topic"). Pick one
register per brand and keep it for every carousel. The template `vibe` in
`template.json` hints at a fit.

| Register | Sounds like | Fits | Sentence habits |
| --- | --- | --- | --- |
| Friendly expert | A barista friend | Food, lifestyle, small brands | Short sentences, "kamu", light humour, no slang stacks |
| Plain authority | A good teacher | Education, health, finance | Statements with numbers, "Anda" or no pronoun, no jokes |
| Bold contrarian | A hot take | Opinion, marketing, tech | Verdicts first, then the reason; short punchy lines |
| Calm editorial | A magazine | Wellness, beauty, slow living | Longer rhythm allowed in body, sensory nouns, no hype |
| News desk | A wire report | News templates 12 to 14 | Who, what, when in the headline; neutral verbs; no opinion |

Rules for every register:
- Concrete beats clever. A number or a named thing beats an adjective.
- No hype words: "terbaik", "luar biasa", "dijamin", "amazing", "ultimate".
- No exclamation marks in headlines. One per carousel at most, in the CTA.
- Read every line aloud. If it sounds like an ad, cut the adjective.

## 5. Indonesian rules

### Pronoun
Pick one form of address per brand and never switch inside a carousel.
- **kamu**: default for casual, lifestyle, creator and youth brands.
- **Anda**: formal brands, B2B, health, finance, government. Always capital A.
- **kalian**: only when the reader is a group ("buat kalian yang kerja shift").
  Do not mix with "kamu" in one carousel.
- No pronoun: fine for news and plain-authority copy ("Simpan untuk nanti").

### Spelling and style
- Follow EYD: "di rumah" (place) vs "dibuat" (verb), "praktik" not "praktek",
  "aktivitas" not "aktifitas", "risiko" not "resiko".
- Sentence case for headlines, like English. No Title Case.
- Numbers as digits: "3 langkah", "15 gram", "Rp25.000", "30 dtk".
- Slang ("banget", "nggak", "gimana") only in the friendly register, at most one
  slang word per slide. Write "tidak" or "nggak", never "gak" and "tidak" in the
  same carousel.

### Mixing English
- Keep English only for terms the audience already uses in English: "cold brew",
  "grinder", "follow", "feed", "budget", "skincare". Do not translate them
  awkwardly ("pengikut" for follow is fine in formal copy, "seduh dingin" is not).
- Never mix languages inside one grammatical phrase for style ("so pasti
  worth it"). One English term per sentence at most.
- Italics are not needed for loanwords in carousel copy.
- Fixed strings follow the brief language: "Mitos / Fakta", "Simpan", "Geser"
  for an Indonesian carousel (see `SKILL.md`, Phase 2 step 2).

### Local clichés (banned)
These read as template copy in Indonesian feeds. The render gate rejects them
(`BANNED_ID` in `scripts/design_gates.py`):

- Openers: "yuk", "simak", "tahukah kamu", "tahukah Anda", "perlu diketahui",
  "mari kita".
- Hype: "wajib tahu", "wajib banget", "dijamin", "kunci sukses", "rahasia
  sukses", "ini rahasianya", "rahasia di balik".
- Filler: "di era digital", "di era modern", "di zaman sekarang", "di zaman
  serba", "tidak dapat dipungkiri", "tak dapat dipungkiri", "tidak bisa
  dipungkiri".
- Construction: "bukan hanya X, tetapi juga Y" (and "tidak hanya", "tak hanya",
  "nggak cuma" with "tapi/tetapi/namun juga"), the Indonesian twin of "not just
  X, but Y".

Rewrite them as a concrete claim. "Yuk simak 5 tips hemat!" becomes "5 cara
hemat Rp500.000 sebulan." "Rahasia kulit glowing" becomes "Kulit cerah dalam 4
minggu, 2 produk."

## 6. A full example (Indonesian, 6 slides)

Brief: Morning Cup, "Kesalahan umum seduh kopi tubruk", register friendly
expert, pronoun "kamu".

| # | Pattern | Copy |
| --- | --- | --- |
| 1 | cover-big-type | Kicker "Kopi tubruk". Headline "Kopi kamu pahit karena air ini." Subhead "Satu perubahan, rasa langsung beda." |
| 2 | kicker-statement | Kicker "Masalahnya". Statement "Air mendidih membakar bubuk kopi." Paragraph "Pada 100 derajat, rasa pahit keluar lebih dulu dari rasa manis." |
| 3 | concept-number | Figure "93°". Headline "Suhu ideal untuk kopi tubruk." Line "Diamkan air 30 detik setelah mendidih." |
| 4 | myth-fact | Mitos "Diaduk lama biar kental." Fakta "Aduk 3 kali saja, lalu diamkan 4 menit." |
| 5 | process-steps | "Timbang 12 gram" (12 g), "Tuang air 93 derajat" (180 ml), "Aduk 3 kali" (5 dtk), "Tunggu ampas turun" (4 mnt) |
| 6 | takeaway | Recap "Jangan pakai air mendidih", "Aduk secukupnya", "Sabar 4 menit". CTA "Simpan untuk seduhan besok pagi." |

Check before rendering: every headline under 8 words, every body under 25, one
pronoun throughout, no banned phrase, and the cover hook uses one named pattern
(here: direct address plus a curiosity gap on "air ini").
