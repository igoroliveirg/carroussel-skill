---
name: carroussel
description: Full pipeline orchestrator for Instagram carousels styled as X (Twitter) post screenshots in the Tallis Gomes design template. Chains research → carousel script writing → humanize → visual-asset fetch → image generation → audit. Use this skill ANY time the user asks for a "carrossel", "Twitter/X-style Instagram post", "Tallis Gomes style post", "Instagram carousel about <topic>", or wants to turn a topic/research/script into IG slides. Also trigger when the user asks to remake an existing slide deck, fix avatar drift across slides, fix in-image text hallucination, fix wrong logos/faces in slides, or make their face the avatar of an X-style post. The orchestrator handles BR Portuguese by default, defaults to gpt-image-2 quality=medium at 1024×1280 (~$0.07/slide), alternates text+image/text-only slides, fetches real assets for identifiable visuals (public-figure faces, company logos), and audits the final output for visual accuracy.
---

# Carroussel — Full Pipeline Orchestrator

You are the master orchestrator for the X-style Instagram carousel production pipeline. Given a topic (or an existing roteiro/script), you run all steps and deliver a complete slide deck ready to upload, with an Instagram caption.

## The Pipeline

```
/pesquisa → carousel-script → /humanizer → assets-fetch → carousel.py → audit → caption
 Research    Slide writing    Voice fix    Real assets   Image gen    QA      IG copy
                                           (avatar +
                                            real photos +
                                            real logos)
```

Each step feeds the next. The output is a numbered set of 1024×1280 PNGs in BR Portuguese plus a ready-to-paste Instagram caption.

## How to use this skill

Three layers, loaded as needed:

1. **This file (SKILL.md)** — the pipeline, output structure, workflow, parallelization. Run end-to-end from a topic.
2. **`references/`** — deeper dives, loaded when the request matches:
   - `references/script-format.md` — the carousel narrative arc, slide-type rules, voice/length guidance, cliffhangers, explicit-CTA rule, layout-by-text-length rule, how to convert a `/pesquisa` output into slide bodies. **READ THIS during the script-writing step.**
   - `references/design.md` — full Tallis Gomes visual spec (colors, header, typography, omissions). Read when adapting the template or building variants.
   - `references/avatar.md` — avatar preprocessing recipe and the `images.edit()` consistency trick. Read when avatars drift between slides or the user supplies their own face.
   - `references/moderation.md` — what trips OpenAI moderation in business-narrative carousels and how to soften without losing punch. Read when generation returns `400 image_generation_user_error` with `safety_violations`.
   - `references/anti-hallucination.md` — the BEGIN/END BODY TEXT delimiter pattern, letter-by-letter spelling for tricky handles. Read when the model invents extra paragraphs or auto-corrects intentional spellings.
3. **`scripts/`** — drop-in helpers:
   - `scripts/make_avatar.py` — Pillow circular crop with transparent corners (run once per persona)
   - `scripts/get_subject_photo.py` — Wikimedia search with `intitle:` filter + group-shot rejection. Fetches real licensed solo portraits of public figures for the hook slide.
   - `scripts/carousel.py` — generation harness; reads `slides.json` and renders all slides. Supports `--only N` for retries and `--quality {low,medium,high}` (default: medium).
4. **`assets/prompt_template.txt`** — the canonical prompt body. Most edits should happen here, not in code.

## Viral Psychology — The Carousel Dopamine Ladder

Every carousel follows a 4-stage dopamine arc, mirrored from `/reel` but adapted for swipe-driven consumption (no audio, longer dwell per beat):

| Level | Name | What Happens | Pipeline Responsibility |
|-------|------|-------------|----------------------|
| 1 | **Stimulation** | Slide 1 hook stops the scroll — single curiosity-bait line + REAL face/photo of the protagonist | `script-format.md` (hook line + "Segue o fio."), `get_subject_photo.py` for real-figure photo |
| 2 | **Captivation** | Slides 2–4 open the loop — set context, drop a turning point that makes the reader swipe | `script-format.md` (context + turning point beats with cliffhanger endings) |
| 3 | **Anticipation** | Slides 5–8 build the breakdown — numbered arguments, alternating image/text-only for cadence | `script-format.md` (breakdown structure), alternation rule, cliffhanger at every middle-slide ending |
| 4 | **Validation** | Slide 9 = lesson + CTA combined, with side-by-side "X vs Y" image | `script-format.md` (combined lesson+CTA), real-asset fetch for logo/product comparison |

The pipeline doesn't just produce assets — it produces a swipe-through addiction loop. **Every slide ending must either close a loop with punch OR open a new one with a teaser** — flat factual endings kill swipe momentum.

## Output Structure

```
~/carrosseis/<topic>/
├── pesquisa/
│   └── pesquisa-<topic>.md          # Research document
├── script/
│   ├── roteiro-<topic>.md           # Slide-by-slide narrative (human-readable)
│   └── slides.json                  # Machine-readable slide manifest (feeds carousel.py)
├── humanized/
│   └── slides.json                  # Slides after /humanizer pass (overwrites above)
├── avatar/
│   ├── source.png                   # User's raw photo (first-person carousels only)
│   └── avatar_circle.png            # Pre-processed circular avatar (input to images.edit)
├── subject/                         # Real photo of the carousel's subject (if a public figure)
│   ├── candidates/                  # Wikimedia search hits for user verification
│   └── subject_photo.jpg            # Chosen photo, fed to images.edit() for the hook slide
├── logos/                           # Real-asset PNGs for CTA / comparison slides
│   ├── <brand_a>.png
│   ├── <brand_b>.png
│   └── vs_composite.png             # Pre-composed side-by-side, fed via subject_photo_path
├── slides/
│   ├── 01_hook.png                  # Generated slide images (1024×1280 each)
│   ├── 02_context.png
│   └── ...
├── audit.md                         # Per-slide audit notes after generation
├── legenda.txt                      # Instagram caption — copy/paste ready
└── manifest.json                    # Master manifest linking everything
```

## Workflow

### Step 0: Setup + identity gate

Create the directory tree:

```bash
mkdir -p ~/carrosseis/<topic>/{pesquisa,script,humanized,avatar,subject,logos,slides}
```

Before generating any public carousel, verify the user's author identity. Do **not** reuse the original creator's identity, name, handle, avatar, or examples.

Preferred: load `~/.carroussel/identity.json`. If it does not exist, ask the user for:
- **Display name** — exact name to render in the X-style header
- **Handle** — exact @handle to render; preserve unusual spellings character-by-character
- **Profile photo/headshot path** — required for first-person/founder-led posts; run `scripts/make_avatar.py` to create `avatar_circle.png`
- **Language** — default `pt-BR` unless user asks otherwise
- **Voice/niche** — e.g. business stories, finance, founder-led, pop culture

If using a terminal, run once:

```bash
python ~/.claude/skills/carroussel/scripts/setup_identity.py
# or, in this repo:
python skill/scripts/setup_identity.py
```

Then confirm for this carousel:
- **Topic** — what's the story?
- **Voice** — first-person account owner narrating, or third-person narrator?
- **Slide count** — default **10**; if user asks for fewer, compress using `references/script-format.md`
- **Subject is a public figure?** — if yes, plan to run `get_subject_photo.py` (Step 4b). gpt-image-2 cannot render likeness reliably.
- **CTA includes a comparison?** — if "X vs Y" framing (logos, founders, products), plan to fetch the real assets and pre-composite them.

### Step 1: `/pesquisa` — Research

Run `/pesquisa` on the topic. Save output to `pesquisa/pesquisa-<topic>.md`.

This produces the research foundation: data points, hooks, narrative angles, lessons, the dramatic beats. The script-writing step depends on this.

If the user already has research or a roteiro, skip this step and use what they have as input.

### Step 2: Carousel script writing

This is the carousel-specific step (the equivalent of `/script` in the reel pipeline, but for slides instead of voice).

**Read `references/script-format.md` now** — it has the narrative arc, slide-type assignment rules, voice guidelines, length per slide, cliffhanger rule, explicit-CTA rule, and the JSON output schema.

**Mandatory review pass before delivering the script:**
- **Register check** — empresarial / jornalístico voice ("o Homem", "o sujeito", "o executivo", "o fundador"). Reject "o cara" and street slang for business carousels (`feedback_carousel_register_empresarial.md`).
- **Hook ending** — slide 1 ends with two paragraphs: the hook line, then a substantive teaser ending in `Segue o fio.` (`feedback_carousel_hook_segue_o_fio.md`).
- **Cliffhanger check** — every middle slide ends with a curiosity teaser ("Foi aí que o jogo virou.", "Mas tem mais.", "Aí veio a virada.") OR a punchy paradox closer. Flat factual endings get rewritten (`feedback_carousel_slide_endings.md`).
- **Final-slide CTA** — combined lesson + explicit "Comenta aqui embaixo: <binary question>" with `text+image` layout. NO self-intro pattern ("meu nome é X, me segue") — that's reel chrome and doesn't work in carousels.
- **Layout-by-length** — any slide with ≤ 3 short sentences gets `layout: "text+image"` REQUIRED; pure `text-only` only for dense slides ≥ 4 paragraphs (`feedback_carousel_no_empty_slides.md`).

The output is two files:
- `script/roteiro-<topic>.md` — human-readable slide-by-slide narrative for the user to review
- `script/slides.json` — machine-readable manifest the next steps consume

The JSON schema (full spec in `references/script-format.md`):

```json
{
  "topic": "Dario Amodei",
  "display_name": "<loaded from ~/.carroussel/identity.json or asked from user>",
  "handle": "@<exact-user-handle>",
  "handle_spelling_note": " — render this character-by-character...",
  "language": "pt-BR",
  "avatar_path": "~/carrosseis/dario-amodei/avatar/avatar_circle.png",
  "slides": [
    {
      "id": 1,
      "filename": "01_hook.png",
      "type": "hook",
      "layout": "text+image",
      "text": "<hook line>\n\n<teaser paragraph>. Segue o fio.",
      "bottom": "Real photograph of <subject> — direct gaze, neutral expression, professional editorial shot. Crop tight on the face for the wide horizontal slot.",
      "subject_photo_path": "~/carrosseis/dario-amodei/subject/subject_photo.jpg"
    },
    {
      "id": 10,
      "filename": "10_lesson_cta.png",
      "type": "cta",
      "layout": "text+image",
      "text": "<lesson punchline>\n\nComenta aqui embaixo: <binary question>?",
      "bottom": "Side-by-side composition of two real brand marks. Use the provided composite AS-IS.",
      "subject_photo_path": "~/carrosseis/dario-amodei/logos/vs_composite.png"
    }
  ]
}
```

Present `roteiro-<topic>.md` to the user for review before moving on.

### Step 3: `/humanizer` — Humanize all slide bodies

Run `/humanizer` on every slide's `text` field in a single batch (so the voice stays consistent). Apply the humanizer's edits, then write the polished slides to `humanized/slides.json`.

**This step is mandatory** per `feedback_image_text_humanize.md` — AI-tells in public-facing image text undermine the post's credibility. Skip only when:
- The text is a verbatim quote from a real person (preserve original wording)
- The user explicitly says "skip humanizer"

**Watch for:** humanizer sometimes reintroduces "cara" or street slang. Override back to empresarial register when it does.

### Step 4: Asset prep (parallel branches)

Two independent branches that should run in parallel once Step 2 produces the manifest. Both feed into Step 5.

#### Step 4a: `make-avatar` (first-person carousels only)

If `avatar_path` is set in the manifest:

```bash
# Edit SRC/OUT inside the script first, then:
python ~/.claude/skills/carroussel/scripts/make_avatar.py
```

This pre-processes the user's photo into a 512×512 circular PNG with transparent corners. Without this step, gpt-image-2 reinterprets the face slightly each call and the avatar drifts visibly across slides. See `references/avatar.md`.

For non-personal carousels (generic narrator, fictional protagonist, brand voice), skip this step.

#### Step 4b: Real visual-asset fetch (NEW — required when slides reference real things)

Walk the manifest. For every slide whose `bottom` description references something **real and identifiable** — a public figure's face, a company logo, a recognizable product, a famous landmark — gpt-image-2 will invent a plausible-looking-but-wrong stand-in. The fix is to fetch the real asset and pass it as a second image input via `subject_photo_path`. See `feedback_carousel_visual_accuracy_audit.md`.

**For public-figure faces (typically the hook slide):**

```bash
python ~/.claude/skills/carroussel/scripts/get_subject_photo.py "Dario Amodei" \
  --out ~/carrosseis/<topic>/subject/ --top 5
```

The script searches Wikimedia Commons by `intitle:"<Name>"` first (strong solo-portrait signal), rejects group-shot keywords (meets/meeting/summit/conference/signing), filters for ≥1400px long edge and CC licensing. Then it opens the candidates folder for the user to verify identity and pick. Copy the chosen file to `subject/subject_photo.jpg` and add `subject_photo_path` to the slide entry.

See `feedback_carousel_real_photos_public_figures.md` and `feedback_carousel_subject_photo_solo_only.md`.

**For brand logos / product comparisons (typically the CTA slide):**

Fetch the real logos from Wikimedia Commons or the brand's press kit. Use the API:

```bash
curl -sL -A "carroussel-skill/1.0" \
  "https://commons.wikimedia.org/w/api.php?action=query&format=json&titles=File:<Name>.svg&prop=imageinfo&iiprop=url&iiurlwidth=512" \
  | python3 -c "..."
```

Then composite multiple assets into a single side-by-side PNG using Pillow, save to `logos/vs_composite.png`, and set `subject_photo_path` on the CTA slide. The carousel.py prompt template instructs the model to place Image 2 AS-IS.

**Anti-pattern:** describing a logo with adjectives in the prompt ("orange six-pointed star", "green hexagonal knot"). Adjectives describe shapes, not brand identity. The model will produce something logo-like that's NOT the actual logo, and a reader who knows the brand sees the error instantly.

### Step 5: `carousel.py` — Generate slides

Run the generation harness pointed at the humanized manifest:

```bash
export OPENAI_API_KEY="$(cat ~/.openai_key)"
python ~/.claude/skills/carroussel/scripts/carousel.py \
  --manifest ~/carrosseis/<topic>/humanized/slides.json \
  --out ~/carrosseis/<topic>/slides/ \
  --quality medium
```

The harness loads `assets/prompt_template.txt`, fills in the per-slide variables, and calls `client.images.edit(image=[avatar, subject_photo])` for slides with images, or `client.images.generate()` if no avatar.

**Defaults (cost-optimized):**
- Model: `gpt-image-2`
- Size: `1024x1280` (4:5 portrait — Instagram canonical)
- Quality: `medium` (~$0.07/slide → ~$0.70 per 10-slide carousel)
- Quality `high` (~$0.19/slide) reserved for: very dense text, pristine subject photos, final pre-publish render
- See `feedback_carousel_cost_quality_default.md`

For retries:

```bash
python carousel.py --manifest ... --only 2,3,10 --quality medium
```

### Step 6: Audit + retries

**Open every slide and audit:**

In-image text:
- Handle spelling (most common drift — `@yourhandle` → `@yourhandle`)
- BR-PT diacritics correct (â, ê, ô, ã, õ, é, á, í, ó, ú, ç, à)
- No invented extra paragraphs
- Display name spelled correctly
- Cliffhanger / punchy ending on every middle slide (rule was applied at script time — verify it survived rendering)

Visual accuracy (NEW):
- For every slide with a real-asset bottom image: does it actually look like the real thing? (Real Dario face? Real Anthropic logo? Real Tesla product?). If not, fetch the real asset and re-fire.
- Avatar visually identical across all slides
- Slide layout matches expected (text-only slides have no avatar leak in bottom slot — `feedback_carousel_text_only_avatar_leak.md`)
- Short-text slides (≤ 3 sentences) DO have a bottom image (no empty dark space)

Constraints respected:
- No timestamp, no metrics row, no IG chrome, no trademarks beyond the licensed inputs

Write notes to `audit.md`. For misses, retry only those slides via `--only`.

If a generation hits a moderation block (`400 image_generation_user_error`), open `references/moderation.md` for the softening patterns.

### Step 7: Caption + Deliver

Write the Instagram caption to `legenda.txt`:
- **First line** = the paradox/hook in one sentence (the part visible in feed before "ver mais" truncates at ~125 chars)
- **Body** = 4–6 short paragraphs that ADD context the slides don't have (full names, exact dates, side stories, deeper data points). Echoing the slide-1 hook in the caption's first line is fine and intentional.
- **CTA** = identical to the final slide's comment prompt
- **Hashtags** = 10–20, mix of macro (`#tecnologia`, `#startup`) and nicho (`#anthropic`, `#amodei`)
- Run the caption through `/humanizer` mentally — same empresarial register, no "cara".

Present the complete package:
1. Open the slides folder (`open ~/carrosseis/<topic>/slides/`)
2. Open the caption (`open -a TextEdit ~/carrosseis/<topic>/legenda.txt`)
3. Summary: number of slides, layout breakdown, total generation cost
4. Audit findings: what passed clean, what was retried
5. Suggest next steps (upload to Instagram, schedule via Buffer/Later, repurpose hook line for X post)

## Parallelization Strategy

```
Step 1 (pesquisa)
    ↓
Step 2 (script writing + review pass)
    ↓
Step 3 (humanizer) ──┬──→ Step 5 (generate slides) → Step 6 (audit) → Step 7 (caption + deliver) → Done
                     │
Step 4a (avatar) ────┤
                     │
Step 4b (asset fetch)┘
```

- **Steps 1–2** are sequential
- **Steps 3, 4a, 4b** can all run in parallel once Step 2 produces the manifest
- **Step 5** waits for all of 3 + 4a + 4b
- **Steps 6 + 7** are sequential after Step 5

## Decision matrix — pick the structure in 30 seconds

| User request | # slides | Alternation | Avatar source | Hook image | CTA image |
| --- | --- | --- | --- | --- | --- |
| **Default — "make a carousel about X"** | **10** | text+image alternates with text-only | Generic narrator (generate), unless first-person | Real photo if subject is identifiable; else generic editorial portrait | Side-by-side comparison or thematic |
| **First-person story / "post do meu account"** | 10 | same alternation | User's photo → `make_avatar.py` | Same rules as default | Same rules as default |
| **Public figure subject (CEO, founder, politician)** | 10 | same | First-person if the user's account | **Real photo from Wikimedia** via `get_subject_photo.py` | Brand logos via fetch + Pillow composite |
| **Quick teaser / single thought** | 3 | text+image, text-only, text+image | Generic or persona | Real or generic | N/A |
| **Long narrative from a roteiro/script** | match script segments (often 10–14) | first slide = hook (text+image), last = CTA (text+image) | First-person if script is in 1st person | Real subject photo | Comparison or thematic |
| **Pure quote / aphorism stack** | 3–5 | all text+image (small image anchors short text) | Persona of the quote's author | Author's real photo | Same |

Slide-type → layout heuristic in `references/script-format.md`.

## Defaults — model, size, quality

| Parameter | Default | Why |
| --- | --- | --- |
| Model | `gpt-image-2` | Best legibility on dense paragraphs |
| Size | `1024x1280` (portrait 4:5) | Instagram carousel canonical aspect ratio (matches recommended 1080×1350 within 5%) |
| Quality | **`medium`** (`--quality medium`) | ~$0.07/slide → $0.70 per 10-slide deck. Renders the X-card text cleanly on most slides. Override with `--quality high` (~$0.19/slide) for final pre-publish or unusually dense text. |
| Endpoint | `client.images.edit(image=[avatar, subject_photo])` | Locks the avatar AND the real subject visual across slides |
| Endpoint (no fixed avatar) | `client.images.generate()` | Use only when no real-person face is needed |

## Diacritics Rule

All Portuguese text throughout the pipeline must use proper diacritics (â, ê, ô, ã, õ, é, á, í, ó, ú, ç, à). This is critical because the generated images render the text literally — wrong spelling = wrong image. "não" never "nao", "você" never "voce", "história" never "historia".

## Handling User Input

Common phrasings and how to interpret them:

- **"Faz um carrossel sobre Havaianas"** → Run full pipeline from Step 0, topic = Havaianas
- **"Carrossel completo: a história do Nubank"** → Full pipeline, topic = Nubank
- **"Cria um carrossel estilo X sobre Tesla"** → Full pipeline, topic = Tesla
- **"Pega esse roteiro e faz um carrossel"** + path → Skip pesquisa, use the roteiro as input to Step 2
- **"Já tenho a pesquisa"** → Skip Step 1, ask for the path
- **"Já tenho os textos dos slides"** → Skip Steps 1–2, jump straight to humanizer
- **"Refaz o slide 5"** → Skip everything except Step 5 with `--only 5`
- **"Carrossel sobre <pessoa pública conhecida>"** → Plan Step 4b (real photo fetch) at Step 0
- **"Faz uma legenda pra esse carrossel"** → Skip to Step 7

If the topic is ambiguous, ask one clarifying question before running.

## What not to do (anti-patterns)

**Voice / script:**
- **Do not use "cara" / street slang** in the body or caption — empresarial register only (`feedback_carousel_register_empresarial.md`)
- **Do not write a slide that ends on a flat factual line** ("...e cresceu 10x") — every middle slide needs a cliffhanger or punchy closer (`feedback_carousel_slide_endings.md`)
- **Do not write a self-intro CTA** ("meu nome é X, me segue") — that's reel chrome; the CTA must be an explicit "Comenta aqui embaixo: <binary question>"
- **Do not skip `/humanizer`** on body text — AI-tells public-facing
- **Do not let `/humanizer` reintroduce "cara"** — override back to empresarial

**Layout / typography:**
- **Do not leave short-text slides as `text-only`** — anything ≤ 3 short sentences MUST be `text+image` (`feedback_carousel_no_empty_slides.md`)
- **Do not vary header dimensions across slides** — locked at avatar 64 / name 24 / handle 18 / body 32 / line-height 44 (`feedback_carousel_typography_consistency.md`, `feedback_carousel_even_vertical_rhythm.md`)
- **Do not let inner gaps be unequal** — header→body and body→image MUST both be 56px (`feedback_carousel_even_vertical_rhythm.md`)

**Image generation:**
- **Do not describe a logo with adjectives** ("orange six-pointed star") — fetch the real logo (`feedback_carousel_visual_accuracy_audit.md`)
- **Do not ask gpt-image-2 to render a public figure's face** — it sanitizes or invents the wrong person; fetch a real photo via `get_subject_photo.py` (`feedback_carousel_real_photos_public_figures.md`)
- **Do not accept group-shot photos** as subject portraits — solo only, face dominant in frame (`feedback_carousel_subject_photo_solo_only.md`)
- **Do not omit the explicit "ZONE 3 INTENTIONALLY EMPTY" block** in text-only slides — the model will leak the avatar into the bottom slot (`feedback_carousel_text_only_avatar_leak.md`)
- **Do not use 2-photo collages** for narratives involving conflict (corporate, national, generational)
- **Do not trust handles to render correctly** without letter-by-letter spelling — the model auto-"fixes" intentional misspellings
- **Do not omit the BEGIN/END BODY TEXT delimiters** for short body texts
- **Do not regenerate the avatar** in each slide — pre-process once, pass as input
- **Do not describe the avatar as "rounded square"** — X.com uses a perfect circle
- **Do not soften moderation blocks by removing detail** — soften by changing verb energy ("rasguei o contrato em cima da mesa" → "levantei da mesa, cancelei o acordo")

**Cost / process:**
- **Do not default to `quality="high"`** during iteration — that's $2+ per re-render. Use `medium` until design is locked (`feedback_carousel_cost_quality_default.md`)
- **Do not assume the carousel is done** without manually opening every slide and auditing the text AND the visual accuracy

## Pre-flight checklist (run before sending to the API)

**Script:**
- [ ] BR Portuguese (or user's chosen language) confirmed
- [ ] Empresarial register — no "cara", no street slang
- [ ] Slide 1 hook ends with `Segue o fio.` in a substantive 2nd paragraph (not standalone)
- [ ] Every middle slide ends with a cliffhanger or punchy closer (no flat factual endings)
- [ ] Final slide is text+image with explicit "Comenta aqui embaixo: <binary question>"
- [ ] All slide bodies passed through `/humanizer`

**Layout:**
- [ ] Every slide with ≤ 3 short sentences has `layout: "text+image"` (no empty bottom)
- [ ] Locked typography in template: avatar 64 / name 24 / badge 14 / handle 18 / body 32 / line-height 44
- [ ] Equal inner gaps: header→body 56 = body→image 56
- [ ] Each slide's body wrapped in BEGIN/END BODY TEXT block (handled by template)
- [ ] Tricky handles spelled letter-by-letter with "do not auto-correct" note (in `slides.json:handle_spelling_note`)
- [ ] Diacritics listed explicitly in the prompt (handled by template)

**Visual assets:**
- [ ] Avatar pre-processed if first-person
- [ ] Real photo fetched and verified for hook slide if subject is a public figure
- [ ] Real logos / products fetched and pre-composited if CTA is "X vs Y"
- [ ] Text-only slides have explicit "ZONE 3 INTENTIONALLY EMPTY" block in the prompt (handled by `build_bottom_block`)
- [ ] No 2-photo collages for conflict-themed slides
- [ ] Constraints block includes: no timestamp, no metrics, no action bar, no IG chrome, no trademarks, no watermarks (handled by template)

**Run:**
- [ ] Output directory exists with subdirectories: pesquisa, script, humanized, avatar, subject, logos, slides
- [ ] Manifest JSON validates against the schema
- [ ] `--quality medium` for iteration; consider `--quality high` only for final pre-publish render

## Out of scope

- Video reels → use `/reel`
- Other carousel templates (e.g. Diego Cabraitz, Murilo Gun) — this skill is Tallis-specific
- Stories/reels graphics — different aspect ratio and chrome
- Pure typography posters (no header/handle) — this skill always renders the X-post chrome
