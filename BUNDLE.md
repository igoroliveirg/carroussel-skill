# Carroussel Skill — Single-file Bundle

Paste into an agent context when native skill install is not available.


---

## FILE: README.md

```markdown
# Carroussel Skill

Skill para gerar carrosséis de Instagram em formato post estilo X/Twitter: roteiro → avatar/ativos reais → imagens 1024×1280 → auditoria → legenda.

Funciona em três modos:

- **Claude Code / Claude Skills**: instala em `~/.claude/skills/carroussel`
- **OpenClaw**: instala em `~/.openclaw/skills/carroussel`
- **Codex / agentes sem sistema de skills**: usa o `AGENTS.md` gerado ou cola `BUNDLE.md` no contexto do agente

## O ponto mais importante

A skill **não vem travada na identidade do criador**. Antes do primeiro carrossel, ela configura a identidade da pessoa que vai postar:

- nome que aparece no card
- @handle exato
- idioma/voz
- foto de perfil/headshot
- avatar circular fixo para manter consistência entre slides

Rode uma vez:

```bash
python skill/scripts/setup_identity.py
```

Isso cria:

```text
~/.carroussel/identity.json
~/.carroussel/avatar_circle.png
```

O `carousel.py` carrega essa identidade automaticamente quando o manifesto não trouxer `display_name`, `handle` ou `avatar_path`.

## Instalação rápida

```bash
git clone https://github.com/<owner>/carroussel-skill.git
cd carroussel-skill
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python skill/scripts/setup_identity.py
```

Depois siga uma das instalações em [`INSTALL.md`](INSTALL.md).

## OpenAI key

Use variável de ambiente ou arquivo local:

```bash
export OPENAI_API_KEY="sk-..."
# ou
echo "sk-..." > ~/.openai_key
chmod 600 ~/.openai_key
```

Nunca commite `.openai_key`, fotos pessoais, outputs ou chaves.

## Estrutura

```text
skill/
  SKILL.md
  assets/prompt_template.txt
  references/*.md
  scripts/carousel.py
  scripts/get_subject_photo.py
  scripts/make_avatar.py
  scripts/setup_identity.py
memory/
  feedback_*.md
install/
  install-claude.sh
  install-openclaw.sh
  make-codex-agents.sh
```

## Exemplo de pedido ao agente

> Gere um carrossel de 2 slides sobre Sam Altman usando minha identidade configurada.

A IA deve pedir identidade se ainda não existir, gerar/usar `avatar_circle.png`, montar o `slides.json`, buscar foto real quando for figura pública e renderizar os PNGs.

```


---

## FILE: INSTALL.md

```markdown
# INSTALL

## 0. Dependências

```bash
cd carroussel-skill
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Configure a OpenAI key:

```bash
echo "sk-..." > ~/.openai_key
chmod 600 ~/.openai_key
# ou export OPENAI_API_KEY="sk-..."
```

Configure a identidade do usuário que vai postar:

```bash
python skill/scripts/setup_identity.py
```

---

## 1. Claude Code / Claude Skills

```bash
./install/install-claude.sh
```

Manual:

```bash
mkdir -p ~/.claude/skills/carroussel
cp -R skill/. ~/.claude/skills/carroussel/
```

Opcional: instalar memórias de produção no projeto Claude atual:

```bash
PROJECT=$(ls ~/.claude/projects/ | head -1)
mkdir -p ~/.claude/projects/$PROJECT/memory
cp memory/feedback_*.md ~/.claude/projects/$PROJECT/memory/
cat memory/MEMORY_index_block.md >> ~/.claude/projects/$PROJECT/memory/MEMORY.md
```

---

## 2. OpenClaw

```bash
./install/install-openclaw.sh
```

Manual:

```bash
mkdir -p ~/.openclaw/skills/carroussel
cp -R skill/. ~/.openclaw/skills/carroussel/
```

No agente OpenClaw, peça: “use a skill carroussel para gerar um carrossel…”. Se o agente não auto-descobrir skills, cole o conteúdo de `skill/SKILL.md` no workspace/instruções do agente.

---

## 3. Codex / agentes sem skills nativas

Codex não tem o mesmo sistema de `~/.claude/skills`. Use uma destas formas:

### Opção A — AGENTS.md local

```bash
./install/make-codex-agents.sh /caminho/do/projeto
```

Isso cria/atualiza um `AGENTS.md` com instruções para usar esta pasta como skill.

### Opção B — bundle de contexto

Cole `BUNDLE.md` no prompt/instruções do agente.

---

## Smoke test

```bash
python skill/scripts/carousel.py --help
python skill/scripts/get_subject_photo.py "Sam Altman" --out /tmp/sam-altman-subject --top 2
```

```


---

## FILE: requirements.txt

```text
openai>=2.0.0
pillow>=10.0.0

```


---

## FILE: skill/SKILL.md

```markdown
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

```


---

## FILE: skill/assets/prompt_template.txt

```text
You are creating an Instagram portrait card (1024×1280, 4:5) styled as a Brazilian Portuguese X (Twitter) post screenshot.

Background: dark, near-black with a subtle dark-green undertone (~#0A1814). Solid color, no gradients, no noise. Fills the entire canvas.

LAYOUT — three vertical zones with TIGHT spacing. The default model output leaves the header floating with a huge gap above the body; that violates X's actual layout. Use these EXACT measurements:

OUTER PADDING:
- 56 px from the top edge of the card
- 56 px from the bottom edge of the card
- 64 px from the left edge of the card
- 64 px from the right edge of the card

ZONE 1 — HEADER (top, anchored to top padding):
- Avatar on the left, left-aligned to the 64 px left padding
- Avatar diameter: EXACTLY 64 px, perfect circle
- USE THE PROVIDED INPUT IMAGE EXACTLY AS-IS as the avatar. The input is already a perfectly circular cropped portrait with transparent corners. Place it directly into the avatar slot. DO NOT redesign, recrop, redraw, or reinterpret the face — just place the provided circular image as the avatar. NOT a rounded square, NOT a square — a perfect CIRCLE matching the input shape.
- 14 px horizontal gap between the avatar's right edge and the start of the name+handle stack
- Name+handle stack is VERTICALLY CENTERED against the avatar circle (the stack's middle aligns with the avatar's middle)
- Display name in **bold white sans-serif at EXACTLY 24 px font size**, EXACTLY: "{display_name}" — followed immediately (with ~5 px gap) by a small filled blue verified-style checkmark badge at **EXACTLY 14 px** circle diameter (generic blue circle with white check, NOT the X platform logo)
- 4 px vertical gap between the bottom of the name and the top of the handle (they read as ONE stacked unit, not two)
- Handle in muted gray (#71767B), **regular weight at EXACTLY 18 px font size**, EXACTLY: "{handle}"{handle_spelling_note}

GAP — header to body: EXACTLY 56 px. This gap MUST visually EQUAL the body-to-image gap (zone 3) so the slide reads as 5 evenly-distributed zones (top padding / header / body / image / bottom padding), not as crowded blocks pushed to the edges.

ZONE 2 — BODY:
- Left edge aligns with the 64 px left padding (so the body text aligns with the avatar's left edge)
- Right edge respects the 64 px right padding
- Body text TOP-ALIGNED to the start of this zone — NOT vertically centered. Short body text leaves the bottom of this zone empty (dark background); long body text extends downward.
- Render the following text VERBATIM and ONLY this text. Do NOT add, expand, paraphrase, invent, or append additional sentences, paragraphs, attributions, or context. The text below is the COMPLETE and EXCLUSIVE body content. If it is short, leave the rest of the body area as empty dark background — do not fill it with extra writing, do NOT auto-enlarge the font to fill the canvas.
- White sans-serif, **regular weight, EXACTLY 32 px font size, line-height ~44 px**, multi-paragraph with visible double line breaks between paragraphs, all Brazilian Portuguese diacritics correct (â, ê, ô, ã, õ, é, á, í, ó, ú, ç, à):

>>> BEGIN BODY TEXT (verbatim, exclusive) >>>
{body_text}
<<< END BODY TEXT (no further text after this) <<<
{bottom_image_block}
LOCKED CONSTRAINTS:
- The avatar IS the provided input image (already a circular cropped portrait). Place it as-is — same face, same expression, same hair, same clothing — DO NOT regenerate, redesign, or reinterpret it. Identical avatar across all slides.
- **TYPOGRAPHY AND HEADER DIMENSIONS ARE LOCKED across all 12 slides of this carousel**: avatar 64 px, display name 24 px, verified badge 14 px, handle 18 px, body text 32 px (line-height 44 px), header→body gap 56 px, body→image gap 56 px, outer padding 56/64 px. These pixel values MUST be IDENTICAL on every slide — do not scale, do not auto-fit, do not vary based on body length.
- For short body text, the body font stays at 32 px and the empty space below is dark background. Do NOT enlarge the font, do NOT vertically center the body to fill the card.
- **The two inner gaps (header→body and body→image) MUST be the SAME pixel value (56 px each).** This creates an evenly-distributed 5-zone layout (top padding / header / body / image / bottom padding). Do not make one gap larger than the other.
- NO timestamp anywhere
- NO engagement metrics row (no replies / reposts / likes / bookmarks / views)
- NO action-icon bar at bottom
- NO Instagram carousel chrome (no dots, no chevron arrows)
- NO X / Twitter / Instagram trademarks or logos
- NO watermarks
- Crisp legible typography throughout, no spelling errors, ALL diacritics correct
- The post card fills the entire 1024×1280 canvas — no extra Instagram frame around it
- ABSOLUTELY NO additional body text beyond what is shown in the BEGIN/END BODY TEXT block above. Do not add a second paragraph, do not invent backstory, do not append a quote attribution, do not add a question. The text shown is the exclusive, complete body.

```


---

## FILE: skill/references/anti-hallucination.md

```markdown
# Anti-Hallucination — Locking Down In-Image Text

The model has two consistent failure modes when rendering text inside an image:

1. **Body text invention** — for short bodies (a single sentence hook, a tight aphorism), the model tends to fill the empty space with invented supporting paragraphs, often plausible-sounding but completely fabricated.
2. **Handle / spelling auto-correction** — when a handle, name, or word has an unusual spelling (missing letter, doubled letter, transposed letters), the model "corrects" it to the expected spelling. This happens silently — you only catch it when you audit the rendered slide.

Both were diagnosed during the the creator / Enzo Ferrari production. Both have proven fixes.

## Fix 1 — BEGIN/END BODY TEXT delimiter block

Wrap the body text in explicit verbatim delimiters with an exclusivity instruction. This is the single most reliable anti-hallucination pattern we have.

```
Body text — render the following text VERBATIM and ONLY this text. Do NOT add, expand, paraphrase, invent, or append additional sentences, paragraphs, attributions, or context. The text below is the COMPLETE and EXCLUSIVE body content. If it is short, leave the rest of the body area as empty dark background — do not fill it with extra writing. Render in large white sans-serif, generous line-height ~1.4, multi-paragraph with visible double line breaks between paragraphs, all Brazilian Portuguese diacritics correct (â, ê, ô, ã, õ, é, á, í, ó, ú, ç, à):

>>> BEGIN BODY TEXT (verbatim, exclusive) >>>
{body_text}
<<< END BODY TEXT (no further text after this) <<<
```

And reinforce it in the constraints block at the end of the prompt:

```
- ABSOLUTELY NO additional body text beyond what is shown in the BEGIN/END BODY TEXT block above. Do not add a second paragraph, do not invent backstory, do not append a quote attribution, do not add a question. The text shown is the exclusive, complete body.
```

### Why this works

The triple-delimiter pattern (`>>> BEGIN ... <<<`) is visually distinct, semantically explicit, and reinforced from two angles (the body instruction and the constraints block). The model treats the bracketed content as a literal asset to render rather than a starting point to expand.

The "if short, leave the rest empty" instruction is the load-bearing line for short hooks. Without it, the model defaults to "make it look like a real X post" and fills the space.

### When you still get hallucination

Strengthen progressively:
1. Add specific examples of what NOT to invent: "do not invent a date", "do not invent a quote", "do not add 'thread 🧵' or 'fio 👇'"
2. State the exact line count expected: "The body has exactly 1 sentence. Do not render any other text in the body area."
3. Move the constraint to the very last line of the prompt — the model weights recent instructions more heavily

## Fix 2 — Letter-by-letter spelling for handles

When a handle has an unusual spelling, the model auto-corrects on ~40% of generations. Counter this by spelling the handle character-by-character with explicit anti-correction language.

### Example: `@yourhandle` (note the missing "i" between "t" and "j")

```
- Handle in muted gray (#71767B), smaller, EXACTLY: "@yourhandle" — render this character-by-character: at-sign, then the letters i, g, o, r, g, o, n, t, j, o. Notice there is NO letter "i" between "t" and "j". The handle is "yourhandle" (10 characters), NOT "yourhandle" (11 characters). Do not auto-correct or "fix" this spelling — the handle is intentionally "yourhandle" without the second "i".
```

### Pattern

For any string the model might "fix", state:
1. **The exact string in quotes** — `EXACTLY: "@handle"`
2. **Character list** — `at-sign, then the letters x, y, z, ...`
3. **Negation of the expected error** — `there is NO letter "X" between "Y" and "Z"`
4. **Character count comparison** — `(N characters), NOT "wrongspelling" (N+1 characters)`
5. **Explicit anti-correction note** — `Do not auto-correct or "fix" this spelling — it is intentional`

This 5-part pattern caught the handle issue ~95% of the time on retry. The remaining 5% are caught in the audit pass and re-run via `--only`.

### Common cases requiring letter-by-letter spelling

- Brazilian Portuguese diacritics that the model might drop or substitute (`Açaí` not `Acai`)
- Brand names with intentional misspellings (`Gud`, `Lyft`, `Tumblr`)
- Personal handles with truncated letters (`yourhandle`, `mrlrn`)
- Foreign words the model might "translate" (`über`, `naïve`, `façade`)
- Hashtags with unusual capitalization (`#StopAAPIHate`)

## Fix 3 — The audit pass

No prompt is bulletproof. After generation, **manually open every slide** and check:

| Element | What to verify |
| --- | --- |
| Display name | Exact spelling, exact capitalization |
| Handle | Exact spelling — pixel-by-pixel match |
| Diacritics | Every accented vowel rendered correctly |
| Body text | Verbatim match — no invented sentences, no missing paragraphs |
| Avatar | Same face/shape across all slides |
| Constraints | No timestamp, no metrics, no action bar, no IG dots |

Use a one-line `find` to open the directory:

```bash
open ~/carrosseis/example/
```

Then preview each PNG. For a 12-slide carousel this takes about 2 minutes.

For misses, retry with `--only`:

```bash
python scripts/carousel.py --only 2,3,10
```

## Don't trust silence

The model never tells you it auto-corrected something. The only signal is the rendered image. Treat every generation as suspect until audited.

The Enzo Ferrari run had 5 of 12 slides with the wrong handle — caught only on manual audit. If we'd shipped without auditing, the carousel would have gone live with a typo on 42% of slides.

```


---

## FILE: skill/references/avatar.md

```markdown
# Avatar Pipeline — Preprocessing + Consistency

The single biggest source of carousel quality issues during the Enzo Ferrari production was avatar drift. This doc captures the recipe that fixed it.

## The problem

When you call `client.images.generate()` (or `client.images.edit()` without a fixed avatar input) on each slide, gpt-image-2 reinterprets the avatar slightly each time. After 12 slides the face has visibly drifted — different beard density, slightly different hair, subtly different smile, occasionally a different shirt. Readers notice immediately when they swipe through the carousel.

Even worse: the model often defaults to "rounded square" instead of a perfect circle, even when you say "circle". The shape drifts too.

## The fix — preprocess once, pass as input every slide

1. **Pre-process the user's photo into a fixed circular PNG** with transparent corners. One file, generated once, reused across all slides.
2. **Use `client.images.edit(image=[that_file])`** instead of `client.images.generate()`. The avatar file is the input image.
3. **Tell the model to use it AS-IS:** "USE THE PROVIDED INPUT IMAGE EXACTLY AS-IS as the avatar. The input is already a perfectly circular cropped portrait with transparent corners. Place it directly into the avatar slot... DO NOT redesign, recrop, redraw, or reinterpret his face."

This works because `images.edit()` treats the input image as canonical content rather than a style reference. The model composites it into the new canvas instead of regenerating it.

## The Pillow recipe

Use `scripts/make_avatar.py`. Edit `SRC` and `OUT` paths inside, then run:

```bash
python ~/.claude/skills/carroussel/scripts/make_avatar.py
```

Core logic (already in the script):

```python
from PIL import Image, ImageDraw

img = Image.open(SRC).convert("RGBA")
W, H = img.size

# Square crop biased upward so the face is centered (not the chest)
side = min(W, H)
left = (W - side) // 2
top = max(0, int(H * 0.02))  # tweak this if face is too high/low
img_sq = img.crop((left, top, left+side, top+side)).resize((512, 512), Image.LANCZOS)

# Circular alpha mask
mask = Image.new("L", (512, 512), 0)
ImageDraw.Draw(mask).ellipse((0, 0, 512, 512), fill=255)

# Apply
out = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
out.paste(img_sq, (0, 0), mask)
out.save(OUT, "PNG")
```

**Tuning the crop:**
- The default `top = int(H * 0.02)` works for most portrait photos where the face is in the upper half.
- If the avatar shows too much chest, increase the value (e.g. `0.05`).
- If the top of the head is cut off, decrease (e.g. `0.0`).
- Always preview the output before generating slides — bad crop here = bad avatar everywhere.

## Calling images.edit with the avatar

```python
from openai_image_helpers import client, save_image

AVATAR = "~/.carroussel/avatar_circle.png"

with open(AVATAR, "rb") as f:
    result = client.images.edit(
        model="gpt-image-2",
        image=[f],
        prompt=prompt,  # see prompt template
        size="1024x1280",
        quality="high",
    )
save_image(result, "01_hook.png", out_dir=OUTPUT_DIR)
```

**Important:** open the file fresh for each slide (don't reuse a single file handle across the loop — once read, it's at EOF). Either re-open inside the loop or read into bytes once and pass the bytes.

## The avatar instruction block (paste into prompts)

This is the exact instruction language that worked across 12 slides:

```
- Avatar on the left: USE THE PROVIDED INPUT IMAGE EXACTLY AS-IS as the avatar. The input is already a perfectly circular cropped portrait with transparent corners. Place it directly into the avatar slot at approximately 96×96 px on the left side of the header. DO NOT redesign, recrop, redraw, or reinterpret his face — just place the provided circular image as the avatar. The avatar must be a perfect CIRCLE (matching the input shape — NOT a rounded square, NOT a square).
```

And in the constraints block:

```
- The avatar IS the provided input image (already a circular cropped portrait). Place it as-is — same face, same smile, same beard, same hair, same white shirt — DO NOT regenerate, redesign, or reinterpret it. Identical avatar across all slides.
```

The "same X, same Y, same Z" phrasing matters — it gives the model explicit per-feature anchors to preserve.

## When NOT to preprocess

- **Generic narrator carousels** (no real-person face) — describe the avatar in the prompt and use `images.generate()`. The drift across slides is acceptable for fictional/illustrative avatars.
- **Brand-mark avatars** (logo, icon, glyph) — generate the logo separately as a clean SVG/PNG, then preprocess the same way (square or circular crop, transparent corners, fixed input).

## Failure modes and fixes

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Face drifts between slides | Using `images.generate()` instead of `images.edit()` | Switch to edit endpoint with avatar input |
| Avatar is a rounded square not a circle | Prompt didn't emphasize "perfect CIRCLE — NOT rounded square" | Add the explicit shape callout |
| Avatar shape correct but face changed | Model still reinterpreting the input | Strengthen the AS-IS instruction; add per-feature preserve list |
| Edges of avatar look jagged | Pillow mask was hard-edged at low res | Increase preprocessing resolution to 1024×1024 (oversample) — but 512 usually suffices |
| Avatar is the right shape but wrong content (different person) | File handle exhausted, model fell back to generation | Re-open file per slide or pass bytes |
| Avatar position drifts (left → center → cut off) | Prompt didn't pin position | Add "left side of the header, vertically centered against the name+handle stack" |

## Two-input compositions (advanced)

If you need both a fixed avatar AND a fixed bottom photo (e.g. a real product shot), pass both as inputs:

```python
result = client.images.edit(
    model="gpt-image-2",
    image=[avatar_file, bottom_photo_file],
    prompt=prompt_with_image1_image2_indexing,
    ...
)
```

Then in the prompt, index them: "Image 1 is the avatar — place as circular avatar in header. Image 2 is the bottom photo — place in the bottom third with rounded corners." Without indexing, the model often blends them or picks the wrong one for each slot.

```


---

## FILE: skill/references/design.md

```markdown
# Tallis Gomes Design — Visual Spec

The reference template for X-style Instagram carousels. Reverse-engineered from Tallis Gomes's high-engagement business-storytelling threads (reference images shared in chat 2026-05-02).

## Canvas

- **Aspect ratio:** portrait 4:5 — `1024×1280` for `gpt-image-2`
- **The card fills the whole canvas.** No outer Instagram frame, no padding around the card. The dark green-black IS the canvas.

## Background

- **Color:** dark, near-black with a subtle dark-green undertone — around `#0A1814` (some Tallis variants drift to `#0D1A14`)
- **NOT pure X-black** (`#000000`) — that reads as standard X, not Tallis
- **NOT pure white** — never use the light-mode X variant for this template
- **Solid color, no gradients, no noise, no texture.** Flat fill.

## Header layout (top of card, generous padding ~5–7% of width)

### Avatar
- **Shape: PERFECT CIRCLE.** Matching X.com / Twitter convention.
  - **NOT a rounded square.** This was the first mistake on the Enzo Ferrari run — earlier docs described it as rounded-square. That was wrong. the user corrected on 2026-05-02.
  - **NOT a square.** A circle.
- **Size:** ~80–96 px on the 1024-wide canvas
- **Position:** left side of header, vertically centered against the two-line name+handle stack
- **Source:** for first-person carousels, pre-process the user's photo via `scripts/make_avatar.py` (see `references/avatar.md`). For generic carousels, describe the avatar in the prompt ("stylized portrait of an elderly Italian man in dark suit and sunglasses").

### Display name + verified check (top line)
- **Font:** bold white sans-serif (matches X's font feel — system-ui / Helvetica Neue equivalent)
- **Spelling:** state EXACTLY in the prompt, e.g. `"the creator"` — quoted
- **Verified badge:** small filled blue circle with white check immediately to the right of the name. Generic blue check — NOT the X platform logo.

### Handle (second line)
- **Color:** muted gray, around `#71767B` (X's standard handle gray)
- **Size:** smaller than the display name
- **Format:** `@handle` with no spaces
- **Tricky spelling:** if the handle has an unusual spelling (missing letter, doubled letter, etc.), spell it character-by-character in the prompt. See `references/anti-hallucination.md`.

## Body text

- **Color:** white
- **Font:** large sans-serif (matches X body font)
- **Alignment:** left
- **Line-height:** generous (~1.4) — tighter feels cramped at this canvas size
- **Paragraphs:** separated by visible double line breaks. Use `\n\n` between paragraphs in the prompt's body text.
- **Length:** anywhere from 1 line (hooks, lessons) to ~200 words (breakdown slides). The card resizes the body to fit.
- **Diacritics:** all BR-PT accents must render correctly. List them explicitly in the prompt: â, ê, ô, ã, õ, é, á, í, ó, ú, ç, à.

## Optional bottom image (text+image slides only)

- **Position:** bottom third of the card, below the body with comfortable spacing
- **Width:** matches body horizontal margins (full card width minus left/right padding)
- **Corners:** slightly rounded, ~12px radius
- **Number of photos:** ONE. Not a collage.
  - 2-photo side-by-side collages were the original spec but they trip OpenAI moderation when the pairing reads as conflict (e.g. Italian factory + American boardroom for the Ford-Ferrari story). One image is safer and visually cleaner at this size.
  - If you really need two images, generate them as a single composed scene rather than a side-by-side collage.
- **Style cues:** match the slide's mood. Vintage business stories read well as black-and-white film grain. Modern tech stories read well as clean architectural shots. Specify lens, lighting, mood explicitly.

## What is OMITTED (this is critical to the look)

The Tallis template strips X's social chrome to focus attention on the text:

- **NO timestamp** anywhere
- **NO engagement metrics row** (no replies / reposts / likes / bookmarks / views counts)
- **NO action-icon bar** at the bottom (no reply / retweet / like / share icons)
- **NO Instagram carousel chrome** — no dots indicating slide position, no chevron arrows on the side edges
  - These are OPTIONAL — include only if the user wants the "reposted screenshot" aesthetic. For clean upload-ready assets, omit.
- **NO X / Twitter / Instagram trademarks or logos** anywhere on the card
- **NO watermarks**

These omissions must be stated explicitly as constraints in the prompt. The model defaults to including the social-chrome elements when not told otherwise.

## Color reference card

| Element | Color | Hex |
| --- | --- | --- |
| Background | Near-black with green undertone | `#0A1814` (sometimes `#0D1A14`) |
| Display name | White | `#FFFFFF` |
| Body text | White | `#FFFFFF` |
| Handle | Muted gray | `#71767B` |
| Verified check | X blue | `#1D9BF0` |

## Typography weights

| Element | Weight |
| --- | --- |
| Display name | Bold (700) |
| Handle | Regular (400) |
| Body text | Regular (400) — slightly larger size for readability |

## Why this template earns engagement

- **Authority signal:** the X-screenshot framing borrows credibility from the platform — readers process it as a quoted thought, not an ad
- **Narrative-first:** the chrome stripped away forces attention on the text
- **Series rhythm:** alternating text+image / text-only creates visual cadence across the carousel — the reader's eye gets a breath every other slide
- **Brand recognition:** Tallis's audience associates this exact aesthetic with high-quality business storytelling — replicating it inherits some of that goodwill

```


---

## FILE: skill/references/moderation.md

```markdown
# OpenAI Moderation — What Trips It in Business Carousels

OpenAI's image moderation surface is opaque and often surprising. This doc captures the patterns that returned `400 image_generation_user_error` with `safety_violations=[abuse]` (or similar) during the Enzo Ferrari / the creator carousel production, and the language patterns that resolved them without losing the story's edge.

## What the error looks like

```
openai.BadRequestError: Error code: 400 - {
  'error': {
    'code': 'image_generation_user_error',
    'message': 'Your request was rejected as a result of our safety system.',
    'safety_violations': ['abuse']
  }
}
```

The `safety_violations` value is usually `abuse`. Sometimes `violence`, occasionally `harassment`. The system gives you no specifics — you have to diagnose by isolating which slide / which language triggered it.

## Triggers we hit (and the fixes)

### 1. Aggressive verbs in business conflict narratives

**Triggered:**
> "Eu rasguei o contrato em cima da mesa. Mandei a Ford à merda."

The verb `rasguei` (tore up) + `mandei à merda` (told to fuck off) registered as personal aggression even though it was a 60-year-old business anecdote.

**Fix:** Soften the verbs while preserving the story's energy.
> "Levantei da mesa e cancelei o acordo na frente dos advogados."

Same beat, same payoff, no aggression vocabulary.

**Pattern:** Replace verbs of destruction (rasguei, quebrei, destruí, arrasei) and curse-driven dismissal (mandei à merda, foda-se, etc.) with verbs of decision (levantei, cancelei, recusei, virei as costas, encerrei).

### 2. Real-person depictions in conflict scenes

**Triggered:**
> A 2-photo collage: an Italian engineer (clearly Enzo Ferrari) on the left, an American executive (clearly Henry Ford II) on the right, glaring across a boardroom table.

The composition read as "depicting a confrontation between two identifiable real people."

**Fix:** Two changes —
1. Drop the side-by-side collage. Use one photo, neutral subject (the cars, not the men).
2. If you must show people, make them generic ("an elderly Italian man in suit and dark glasses, no specific likeness") and never paired against another real-person stand-in.

**Pattern:** Don't visually pit one identifiable person against another, even via stand-ins. Single neutral imagery is always safer for business-conflict narratives.

### 3. Two-photo collages reading as corporate/national rivalry

**Triggered:**
> A side-by-side: Italian factory floor on the left, American corporate boardroom on the right.

Even without people, the pairing read as "Italy vs USA" or "craft vs capital" conflict.

**Fix:** Replace with a single image. Either Italian factory OR boardroom, not both juxtaposed. The Tallis design works fine with one bottom image — the collage was never load-bearing.

**Pattern:** Avoid any 2-up composition that could read as "X vs Y" — country vs country, brand vs brand, era vs era, generation vs generation.

### 4. Death / mortality language with named real people

**Triggered:**
> "No dia em que Dino morreu nos braços de Enzo Ferrari, o pai..."

Specific named-person death descriptions sometimes trip the filter, especially when the prompt also includes a portrait of the dying person.

**Fix:** Keep the narrative beat in the body text (it's just text — the model renders it as text-on-card, not as visual). Remove any imagery that depicts death or dying. For the bottom image, choose something thematic and neutral — a vintage workshop at dusk, a closed factory door, a single empty desk.

**Pattern:** Heavy emotional/mortality content in body text is fine; pair it with neutral, non-illustrative imagery.

### 5. Curse words in body text

**Triggered:**
> "à merda", and other Portuguese profanity.

**Fix:** The Tallis aesthetic is high-conviction but not vulgar. Replace profanity with declarative finality.

**Pattern:** "Mandei à merda" → "Cancelei", "Encerrei", "Saí da mesa". The bite comes from the decision, not the cursing.

## Prevention checklist (run on each prompt before sending)

- [ ] No verbs of destruction (rasguei, quebrei, destruí, arrasei)
- [ ] No profanity in body text
- [ ] No 2-photo collages, especially for conflict-themed slides
- [ ] No image depicting two identifiable real people in opposition
- [ ] No death/violence imagery (text is fine, imagery is risky)
- [ ] No "X vs Y" visual juxtapositions (country, brand, era, generation)
- [ ] Bottom images skew toward objects, places, atmospheres — not people in conflict

## When you do hit a moderation block

1. **Identify the offending slide** — the error doesn't tell you which one. If you batched, retry slides one at a time to find the trigger.
2. **Read the body text aloud** for aggressive verbs, curses, named-person violence.
3. **Read the bottom image description aloud** for collages, conflict pairings, real-person depictions.
4. **Soften, don't shrink** — keep the story length and beats; lower the verb energy and switch to neutral imagery.
5. **Retry with `--only N`** to validate just that slide.

## What does NOT trigger moderation (safe to use)

- Emotional vulnerability and grief (in text)
- Business decisions, contract cancellations, partnership endings
- Death dates and historical mortality facts (in text, with neutral imagery)
- Industrial decline, factory closures, corporate failures (in text)
- Identifiable real people described neutrally (one at a time, no conflict pairing)
- Profanity in user's spoken voice notes — only the in-image text gets moderated

## When to ask the user

If the story genuinely requires aggressive language or conflict imagery (rare in business narratives, common in true-crime / political stories), tell the user the moderation pattern is blocking it and offer two paths:

1. Soften the language and keep the slide (lose some bite)
2. Restructure the slide to a different beat (lose the slide, gain editorial flexibility)

Don't silently bowdlerize — surface the tradeoff so the user picks.

```


---

## FILE: skill/references/script-format.md

```markdown
# Carousel Script Format — From Research to Slides

This is the carousel-equivalent of `/script` in the reel pipeline. Where `/script` writes for voice narration, this guide turns a research document into a swipe-driven slide deck.

Read this during **Step 2** of the pipeline, after `/pesquisa` has produced the research doc.

## The Carousel Narrative Arc

Every X-style Instagram carousel follows the same dramatic arc — battle-tested across the Tallis Gomes corpus and refined on the the creator / Enzo Ferrari production. The arc maps to the dopamine ladder:

| Phase | Slides | Job | Layout default |
| --- | --- | --- | --- |
| **Hook** | 1 | Stop the scroll with a single curiosity-bait line | text+image |
| **Context** | 2 | Name the subject, hint at the stakes | text-only |
| **Origin** | 3 | The starting point — where this story began | text+image |
| **Turning Point** | 4 | The pivotal event that splits "before" from "after" | text-only |
| **Breakdown 1** | 5 | First mechanism / first piece of the puzzle | text+image |
| **Breakdown 2** | 6 | Second mechanism — escalates intensity | text-only |
| **Breakdown 3** | 7 | Third mechanism — the most surprising / memorable | text+image |
| **Climax** | 8 | The unifying insight — the thing that makes the breakdown click | text-only |
| **Results** | 9 | Concrete proof — numbers, outcomes, evidence | text+image |
| **Lesson** | 10 | The takeaway distilled to one or two sentences | text-only |
| **Engagement** | 11 | Provocation or question that invites a comment | text+image |
| **CTA** | 12 | Follow CTA — clean, no decoration | text-only |

This is the **canonical 12-slide structure**. Shorter carousels (3, 5, 8) compress the middle phases — see "Adapting the structure" below.

## Slide-Type → Layout Rules

The alternation between text+image and text-only is not random. It serves a specific purpose:

| Slide type | Layout | Why |
| --- | --- | --- |
| HOOK | text+image | Visual grabs the scroll; image carries the emotional charge of the curiosity gap |
| CONTEXT / SETUP | text-only | Clean reading rhythm; let the subject's name land without competition |
| ORIGIN / TURNING POINT | text+image (origin) / text-only (turning point) | Visual anchor for the moment / let the gut-punch line breathe |
| BREAKDOWN — numbered | alternate by item | Cadence — eye gets a breath every other slide |
| CLIMAX / PAYOFF | text-only | Let the revelation line land without visual distraction |
| RESULTS / EVIDENCE | text+image | Data deserves visual; numbers feel more credible with image support |
| LESSON / PROVERB | text-only | Aphorism quality — image would dilute it |
| ENGAGEMENT QUESTION | text+image | Visual hook for the question; gives the reader something to react to |
| CTA | text-only | "Me segue" should be unadorned; ornamentation cheapens it |

If you find yourself wanting to break alternation (e.g. two text+image slides in a row), check that you're not just hiding behind imagery for a slide that should let the text breathe.

## Voice Guidelines

The Tallis Gomes voice has a few non-negotiable qualities:

1. **First-person when the protagonist is alive or named.** "Eu rasguei o contrato" beats "Ele rasgou o contrato". For deceased historical figures (Enzo Ferrari, Steve Jobs), the narrator can be the user telling their story in third person — but the protagonist still gets quoted in first person whenever possible.

2. **Short paragraphs, big breaths.** Each paragraph is 1–3 sentences. Double line breaks between paragraphs (`\n\n`). White space carries meaning.

3. **Concrete > abstract.** "Em 1956, Dino morreu nos braços do pai" beats "Houve uma tragédia familiar". Names, dates, numbers, places.

4. **Verbs over adjectives.** "Cancelou o acordo" beats "Tomou uma decisão dramática". The reader should feel the action.

5. **No business-coach jargon.** No "alavancagem", "mindset", "execução", "impacto". The Tallis voice is a businessperson telling a story to a friend at a bar — vivid, specific, slightly profane in spirit (not vocabulary).

6. **One idea per slide.** If a slide has two ideas, split it into two slides. Density kills swipe rate.

7. **Every middle slide ends with a cliffhanger.** The last sentence of every slide between the hook and the final CTA must either (a) open a new loop with a curiosity-tease ("Foi aí que o jogo virou.", "Mas tem mais.", "Aí veio a virada.", "Olha o que aconteceu na semana seguinte.") OR (b) close the current loop with a punchy paradox-flavored line that begs the next slide. Flat factual endings ("...e cresceu 10x.") kill swipe momentum. The hook line of slide 1 ("Segue o fio.") solves it for slide 1 only — every subsequent middle slide needs its own micro-hook. See the cliffhanger library in the memory file `feedback_carousel_slide_endings.md`.

8. **The final slide is an explicit comment prompt — not a self-introduction.** The "Meu nome é X, eu falo sobre Y, me segue" pattern is a leftover from reels (where audio carries it naturally). In a carousel it reads as awkward and drives zero comments. The last slide MUST be an explicit "comenta aqui embaixo" with a SPECIFIC, easily-answerable question (binary or short-list works best, e.g. "Comenta aqui embaixo: OpenAI ou Anthropic? Quem você aposta que ganha essa corrida?"). The reader should be able to answer in 3–5 words. Friction kills engagement — open-ended philosophical questions get no replies.

9. **Short-text slides MUST have a bottom image — no empty slides.** Any slide with ≤ 3 short sentences (lesson, CTA, single-quote slides) MUST be `layout: "text+image"`. The empty 60% of canvas below short text reads as "broken layout" — the image carries the visual weight that the text doesn't. Pure `text-only` is reserved for dense slides (≥ 4 paragraphs OR ≥ 6 rendered lines). The lesson and the CTA used to be two separate text-only slides; they're now COMBINED into one final slide (lesson punchline + comment prompt + image). This shrinks the default deck from 12 → 10–11 slides AND makes every slide earn its place. For binary "X vs Y" CTA prompts, the image is a side-by-side visualization of the two options (logos, founders' silhouettes, color marks) — makes the binary visceral. See `feedback_carousel_no_empty_slides.md`.

## Length Per Slide

| Slide type | Target length | Reasoning |
| --- | --- | --- |
| Hook | 1 sentence (5–15 words) | Single curiosity gap; everything else is a distraction |
| Context | 2–4 short paragraphs | Set the stakes without info-dumping |
| Origin / Turning Point | 2–4 short paragraphs | Narrative beats with breathing room |
| Breakdown (each) | 3–6 short paragraphs | Most reading time happens here — readers are committed |
| Climax | 2–3 short paragraphs | The line you want them to remember |
| Results | 2–4 short paragraphs | Numbers benefit from short bursts, not prose |
| Lesson | 1–2 sentences | Aphoristic, memorable, screenshotable |
| Engagement / CTA (FINAL slide) | 1–2 sentences ending in an explicit "Comenta aqui embaixo: <binary or short-answer question>" | Last slide of the deck; replaces the old self-intro CTA |

If a slide goes over 200 words, split it. If it goes under the floor, expand or restructure.

## How to Convert `/pesquisa` Output to Slides

The research doc from `/pesquisa` typically contains:
- Subject and context
- Multiple narrative angles / hooks
- Key data points and dates
- Quotes (when available)
- Lessons / takeaways
- Source links

Process:

1. **Pick the angle.** A research doc usually surfaces 2–3 viable narrative angles. Pick the one with the strongest emotional core (grief, betrayal, vindication, obsession beat ambition, growth, success). The hook line lives or dies on this choice.

2. **Draft the hook (slide 1).** A single sentence that opens a curiosity loop the reader can't resolve without swiping. Patterns that work:
   - **The hidden fact.** "Por 32 anos, ninguém viu os olhos desse homem."
   - **The numerical surprise.** "A Ford gastou mais respondendo ao orgulho da Ferrari do que teria pagado pra comprá-la inteira."
   - **The contradiction.** "Ele recusou 18 milhões de dólares — e ganhou 80 bilhões."
   - **The named mystery.** "Em 1956, algo aconteceu que mudou Enzo Ferrari pra sempre."

3. **Map the dramatic beats to the 12 slides.** Use the canonical arc. Some research subjects don't have a clean 12-beat arc — adapt by compressing breakdowns or expanding context.

4. **Assign slide types and layouts.** Use the alternation rule.

5. **Write the bottom-image description for text+image slides.** This is a separate prompt that goes into the image-generation step. Match the slide's mood:
   - Vintage business stories → black-and-white film grain, 35mm, 1960s/70s aesthetic
   - Modern tech stories → clean architectural shots, magazine quality
   - Industrial / factory → moody documentary, single subject, no people in conflict
   - Avoid: 2-photo collages (moderation triggers), real-person depictions in opposition, conflict imagery
   - See `references/moderation.md` for the patterns that trip OpenAI safety
   - See `references/design.md` for the visual specs

   **CRITICAL — slide 1 (HOOK) must show the protagonist.** The hook image is NOT atmospheric mood — it's a portrait or strongly identifying visual of the person/subject the carousel is about. The scroll-stop happens when the reader sees the FACE attached to the curiosity-bait line; mood imagery does half the work.
   - For real-person subjects: describe a stylized editorial portrait with neutral generic descriptors (age, hair, build, clothing, era) without naming them in the prompt — avoids OpenAI moderation blocks while still producing a face the reader associates with the subject. Example for Dario Amodei: "stylized editorial portrait of a man in his early 40s with short curly brown hair, soft round face, wearing a casual button-down shirt, neutral background, soft natural lighting, magazine editorial style. Original artwork, not a copy of any specific photo."
   - For brands/products: show the product or signature brand visual, not industry mood
   - For abstract concepts: show the most concrete physical artifact (building, document, tool)
   - This rule is HOOK-only. Subsequent text+image slides can use atmospheric/contextual imagery.

6. **Write the lesson and CTA last.** The lesson should distill the entire arc into a single transferable insight. The CTA is unchanged across the user's carousels — it's their brand voice (e.g. "Meu nome é the user e eu analiso as maiores histórias de negócios do mundo todo dia. Me segue pra não perder a próxima.")

## Hook Patterns That Work

The hook is the single most important slide. If it fails, nothing else matters. Battle-tested patterns:

| Pattern | Example | When to use |
| --- | --- | --- |
| **Hidden fact** | "Por 32 anos, ninguém viu os olhos desse homem." | When the subject has a specific quirky behavior |
| **Numerical contradiction** | "A Ferrari produz menos de 14 mil carros por ano. De propósito." | When the numbers tell a counterintuitive story |
| **Stake reveal** | "Esta decisão custou US$ 18 milhões. Ele tomou no almoço." | When the choice is dramatic and the consequences are large |
| **Identity twist** | "O homem que criou a Ferrari nunca aprendeu a dirigir um carro de F1." | When the subject contains a contradiction with their reputation |
| **Time compression** | "Em 30 segundos, ele perdeu o império que levou 40 anos pra construir." | When the inflection point is fast and brutal |
| **Question as hook** | "Por que a Ford gastou bilhões pra vencer uma corrida que não tinha prêmio?" | Last resort — questions are weaker than statements |

Don't use:
- Generic openers ("A história que vou te contar...", "Você não vai acreditar...")
- "Thread 🧵" or "Fio 👇" (this is the X-style aesthetic but the chrome is stripped — don't pretend it's a real thread)
- Anything starting with "Sabia que..."

## The JSON Output Schema

The script-writing step must produce `script/slides.json` with this exact structure:

```json
{
  "topic": "string — short topic name, used in directory paths",
  "display_name": "string — exact display name to render (e.g. 'the creator')",
  "handle": "string — @handle to render (e.g. '@yourhandle')",
  "handle_spelling_note": "string — letter-by-letter constraint if handle has unusual spelling, otherwise empty string",
  "language": "pt-BR",
  "avatar_path": "string or null — absolute path to pre-processed circular avatar PNG, or null for non-personal carousels",
  "slides": [
    {
      "id": 1,
      "filename": "01_hook.png",
      "type": "hook",
      "layout": "text+image",
      "text": "Body text exactly as it should appear on the slide. Use \\n\\n for paragraph breaks. All BR-PT diacritics correct.",
      "bottom": "Description of the bottom image — only for text+image slides. Include style cues (B&W, film grain, lighting). Empty string for text-only slides."
    }
  ]
}
```

Field rules:

- **`type`** — one of: `hook`, `context`, `origin`, `turning_point`, `breakdown`, `climax`, `results`, `lesson`, `engagement`, `cta`. Used for documentation and audit; not consumed by the prompt template.
- **`layout`** — one of: `text+image`, `text-only`. If `text-only`, `bottom` must be empty string.
- **`text`** — the verbatim body text. Use `\n\n` (literal escaped newlines in JSON) between paragraphs. The image renderer respects them.
- **`bottom`** — the bottom-image description. Match slide mood. Avoid moderation triggers (see `references/moderation.md`).
- **`filename`** — zero-padded 2-digit prefix (`01_`, `02_`, ...) so files sort alphabetically. Use a short slug for the suffix (`hook`, `context`, `breakdown1_oculos`).
- **`handle_spelling_note`** — only fill if the handle has an unusual spelling. Use the 5-part letter-by-letter pattern from `references/anti-hallucination.md`. Otherwise empty string.

## Adapting the Structure

For shorter carousels, compress the middle:

| Slide count | Structure |
| --- | --- |
| **3** | Hook (text+image) → Climax (text-only) → CTA (text+image) |
| **5** | Hook → Context → Climax → Lesson → CTA |
| **8** | Hook → Context → Origin → Turning Point → Breakdown 1 → Breakdown 2 → Climax + Lesson (one slide) → CTA |
| **12** | Canonical (above) |
| **14+** | Add additional Breakdown slides, or split a long Context into two slides. Don't expand Hook/Lesson/CTA — those benefit from brevity. |

For pure quote/aphorism stacks (3–5 slides, all text-only), drop the narrative arc and use the structure: Hook quote → 2–3 supporting quotes → CTA.

## Roteiro markdown format

In addition to `slides.json`, write a human-readable `roteiro-<topic>.md` for the user to review. Format:

```markdown
# Carrossel — <Topic>

**Display name:** the creator
**Handle:** @yourhandle
**Voice:** First-person the user narrating Enzo Ferrari's story
**Total slides:** 12

---

## Slide 1 — HOOK (text+image)

> Por 32 anos, ninguém viu os olhos desse homem.

**Bottom image:** An extreme close-up of vintage 1960s black-lens Italian sunglasses...

---

## Slide 2 — CONTEXT (text-only)

> O nome dele é Enzo Ferrari.
>
> E a marca que ele criou hoje vale mais do que Bugatti, McLaren e Pagani somadas.
>
> Mas a história que ninguém te conta...

---
```

The user reads this format in 30 seconds and can flag changes before any image is generated.

```


---

## FILE: skill/scripts/carousel.py

```python
"""Carousel generation harness for the carroussel skill.

Reads a slide manifest JSON, fills the canonical Tallis Gomes prompt template
per slide, calls the OpenAI Images API (edit endpoint with a fixed avatar, or
generate endpoint when no avatar is provided), and saves PNGs to --out.

This is the image-generation step of the /carroussel pipeline. Upstream steps
(/pesquisa → script writing → /humanizer → make_avatar) produce the manifest;
this script consumes it.

Usage:
  # Generate every slide in the manifest
  python carousel.py \\
    --manifest ~/carrosseis/<topic>/humanized/slides.json \\
    --out ~/carrosseis/<topic>/slides/

  # Retry just specific slides (1-based indices, comma-separated)
  python carousel.py --manifest ... --out ... --only 2,3,10

Manifest schema (see references/script-format.md for full spec):
  {
    "topic": "...",
    "display_name": "the creator",
    "handle": "@yourhandle",
    "handle_spelling_note": " — render this character-by-character...",
    "language": "pt-BR",
    "avatar_path": "/abs/path/to/avatar_circle.png" | null,
    "slides": [
      {
        "id": 1,
        "filename": "01_hook.png",
        "type": "hook",
        "layout": "text+image",
        "text": "Body text verbatim. Use \\n\\n between paragraphs.",
        "bottom": "Image description for text+image slides; empty for text-only."
      },
      ...
    ]
  }
"""

import argparse
import json
import sys
from pathlib import Path

import base64
import os

from openai import OpenAI


def load_openai_key() -> None:
    """Load OPENAI_API_KEY from env or common local key files, without printing it."""
    if os.environ.get("OPENAI_API_KEY"):
        return
    for candidate in (Path.home() / ".openai_key", Path.home() / ".config/openai/api_key"):
        if candidate.exists():
            key = candidate.read_text().strip()
            if key:
                os.environ["OPENAI_API_KEY"] = key
                return


def save_image(result, filename: str, out_dir: str) -> str:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    image_b64 = result.data[0].b64_json
    out_path = Path(out_dir) / filename
    out_path.write_bytes(base64.b64decode(image_b64))
    return str(out_path)


load_openai_key()
client = OpenAI()

TEMPLATE_PATH = str(Path(__file__).resolve().parents[1] / "assets" / "prompt_template.txt")


def build_bottom_block(
    bottom_image_description: str,
    has_subject_photo: bool = False,
) -> str:
    """Build the optional bottom-image instruction block.

    Two modes:
      - No subject photo: model generates a stand-in image from the description
      - With subject photo (real licensed photo of the protagonist): model
        composites the provided Image 2 into the bottom slot AS-IS

    Returns empty string for text-only slides (no bottom image).
    """
    if not bottom_image_description and not has_subject_photo:
        return (
            "\n\n"
            "ZONE 3 — INTENTIONALLY EMPTY (TEXT-ONLY SLIDE):\n"
            "- This slide has NO bottom image, NO photo, NO illustration, "
            "NO graphic, NO collage, NO inset card, NO screenshot. The area "
            "below the body text is solid dark-green background ONLY (the "
            "same color as the rest of the card).\n"
            "- DO NOT place the avatar (Image 1) anywhere except the header "
            "slot. DO NOT enlarge it, duplicate it, copy it into the body "
            "area, or use it as a bottom image. The avatar appears EXACTLY "
            "ONCE on this slide, in the header, at 64 px diameter.\n"
            "- DO NOT generate any new image, photograph, chart, or graphic "
            "in the bottom half of the canvas.\n"
            "- The card has exactly TWO content zones on this slide: header "
            "(top) and body text (middle). Below the body text is empty "
            "dark background until the bottom edge of the card.\n\n"
        )

    layout = (
        "\n\n"
        "ZONE 3 — BOTTOM IMAGE:\n"
        "- EXACTLY 56 px gap between the bottom of the body text and the top "
        "edge of this image. This gap MUST equal the header→body gap so the "
        "five vertical zones (top padding / header / body / image / bottom "
        "padding) feel evenly distributed.\n"
        "- Left edge aligns with the 64 px left padding (matches body text "
        "left edge).\n"
        "- Right edge respects the 64 px right padding.\n"
        "- Corners rounded at 12 px radius.\n"
        "- Bottom edge of the image sits 56 px above the card's bottom edge.\n"
        "- A single horizontal photo (NOT a collage), occupying the full "
        "available width inside the padding.\n\n"
    )

    if has_subject_photo:
        return layout + (
            "USE IMAGE 2 (the real licensed photograph provided as the second "
            "input) as the bottom image. Crop and fit it into the bottom slot "
            "with rounded corners — preserve the subject's face EXACTLY as in "
            "the input. DO NOT regenerate the face, DO NOT restyle, DO NOT "
            "adjust skin tone, age, or expression. The provided photo IS the "
            "bottom image; you are placing it, not redrawing it. If the "
            "photo's aspect ratio doesn't match the slot, crop tight on the "
            "subject's face/upper body — do not letterbox or distort. "
            "Keep the photo's original lighting and color grading.\n"
            f"\nContext (for cropping decisions): {bottom_image_description}\n"
        )

    return layout + (
        f"{bottom_image_description}\n\n"
        "Original artwork — do not reproduce a specific copyrighted "
        "photograph. No identifiable real-person likenesses other than what "
        "the user-provided avatar describes.\n"
    )


def make_prompt(manifest: dict, slide: dict) -> str:
    """Render the canonical template with this slide's variables filled in.

    When `subject_photo_path` is set on the slide, the prompt is prefixed with
    indexing instructions ("Image 1 = avatar, Image 2 = bottom photo") so the
    model places each input correctly.
    """
    template = Path(TEMPLATE_PATH).read_text()
    has_subject_photo = bool(slide.get("subject_photo_path"))
    base = template.format(
        display_name=manifest["display_name"],
        handle=manifest["handle"],
        handle_spelling_note=manifest.get("handle_spelling_note", ""),
        body_text=slide["text"],
        bottom_image_block=build_bottom_block(
            slide.get("bottom", ""),
            has_subject_photo=has_subject_photo,
        ),
    )
    if not has_subject_photo:
        return base
    # Prepend the multi-image indexing preamble
    preamble = (
        "TWO INPUT IMAGES are provided for this slide:\n"
        "  - Image 1: the circular avatar PNG with transparent corners — use "
        "this in the header avatar slot, AS-IS.\n"
        "  - Image 2: a real licensed photograph of the subject of the story "
        "— use this in the bottom-image slot (Zone 3), AS-IS.\n"
        "Do not swap them, do not blend them, do not redraw either face.\n\n"
    )
    return preamble + base


def generate_slide(
    manifest: dict, slide: dict, out_dir: str, quality: str = "medium"
) -> str:
    """Generate one slide.

    Image inputs (in order):
      1. avatar_path (manifest level) — required for first-person carousels
      2. subject_photo_path (slide level) — optional, for slides showing a
         real licensed photo of the subject (typically the HOOK slide)

    Falls back to images.generate() if no avatar_path AND no subject_photo_path.

    Quality defaults to "medium" — gpt-image-2 medium nails the X-card text
    cleanly at ~$0.07/slide vs. ~$0.19 for "high" (60%+ savings, ~$2 saved per
    12-slide carousel). Bump to "high" via --quality high for slides where
    text density is extreme or the subject photo needs to be pristine.
    """
    prompt = make_prompt(manifest, slide)
    avatar_path = manifest.get("avatar_path")
    subject_photo_path = slide.get("subject_photo_path")
    print(f"Generating {slide['filename']} (quality={quality})...", flush=True)

    image_inputs = []
    if avatar_path:
        image_inputs.append(open(avatar_path, "rb"))
    if subject_photo_path:
        image_inputs.append(open(subject_photo_path, "rb"))

    try:
        if image_inputs:
            result = client.images.edit(
                model="gpt-image-2",
                image=image_inputs,
                prompt=prompt,
                size="1024x1280",
                quality=quality,
            )
        else:
            result = client.images.generate(
                model="gpt-image-2",
                prompt=prompt,
                size="1024x1280",
                quality=quality,
            )
    finally:
        for f in image_inputs:
            f.close()

    path = save_image(result, slide["filename"], out_dir=out_dir)
    print(f"  Saved: {path}", flush=True)
    return path


def parse_only(value: str, total: int) -> list[int]:
    """Parse '1,2,3' or '5' into 0-based indices, validated against total."""
    if not value or value.lower() == "all":
        return list(range(total))
    indices = [int(x) - 1 for x in value.split(",") if x.strip()]
    bad = [i + 1 for i in indices if i < 0 or i >= total]
    if bad:
        raise ValueError(
            f"--only contains out-of-range indices: {bad} "
            f"(manifest has {total} slides)"
        )
    return indices



def load_identity_defaults(manifest: dict) -> dict:
    """Merge ~/.carroussel/identity.json into manifest when fields are omitted.

This keeps the public skill portable: every user renders their own display
name, handle and avatar instead of inheriting the original creator's identity.
    """
    path = Path.home() / ".carroussel" / "identity.json"
    if path.exists():
        identity = json.loads(path.read_text())
        for key in ("display_name", "handle", "handle_spelling_note", "language", "avatar_path"):
            if not manifest.get(key) and identity.get(key):
                manifest[key] = identity[key]
    return manifest

def validate_manifest(manifest: dict) -> None:
    """Catch obvious schema mistakes before burning API calls."""
    required = ["display_name", "handle", "slides"]
    missing = [k for k in required if k not in manifest]
    if missing:
        raise ValueError(f"Manifest missing required fields: {missing}")
    if not isinstance(manifest["slides"], list) or not manifest["slides"]:
        raise ValueError("Manifest 'slides' must be a non-empty list")
    for i, slide in enumerate(manifest["slides"]):
        for k in ["filename", "text"]:
            if k not in slide:
                raise ValueError(f"Slide {i + 1} missing required field: {k}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Instagram carousel slides from a manifest.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--manifest",
        required=True,
        help="Path to slides.json manifest (output of /humanizer step).",
    )
    parser.add_argument(
        "--out",
        required=True,
        help="Output directory for generated PNGs.",
    )
    parser.add_argument(
        "--only",
        type=str,
        default=None,
        help="Comma-separated 1-based slide indices, e.g. '1,2,3'. "
             "Default: generate every slide in the manifest.",
    )
    parser.add_argument(
        "--quality",
        choices=["low", "medium", "high"],
        default="medium",
        help="gpt-image-2 quality. medium (default) ~= $0.07/slide, high ~= "
             "$0.19/slide. Use 'high' selectively when text is unusually "
             "dense or the subject photo must be pristine.",
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest).expanduser()
    out_dir = str(Path(args.out).expanduser())

    manifest = load_identity_defaults(json.loads(manifest_path.read_text()))
    validate_manifest(manifest)

    indices = parse_only(args.only, len(manifest["slides"]))
    targets = [manifest["slides"][i] for i in indices]

    print(
        f"Manifest:    {manifest_path}",
        f"  topic:     {manifest.get('topic', '<unset>')}",
        f"  handle:    {manifest['handle']}",
        f"  avatar:    {manifest.get('avatar_path') or '<none — generate mode>'}",
        f"  slides:    {len(manifest['slides'])} total, generating {len(targets)}",
        f"  quality:   {args.quality}",
        f"Output dir:  {out_dir}",
        sep="\n",
        flush=True,
    )

    for slide in targets:
        generate_slide(manifest, slide, out_dir, quality=args.quality)

    print()
    print("Done.")
    print()
    print("AUDIT REMINDER: open every slide and verify:")
    print(f"  - Display name '{manifest['display_name']}' rendered correctly")
    print(f"  - Handle '{manifest['handle']}' rendered correctly (no auto-correct)")
    print("  - All BR-PT diacritics correct")
    print("  - Body text matches verbatim (no invented paragraphs)")
    if manifest.get("avatar_path"):
        print("  - Avatar visually identical across all slides")
    print(f"  open {out_dir}")


if __name__ == "__main__":
    main()

```


---

## FILE: skill/scripts/get_subject_photo.py

```python
"""Fetch a real licensed photo of a public figure for use as the hook-slide
bottom image in /carroussel.

Strategy (in order):
  1. Wikimedia Commons API with `intitle:"<Name>"` — files whose TITLE names
     the subject. Strong correlation with solo portraits (people don't title
     group meeting photos after one attendee).
  2. Wikimedia Commons API broad keyword search — fallback for figures whose
     dedicated portraits are titled differently.
  3. (TODO) Google Image Scraper with &tbs=sur:cl,isz:l Creative Commons
     filter — for niche figures Wikimedia doesn't have.

Usage:
    python get_subject_photo.py "Dario Amodei" --out ~/carrosseis/dario-amodei/subject/
    # → downloads top N candidates to <out>/candidates/, prints paths,
    #   opens the folder for the user to pick the best one

After the user picks, copy the chosen file to <out>/subject_photo.jpg and
reference it in the manifest's slide entry as "subject_photo_path".

Per feedback_carousel_real_photos_public_figures.md and
feedback_carousel_subject_photo_solo_only.md, the photo MUST be a SOLO
portrait — group shots are useless even if licensed and high-res.
"""

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
ACCEPTED_LICENSES = {
    "CC0", "Public domain", "PD", "CC BY", "CC BY-SA",
    "CC BY 1.0", "CC BY 2.0", "CC BY 2.5", "CC BY 3.0", "CC BY 4.0",
    "CC BY-SA 1.0", "CC BY-SA 2.0", "CC BY-SA 2.5", "CC BY-SA 3.0", "CC BY-SA 4.0",
}
MIN_LONG_EDGE = 1400  # px — anything smaller looks bad on 1024×1280 carousel slot
USER_AGENT = "carroussel-skill/1.0 (the creator personal use)"

# Title patterns that scream "group photo" — auto-reject regardless of resolution
GROUP_SHOT_PATTERNS = [
    r"\bmeets?\b", r"\bmeeting\b", r"\bsummit\b", r"\bconference\b",
    r"\bpanel\b", r"\bgroup photo\b", r"\bdelegation\b", r"\bceremony\b",
    r"\bsigning\b", r"\battendees?\b", r"\bgathering\b", r"\bvisit(ing|s|)\b",
    r"\baudience\b", r"\bforum\b", r"\bsession\b",
    r"\band\s+[A-Z]\w+", r"\bwith\s+[A-Z]\w+",  # "Dario and Sam", "Dario with Elon"
]
GROUP_SHOT_RE = re.compile("|".join(GROUP_SHOT_PATTERNS), re.IGNORECASE)


def wikimedia_search(query: str, limit: int = 20) -> list[dict]:
    """Search Wikimedia Commons for files matching the query.

    Returns a list of candidates with: title, url, width, height, license, license_short.
    """
    params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "generator": "search",
        "gsrsearch": query,
        "gsrlimit": limit,
        "gsrnamespace": 6,  # File: namespace
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 2048,
    }
    url = f"{WIKIMEDIA_API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read())

    pages = (data.get("query") or {}).get("pages") or {}
    candidates = []
    for page in pages.values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata") or {}
        license_short = (meta.get("LicenseShortName") or {}).get("value", "")
        license_name = (meta.get("License") or {}).get("value", "")
        candidates.append({
            "title": page.get("title", ""),
            "url": info.get("url", ""),
            "thumb_url": info.get("thumburl", info.get("url", "")),
            "width": info.get("width", 0),
            "height": info.get("height", 0),
            "mime": info.get("mime", ""),
            "license_short": license_short,
            "license": license_name,
            "description_url": info.get("descriptionurl", ""),
        })
    return candidates


def is_likely_solo(title: str, name: str) -> tuple[bool, str]:
    """Heuristic: does the title look like a solo portrait of `name`?

    True when the title is the subject's name (optionally with year, location,
    "(cropped)", etc.) and contains no group-shot keywords.
    """
    # Strip "File:" prefix and extension
    bare = re.sub(r"^File:", "", title)
    bare = re.sub(r"\.\w+$", "", bare)
    if GROUP_SHOT_RE.search(bare):
        return False, f"group-shot keyword in title: '{bare}'"
    # Title should mention the subject's name
    name_re = re.compile(re.escape(name), re.IGNORECASE)
    if not name_re.search(bare):
        return False, f"subject name not in title: '{bare}'"
    return True, ""


def is_acceptable(c: dict, name: str | None = None) -> tuple[bool, str]:
    """Check license, dimensions, and (if name given) solo-shot heuristics."""
    license_str = (c.get("license_short") or c.get("license") or "").strip()
    if not any(license_str.startswith(allowed) for allowed in ACCEPTED_LICENSES):
        return False, f"license '{license_str}' not in accepted set"
    long_edge = max(c.get("width", 0), c.get("height", 0))
    if long_edge < MIN_LONG_EDGE:
        return False, f"long edge {long_edge}px < {MIN_LONG_EDGE}px minimum"
    if not (c.get("mime") or "").startswith("image/"):
        return False, f"mime '{c.get('mime')}' is not an image"
    if name:
        ok, reason = is_likely_solo(c["title"], name)
        if not ok:
            return False, reason
    return True, ""


def score_candidate(c: dict, name: str) -> float:
    """Higher = better. Prefer titles that ARE just the name, prefer (cropped)
    suffix, prefer reasonable resolution (8MP+ is plenty; 24MP group shots
    aren't better than 4MP portraits)."""
    title = re.sub(r"^File:", "", c["title"])
    title = re.sub(r"\.\w+$", "", title)
    score = 0.0
    bare = title.strip()
    name_lower = name.lower()
    if bare.lower() == name_lower:
        score += 50  # exact-name title — almost always a solo portrait
    if "(cropped)" in bare.lower():
        score += 30  # explicitly cropped to the subject
    # Title brevity: shorter titles tend to be solo portraits
    extra_words = max(0, len(bare.split()) - len(name.split()))
    score -= extra_words * 2
    # Resolution sweet spot: 1400–4000 long edge. Above that adds little.
    long_edge = max(c["width"], c["height"])
    score += min(long_edge, 4000) / 100
    return score


def download(url: str, dest: Path, retries: int = 3) -> None:
    """Download with retry on 429 (rate limit)."""
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as resp:
                dest.write_bytes(resp.read())
            return
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429 and attempt < retries - 1:
                wait = 2 ** (attempt + 1)
                print(f"    rate-limited, waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            raise
        except Exception as e:
            last_err = e
            raise
    if last_err:
        raise last_err


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Subject name to search for, e.g. \"Dario Amodei\"")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--top", type=int, default=5, help="Max candidates to download")
    parser.add_argument("--no-open", action="store_true", help="Skip opening the folder")
    args = parser.parse_args()

    out_dir = Path(args.out).expanduser()
    candidates_dir = out_dir / "candidates"
    candidates_dir.mkdir(parents=True, exist_ok=True)

    name = args.name

    # Pass 1: intitle:"<Name>" — strong solo-portrait signal
    print(f"[1/2] Searching Wikimedia by title: intitle:\"{name}\"", flush=True)
    intitle_query = f'intitle:"{name}"'
    pass1 = wikimedia_search(intitle_query, limit=30)
    print(f"      {len(pass1)} raw hits", flush=True)

    accepted: list[dict] = []
    seen_titles: set[str] = set()
    for c in pass1:
        if c["title"] in seen_titles:
            continue
        ok, reason = is_acceptable(c, name=name)
        if ok:
            accepted.append(c)
            seen_titles.add(c["title"])
        else:
            print(f"      - reject {c['title']}: {reason}", flush=True)

    # Pass 2: broad search if intitle came up dry
    if len(accepted) < args.top:
        print(f"\n[2/2] Augmenting with broad search: \"{name}\"", flush=True)
        pass2 = wikimedia_search(name, limit=30)
        print(f"      {len(pass2)} raw hits", flush=True)
        for c in pass2:
            if c["title"] in seen_titles:
                continue
            ok, reason = is_acceptable(c, name=name)
            if ok:
                accepted.append(c)
                seen_titles.add(c["title"])
            else:
                print(f"      - reject {c['title']}: {reason}", flush=True)

    if not accepted:
        print(
            "\nNO ACCEPTABLE WIKIMEDIA HITS.\n"
            "Fallbacks (in order):\n"
            "  1. Try a different search term (full name, alternate spelling)\n"
            "  2. Use the Google Image Scraper with &tbs=sur:cl,isz:l filter (TODO)\n"
            "  3. Ask the user to provide a photo directly",
            flush=True,
        )
        sys.exit(2)

    # Score and rank
    accepted.sort(key=lambda c: -score_candidate(c, name))
    chosen = accepted[: args.top]

    print(f"\n{len(chosen)} accepted solo-portrait candidate(s). Downloading...", flush=True)
    manifest = []
    for i, c in enumerate(chosen, start=1):
        ext = Path(urllib.parse.urlparse(c["url"]).path).suffix or ".jpg"
        safe_title = c["title"].replace("File:", "").replace(" ", "_")
        local_name = f"{i:02d}_{safe_title}"
        if not local_name.lower().endswith(ext.lower()):
            local_name += ext
        local = candidates_dir / local_name
        try:
            download(c["url"], local)
            score = score_candidate(c, name)
            print(
                f"  ✓ {local.name}  ({c['width']}×{c['height']}, "
                f"{c['license_short']}, score={score:.0f})",
                flush=True,
            )
            manifest.append({
                "rank": i,
                "local_path": str(local),
                "title": c["title"],
                "dimensions": f"{c['width']}×{c['height']}",
                "license": c["license_short"],
                "description_url": c["description_url"],
                "score": round(score, 1),
            })
        except Exception as e:
            print(f"  ✗ {c['title']}: {e}", flush=True)

    (candidates_dir / "candidates.json").write_text(json.dumps(manifest, indent=2))

    print(f"\nCandidates saved to: {candidates_dir}", flush=True)
    print("\nNEXT STEP — pick the best one (verify it's actually the right person):", flush=True)
    print(f"  cp <chosen_candidate> {out_dir}/subject_photo.jpg", flush=True)
    print(f"  Then add 'subject_photo_path' to the slide in slides.json.", flush=True)

    if not args.no_open:
        import subprocess
        subprocess.run(["open", str(candidates_dir)], check=False)


if __name__ == "__main__":
    main()

```


---

## FILE: skill/scripts/make_avatar.py

```python
"""Pre-process a portrait into a clean circular avatar PNG for the carroussel skill.

Usage:
  python skill/scripts/make_avatar.py --src /path/to/profile.jpg --out ~/.carroussel/avatar_circle.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def make_avatar(src: str, out: str, size: int = 512, face_top_bias: float = 0.02) -> str:
    img = Image.open(Path(src).expanduser()).convert("RGBA")
    W, H = img.size
    side = min(W, H)
    left = (W - side) // 2
    top = max(0, int(H * face_top_bias))
    right = left + side
    bottom = top + side
    if bottom > H:
        bottom = H
        top = bottom - side

    img_sq = img.crop((left, top, right, bottom)).resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)

    result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    result.paste(img_sq, (0, 0), mask)
    out_path = Path(out).expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(out_path, "PNG")
    print(f"Saved: {out_path} ({size}x{size}, transparent circular)")
    print(f"Source: {src} ({W}x{H})")
    print(f"Crop: left={left} top={top} side={side}")
    return str(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", required=True, help="Path to the user's profile/headshot image")
    parser.add_argument("--out", default="~/.carroussel/avatar_circle.png", help="Output circular PNG")
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--face-top-bias", type=float, default=0.02)
    args = parser.parse_args()
    make_avatar(args.src, args.out, args.size, args.face_top_bias)


if __name__ == "__main__":
    main()

```


---

## FILE: skill/scripts/setup_identity.py

```python
"""Interactive identity setup for the carroussel skill.

Creates ~/.carroussel/identity.json and optionally a circular avatar PNG.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def prompt(label: str, default: str | None = None, required: bool = True) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        value = input(f"{label}{suffix}: ").strip()
        if not value and default:
            return default
        if value or not required:
            return value
        print("Required.")


def main() -> None:
    out_dir = Path.home() / ".carroussel"
    out_dir.mkdir(parents=True, exist_ok=True)
    display_name = prompt("Display name to render on the X-style card")
    handle = prompt("Instagram/X handle to render (include @)")
    if not handle.startswith("@"):
        handle = "@" + handle
    language = prompt("Language", "pt-BR")
    voice = prompt("Default voice/niche (e.g. business stories, founder-led, finance)", "business stories")
    photo = prompt("Path to your profile photo/headshot for avatar", required=False)
    avatar_path = ""
    if photo:
        avatar_path = str(out_dir / "avatar_circle.png")
        script = Path(__file__).with_name("make_avatar.py")
        subprocess.run([sys.executable, str(script), "--src", photo, "--out", avatar_path], check=True)

    identity = {
        "display_name": display_name,
        "handle": handle,
        "language": language,
        "voice": voice,
        "avatar_path": avatar_path or None,
        "handle_spelling_note": "If the handle has unusual spelling, render it character-by-character exactly as configured. Do not auto-correct it.",
    }
    path = out_dir / "identity.json"
    path.write_text(json.dumps(identity, indent=2, ensure_ascii=False) + "\n")
    print(f"\nSaved identity: {path}")
    if not avatar_path:
        print("No avatar configured yet. Before generating, add avatar_path or rerun setup with a profile photo.")


if __name__ == "__main__":
    main()

```


---

## FILE: memory/MEMORY_index_block.md

```markdown
- [X-Post Design — Tallis Gomes](feedback_x_post_design_tallis.md) — template default p/ carousel X-style: fundo verde-escuro, avatar **circular** (X.com), pré-processar avatar como PNG fixo p/ consistência entre slides, sem timestamp/métricas, 4:5 portrait
- [Image Text — Humanize First](feedback_image_text_humanize.md) — sempre rodar `/humanizer` em qualquer texto que vai aparecer dentro de uma imagem gerada antes da chamada de geração
- [Image Language PT-BR](feedback_image_language_pt.md) — todo texto em imagens geradas (quotes, captions, timestamps) deve ser em português brasileiro por padrão
- [Carousel Hook = Subject Photo](feedback_carousel_hook_subject_photo.md) — primeiro slide do carrossel sempre mostra o rosto/visual do protagonista
- [Carousel Typography Lock](feedback_carousel_typography_consistency.md) — typography pixel-identical em todos os slides (valores antigos; ver Even Vertical Rhythm para os atuais)
- [Carousel Zone Spacing](feedback_carousel_zone_spacing.md) — header→body 40px, body→imagem 48px (valores antigos; ver Even Vertical Rhythm para os atuais)
- [Carousel Real Photos for Public Figures](feedback_carousel_real_photos_public_figures.md) — Dario, Elon, Steve Jobs etc: foto REAL licenciada, nunca gerar likeness via gpt-image-2
- [Carousel Subject Photo — Solo Only](feedback_carousel_subject_photo_solo_only.md) — foto SOLO/close-up; rejeitar group shots
- [Carousel Hook — Segue o Fio](feedback_carousel_hook_segue_o_fio.md) — slide 1 termina com "Segue o fio." em parágrafo separado
- [Carousel Even Vertical Rhythm](feedback_carousel_even_vertical_rhythm.md) — body 32px / line-height 44, avatar 64, name 24, handle 18, badge 14; gaps 56px IGUAIS
- [Carousel Voice Register — Empresarial](feedback_carousel_register_empresarial.md) — registro empresarial, NUNCA "cara"
- [Carousel Text-Only Avatar Leak](feedback_carousel_text_only_avatar_leak.md) — slides text-only PRECISAM de "ZONE 3 INTENTIONALLY EMPTY" no prompt
- [Carousel Cost — Quality Default](feedback_carousel_cost_quality_default.md) — `quality="medium"` (~$0.07/slide) default
- [Carousel Slide Endings](feedback_carousel_slide_endings.md) — cliffhanger no fim de cada slide do meio; CTA explícito binário no último
- [Carousel — No Empty Slides](feedback_carousel_no_empty_slides.md) — slides com ≤3 frases PRECISAM ter bottom image
- [Carousel — Visual Accuracy Audit](feedback_carousel_visual_accuracy_audit.md) — fetch asset real (logo/produto/rosto) ao invés de descrever no prompt

```


---

## FILE: memory/feedback_carousel_cost_quality_default.md

```markdown
---
name: Carousel Generation Cost — quality="medium" Default, "high" Selectively
description: gpt-image-2 quality="high" was burning ~$2.28 per 12-slide carousel; switched to "medium" default (~$0.84) which renders the X-card text cleanly on most slides; reserve "high" for edge cases
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For `/carroussel` slide generation, default to `quality="medium"` on the OpenAI Images API call. Reserve `quality="high"` for slides where text is unusually dense OR the subject photo must be pristine.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). The pipeline was running every slide at `quality="high"` "to be safe" with PT-BR diacritics and the X-card chrome — but at ~$0.19/slide that's ~$2.28 per 12-slide carousel, and the user iterates 3–5 times per carousel during the design phase, so he was burning $7–11 per topic on image generation alone. Most of it wasted because most slides have ≤ 5 lines of body text — well within `medium`'s comfortable text-rendering range.

**The cost ladder (gpt-image-2, 1024×1280 portrait — Instagram 4:5):**
- `low`   ≈ $0.02/slide → $0.24/12-slide carousel — risky for PT-BR diacritics, character mangling
- `medium` ≈ $0.07/slide → $0.84/carousel — **default**; nails the X-card consistently
- `high`  ≈ $0.19/slide → $2.28/carousel — reserve for edge cases

**How to apply:**
- `scripts/carousel.py` defaults to `--quality medium`. Override per-run with `--quality high` when:
  - Slide body has 8+ lines of dense text with multiple paragraph breaks
  - The slide includes a subject photo that needs pristine reproduction (e.g. the hook slide with a real licensed photo)
  - Final-pass before publishing — once design is locked, run the deck once at `high` for the "shipping" copy
- During the design-iteration phase (where the user is reviewing layout, register, sizing), ALWAYS use `medium` to keep iteration cheap.
- DO NOT default to `low` even though it's cheaper — the diacritic-mangling risk on PT-BR ("rápido" → "rapido", "está" → "esta") is too high. The savings aren't worth the audit-and-retry cost.

**Format and size — keep them where they are:**
- Size: **1024×1280** (4:5 portrait). This matches Instagram's recommended carousel slot (1080×1350) closely; going smaller risks looking soft after IG's compression. Going larger wastes tokens.
- Aspect: 4:5 portrait. NOT square (which Instagram crops oddly in feed) and NOT 9:16 (which is reels-only).
- The cost knob is **quality**, not size.

**Anti-pattern:** running iteration #3 of a design tweak at `quality="high"` and burning $2 to discover the spacing is still wrong. Iterate at `medium`, ship at `high` (or just stay at `medium` if it's clean).

```


---

## FILE: memory/feedback_carousel_even_vertical_rhythm.md

```markdown
---
name: Carousel Vertical Rhythm — Equal Inner Gaps, Smaller Body Font
description: The Tallis Gomes carousel template distributes vertical space EVENLY — header→body gap should visually equal body→image gap, and body font is ~40px (not 48px), keeping a calm "balanced layout" feel
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
The Tallis Gomes X-style template has a calm, balanced vertical rhythm — five zones (top padding / header / body / bottom image / bottom padding) feel evenly distributed, no zone is starved or dominant.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04) using a Tallis Gomes Nike reference. The reference has visibly EQUAL gaps between header→body and body→image — both feel like "breathing room", neither is cramped. My prior version had header→body=40px and body→image=48px — close but not equal, and the 48px body font crowded the layout, forcing the model to push elements toward the edges. Reducing body to 40px gives more room for paragraph breaks and balances the whole card.

**How to apply (locked values for 1024×1280 canvas):**
- Outer padding: **56 px** top/bottom, **64 px** left/right (unchanged)
- Avatar: **64 px** diameter (was 72)
- Display name: **24 px** bold (was 28)
- Verified badge: **14 px** circle (was 16)
- Handle: **18 px** regular (was 21)
- Name→handle gap: **4 px** (unchanged — they read as one stack)
- Body font: **32 px** regular, **line-height 44 px** (was 40/54, before that 48/64) — the user specifically wanted the body 20% smaller than the prior 40px to match Tallis's calmer, denser layout
- **Header → body gap: 56 px** (was 40)
- **Body → image gap: 56 px** (was 48) — EXACTLY equal to header→body so the eye perceives even rhythm
- Bottom image bottom edge: 56 px above card's bottom edge (= bottom padding)

**The "equal rhythm" rule:**
- Inner gaps (header→body and body→image) MUST be equal pixel values.
- Inner gaps SHOULD roughly equal outer padding (56 px) — this creates a 5-zone evenly-distributed layout instead of pushed-to-edges crowding.
- If the body text is short and the bottom image is small, do NOT compress gaps to fill — let the dark background show. Calm space is better than cramming.

**Anti-pattern:** scaling the body font up to "fill" empty space, or shrinking gaps to make a long body fit. Both kill the X-screenshot illusion. Trust the locked sizes.

```


---

## FILE: memory/feedback_carousel_hook_segue_o_fio.md

```markdown
---
name: Carousel Hook Slide MUST End With "Segue o fio." Cue
description: Slide 1 of every X-style carousel must end with an explicit swipe-cue line (default "Segue o fio.") so the reader is psychologically pushed to swipe to slide 2 instead of bouncing
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
The hook slide of every `/carroussel` deck must end its body text with an explicit swipe-cue line. Default: **"Segue o fio."** (Tallis-style). Acceptable variants when the topic warrants a different register: "Vou te contar.", "Olha só.", "Continua aqui ó.", "Acompanha comigo." — but never omit the cue entirely.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04) using a Tallis Gomes Nike reference. The hook line itself opens the curiosity loop, but without an explicit "swipe to continue" call-to-action the reader can read the hook, get the gist, and bounce. The "Segue o fio." line is the X-equivalent of "stick around to the end" in reels — it converts attention into a swipe. Tallis appends it to virtually every hook slide of his viral carousels for this reason.

**How to apply:**
- During the script-writing step (`references/script-format.md`), the hook slide's `text` field must be structured as **TWO substantive paragraphs**, with the swipe-cue at the END of paragraph 2 — not as a standalone paragraph.
  - Paragraph 1: the headline claim (the hook line itself)
  - Paragraph 2: a follow-on sentence or two that DEEPENS the puzzle (adds intrigue, sets up the contradiction, drops a teaser number) — and ends with `Segue o fio.`
- A standalone `Segue o fio.` paragraph by itself looks empty/lazy. The cue has to be earned by paragraph 2 doing real work.
- Example (Dario Amodei v3, accepted 2026-05-04):
  - `"O Homem que mais avisa que IA é perigosa é quem está construindo IA mais rápido que qualquer um.\n\nSaiu da OpenAI em 2020 dizendo que ela ia rápido demais. Cinco anos depois, virou uma empresa de 380 bilhões de dólares fazendo a mesma coisa. Segue o fio."`
- The swipe-cue is rendered in the SAME font/size/weight as the rest of the body — no special styling. The model sees it as part of the body text via the BEGIN/END BODY TEXT delimiter.
- Do NOT add "Segue o fio." to non-hook slides — only the first slide. Subsequent slides have their own narrative momentum; an explicit cue would feel needy.
- The CTA slide (last slide) has its own different cue — usually a save/share ask, not "Segue o fio."

```


---

## FILE: memory/feedback_carousel_hook_subject_photo.md

```markdown
---
name: Carousel Hook Slide — Always Show the Subject
description: First slide (HOOK) of every X-style Instagram carousel must include a portrait/visual of the person or subject the story is about, not abstract atmospheric imagery
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
On every X-style Instagram carousel (`/carroussel`), the **bottom image of slide 1 (HOOK) must show the protagonist** of the story — a portrait, recognizable face, or strongly identifying visual representation of the person being narrated about.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). Atmospheric stand-in imagery (vintage sunglasses for Enzo Ferrari, empty data center for Dario) doesn't anchor the viewer fast enough — the scroll-stop happens when the reader sees the FACE attached to the curiosity-bait line. The hook line + the face together close the identification loop in under a second. Without the face, the hook does half its work.

**How to apply:**
- For real-person subjects (founders, executives, historical figures): describe a stylized portrait of the person in the bottom image. Use neutral, generic descriptors (age range, hair, build, clothing style, era) rather than naming them in the prompt — this avoids OpenAI moderation blocks on real-person likenesses while still producing a face the reader will associate with the subject.
  - Example for Dario Amodei: "stylized editorial portrait of a man in his early 40s with short curly brown hair, soft round face, wearing a casual button-down shirt, neutral background, soft natural lighting, magazine editorial style. Original artwork, not a copy of any specific photo."
- For brands/products as the subject: show the product or a clearly identifying brand visual (logo treatment, signature object) — not just industry mood imagery.
- For abstract concepts (a financial mechanism, a historical event): show the most concrete physical artifact associated with it (a building, a document, a tool) — never pure mood.
- This rule applies to slide 1 only. Subsequent text+image slides can still use atmospheric/contextual imagery.
- The `references/script-format.md` hook section in the carroussel skill should encode this rule.

```


---

## FILE: memory/feedback_carousel_no_empty_slides.md

```markdown
---
name: Carousel — Short-Text Slides MUST Have a Bottom Image (No Empty Slides)
description: Slides with little body text (lesson, CTA, single-quote slides) must always include a bottom image; the dark empty space below short text reads as "unfinished" or "broken layout" — the image fills the visual real estate even when the text doesn't
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For `/carroussel`, any slide whose body text is **≤ 3 short sentences** (typically lesson, CTA, single-quote, hook teaser slides) MUST be `layout: "text+image"` with a real bottom image. Pure text-only is reserved for slides whose body is dense enough to fill the canvas (≥ 4 paragraphs OR ≥ 6 lines after rendering).

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). Slides 10 (lesson, 2 sentences) and 11 (CTA, 2 sentences) both rendered with 60%+ of the canvas as empty dark background. The reader perceives this as "broken layout" or "unfinished" — and on the CTA specifically, the empty space below the comment prompt makes the call-to-action feel weak. The image isn't decoration: it carries the visual weight that the short text doesn't.

**How to apply:**

During the script-writing step, set `layout` based on text length:

| Body length | Layout | Why |
| --- | --- | --- |
| ≥ 4 paragraphs OR ≥ 6 rendered lines | `text-only` | Text fills the canvas — image would crowd it |
| 1–3 short sentences | `text+image` (REQUIRED) | Empty space below short text reads as broken; image fills it |
| Hook (1 line) | `text+image` (REQUIRED — the protagonist's face) | Already covered by the "hook = subject photo" rule |
| CTA (final slide) | `text+image` (REQUIRED) | The comment-prompt slide deserves a striking visual to anchor the swipe-end |

**CTA-specific image guidance:**
- The CTA image should reinforce the question being asked — not generic "thanks for reading" imagery
- For binary "X vs Y" comment prompts (e.g. "OpenAI ou Anthropic?"): show the two competing visuals side by side (logos, products, founders' silhouettes, color marks) — makes the binary choice visceral
- For "what would you do?" prompts: show the decision-point visualization (a fork, two doors, a paused moment)
- For "guess the number" prompts: show the chart/graph the answer lives in
- AVOID: generic "lightbulb" / "thinking person" / "lightbulb moment" stock-photo aesthetics

**Anti-pattern:** leaving the lesson or CTA slide as `text-only` because "the text speaks for itself." It doesn't — the empty 60% of canvas drags the eye down to nothing, killing the slide's punch. Always anchor short text with an image.

**Slide-count implication:**
- The previous default of 12 slides assumed lesson + CTA were two separate text-only slides
- Combine them into ONE final slide (lesson punchline + comment CTA + image) → default deck is now 10–11 slides
- This actually makes the deck PUNCHIER — fewer slides, each one earning its place

```


---

## FILE: memory/feedback_carousel_real_photos_public_figures.md

```markdown
---
name: Carousel Real Photos for Public Figures — Wikimedia First, Scraper Fallback
description: For carousels about real public figures (CEOs, founders, politicians, celebrities, historical figures), the hook slide and any other "subject photo" slot must use a REAL licensed photo of that person — not a stylized portrait generated by gpt-image-2 (which sanitizes likeness or refuses)
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For X-style Instagram carousels (`/carroussel`) about **real, identifiable public figures** (Dario Amodei, Elon Musk, Sam Altman, Steve Jobs, Warren Buffett, etc.), the hook slide's bottom image — and any subsequent slot meant to show "the subject" — must be a **real licensed photograph** of that person.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). gpt-image-2's safety system either refuses likeness generation for known figures or sanitizes the result into something that doesn't actually look like them. The reader's first reaction on the hook is "is this even the right person?" — which kills the curiosity loop. Real licensed photos solve identity (it IS the person) and quality (high-res, professional).

**Sourcing priority (ranked by safety + quality):**

1. **Wikimedia Commons** — try first. CC-licensed, high-resolution, properly attributed, easy API.
   - Endpoint: `https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&generator=search&gsrsearch=<NAME>&gsrlimit=10&gsrnamespace=6&iiprop=url|size|mime|extmetadata&iiurlwidth=2048`
   - Filter: dimensions ≥ 1400px on the long edge, license name in {`CC0`, `Public domain`, `CC BY`, `CC BY-SA`}
   - Verification: filenames usually contain the subject's name; cross-check with the file's description page metadata before using

2. **Government / official sources** — White House photos (US public domain), congressional photos, NASA. Always check the source page for the license note.

3. **Google Image Scraper with usage-rights filter** — fallback when Wikimedia has nothing usable. Repo: github.com/ohyicong/Google-Image-Scraper. Apply the `&tbs=sur:cl` URL parameter (Creative Commons) or `&tbs=sur:fmc` (free for commercial). Filter results by min resolution (≥ 1200px on long edge).
   - This requires Chrome + Selenium installed. Slow but works for niche figures Wikimedia doesn't have.

4. **Last resort: ask the user** to provide a photo they've sourced themselves.

**Quality bar:**
- Min resolution: 1400 px on the long edge (1200 if subject is niche)
- Single subject in frame, face clearly visible, professional or editorial context
- Reject: group photos where subject is small, blurry/low-light, sunglasses obscuring face (unless it's deliberate like Enzo Ferrari), images with watermarks

**Identity verification (mandatory):**
- For Wikimedia hits: filename + description page metadata is usually enough. Read the file's description.
- For Google scraper hits: download top 3-5 candidates, present them to the user side-by-side, let the user confirm "yes that's <name>". Do NOT silently pick a candidate without user confirmation — the scraper returns false-positive matches more often than people expect.

**Pipeline integration:**
- Add a step between Step 4 (avatar prep) and Step 5 (generate slides): `scripts/get_subject_photo.py <name>` that searches Wikimedia → Google scraper → saves candidates → opens them for user pick → writes the chosen file path to the manifest under each slide's new `subject_photo_path` field.
- `carousel.py` passes BOTH `avatar_path` AND `subject_photo_path` to `images.edit(image=[avatar, subject_photo])` for slides that have a `subject_photo_path` set. The prompt for those slides indexes the inputs: "Image 1 is the avatar, place in header. Image 2 is the bottom photo, place in the bottom slot AS-IS — do not redraw or restyle the face."
- For non-public-figure subjects (small business founders, regional executives) Wikimedia and Google may have nothing — fall back to the stylized-portrait approach from `references/script-format.md`.

**Anti-pattern (never do this):**
- Asking gpt-image-2 to "generate a photo of Dario Amodei" — it refuses or sanitizes. Always pre-fetch.
- Generating "a stylized editorial portrait of a man in his 40s with curly brown hair" hoping it lands — it doesn't, and the reader notices.

```


---

## FILE: memory/feedback_carousel_register_empresarial.md

```markdown
---
name: Carousel Voice Register — Empresarial, Not Coloquial (no "cara")
description: the user's carousel voice for /carroussel is empresarial/jornalístico (business/journalistic) — refer to subjects as "o Homem", "o sujeito", "o executivo", "o fundador", never "o cara"; tone matches a serious business newsletter, not Twitter slang
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For all `/carroussel` decks (and the underlying scripts), use an **empresarial / jornalístico** register, not a colloquial one. the user's audience is business-minded — entrepreneurs, executives, builders — and the voice should match the seriousness of the story being told.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). The hook line "O cara que mais avisa que IA é perigosa..." was rejected. "Cara" pushes the post into casual-Twitter territory and undercuts the gravity of the paradox being set up. Substituting "Homem" (capitalized for emphasis) reframes the sentence as a serious business observation, which is what the audience expects and what the topic deserves.

**Concrete substitutions:**
- "o cara" → "o Homem" (when emphatic) or "o sujeito" / "o executivo" / "o fundador" / "o CEO" / "o homem" (lowercase, neutral)
- "esse cara aí" → "esse executivo" / "esse sujeito"
- "o moleque" → "o jovem" / "o fundador"
- "tipo assim" → "ou seja" / "isto é"
- "véi", "mano", "bicho", "parceiro" → drop entirely
- "pra caralho" → "absurdamente" / "muito" / "demais"
- "do nada" → "de repente" / "sem aviso"

**Acceptable colloquialisms** (the user's voice still has personality — don't go robotic):
- "olha só", "presta atenção", "repara", "vou te contar"
- contractions ("pra", "tá", "né") in moderation
- direct second-person ("você") — central to the format
- short punchy sentences ending in periods, not corporate run-ons

**How to apply:**
- During Step 2 (script writing), draft hook + body in empresarial register from the start.
- During Step 3 (humanizer), if the humanizer pass introduces "cara" or street slang, override it back to the empresarial form.
- For non-business topics (sports, pop culture, entertainment carousels), this rule relaxes — but for business/finance/tech carousels (which is most of the user's output), enforce it strictly.

**Anti-pattern:** treating "cara" as the default neutral word for "this person." It isn't neutral in the user's audience — it sounds like a stranger in a bar telling a story. The Tallis Gomes reference voice uses "esse executivo", "o fundador", "o cara" only sparingly when explicitly mocking someone.

```


---

## FILE: memory/feedback_carousel_slide_endings.md

```markdown
---
name: Carousel Slide Endings — Curiosity Cliffhangers Mid-Deck, Explicit Comment-CTA on Last
description: Every middle slide of a /carroussel deck must end with a curiosity-generating cliffhanger that pushes the reader to swipe; the FINAL slide must be an explicit, inviting comment prompt — not a self-introduction or open-ended philosophical question
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
Two locked rules for the script-writing step of `/carroussel`. Both should be enforced as a mandatory review pass before generating slides.

## Rule 1 — Cliffhangers at the end of every middle slide

The LAST sentence of every slide between slide 1 (hook) and slide N (CTA) must do one of two things:
- **Open a new loop** with a curiosity-generating teaser sentence ("Então algo impressionante aconteceu.", "Foi aí que o jogo virou.", "E o que veio depois é o que ninguém esperava.", "Mas tem mais.", "Olha o que aconteceu na semana seguinte.", "Aí veio a virada.")
- **Close the current loop** with a punchy, paradox-flavored line that BEGS a follow-up explanation ("E nenhum deles bateu na porta da Microsoft.", "Tudo isso por uma decisão que ninguém entendeu na época.")

Avoid flat factual endings ("...e eles cresceram 10x"). Even when the data is impressive, append a hook line.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). Slides 5, 7, 9 ended on flat factual lines. The reader's swipe momentum dies at the end of any slide that doesn't either close-with-punch or open-with-tease. The hook line of slide 1 ("Segue o fio.") solves this for slide 1 only — every subsequent slide needs its own micro-hook.

**Library of cliffhanger transitions to draw from:**
- "Foi aí que o jogo virou."
- "Mas tem mais."
- "Aí veio a virada."
- "E o que aconteceu depois é o que ninguém esperava."
- "Olha o que veio em seguida."
- "Mas a parte mais absurda é a próxima."
- "E o número que vem agora é o que mais choca."
- "E a resposta dele foi inesperada."
- "Aí o mercado fez algo que ninguém previu."
- "Mas o detalhe que muda tudo é o próximo."

Pick the cliffhanger that fits the story beat — don't just paste the same line at the end of every slide.

## Rule 2 — The CTA slide must be an explicit comment prompt

The LAST slide is for engagement, not for self-introduction. Banned formats:
- "Meu nome é X, eu falo sobre Y, me segue pra ver mais." (self-intro — feels like a podcast outro)
- "Qual é a sua opinião sobre tudo isso?" (too open-ended, gets zero comments)
- Any rhetorical/philosophical question that doesn't have an obvious 2-second answer

Required format: an EXPLICIT "comenta aqui embaixo" prompt with a SPECIFIC, easily-answerable question — ideally binary or short-list. Examples:
- "Comenta aqui embaixo: OpenAI ou Anthropic? Quem você aposta que ganha essa corrida?"
- "Comenta aqui embaixo: você acha que isso é convicção ou estratégia?"
- "Comenta aqui embaixo: o que você faria no lugar dele?"

The reader should be able to answer in 3–5 words. Friction is the enemy of engagement.

**Why:** Self-introduction CTAs (the "meu nome é X" pattern) are a leftover from the reel format where you have audio to deliver them naturally. In a carousel they read as awkward and don't drive comments. Explicit comment prompts with binary/short answers consistently outperform open-ended questions in IG analytics.

## How to apply
- Add a mandatory review pass at the END of the script-writing step (Step 2 in `SKILL.md`):
  - For each slide except the first and last: verify the final sentence is a cliffhanger or punchy closer. If not, rewrite it.
  - For the last slide: verify it's an explicit "comenta aqui embaixo" with a specific binary/short-answer question. If not, rewrite it.
- This pass happens BEFORE the humanizer step (so the humanizer can also catch any remaining flat endings).
- Bake the rule into `references/script-format.md` so future carousels never miss it.

```


---

## FILE: memory/feedback_carousel_subject_photo_solo_only.md

```markdown
---
name: Carousel Subject Photo — Solo Portraits Only, Never Group Shots
description: When fetching real photos for a public figure's hook slide, the photo MUST be a solo/close-up of that person — group meetings, summits, or photos where the subject is one of many faces are useless even if licensed and high-res
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For `/carroussel` hook slides featuring real public figures, the fetched subject photo must be a **solo portrait or close-up** where the subject's face is dominant in the frame — at least 30% of the image height. Group photos, summit attendee shots, conference panels, or anything where the subject is one of N faces are USELESS for this purpose, even if perfectly licensed and 6000×4000.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). My first Wikimedia search returned the UK Downing Street "Prime Minister meets with AI developers" group photos at 6000×4000 CC BY 2.0 — technically perfect, but Dario was a tiny background figure. The hook slide cropped to those would either show the wrong person prominently or zoom into a blurry pixel mess. The reader's first reaction must be "that's clearly Dario," not "who am I looking for in this group?"

**How to apply (search strategy fix):**

1. **Search by `intitle:` first** — Wikimedia's `gsrsearch=intitle:"<Name>"` returns files where the name is in the FILENAME, which strongly correlates with solo portraits (people don't title group meeting photos after one attendee). Use this BEFORE the broader keyword search.

2. **Reject filenames that scream group-shot.** Auto-reject patterns in title:
   - "meets with", "meeting", "summit", "conference", "panel", "group photo", "delegation", "ceremony", "signing", "attendees"
   - Any title containing 3+ proper nouns (likely lists multiple people)

3. **Prefer titles like:**
   - "<Name>.jpg", "<Name> portrait.jpg", "<Name> 2023.jpg", "<Name> headshot.jpg", "<Name> at <event> (cropped).jpg"
   - Titles with "(cropped)" suffix are GOLD — usually solo headshots cropped from a group shot specifically because the subject was the focus

4. **Aspect ratio is NOT a quality signal — face-dominance is.** The carousel bottom slot is HORIZONTAL (wide), so landscape sources are fine; portrait sources also work because the model crops tight on the face. What matters is whether the subject's face occupies enough of the source frame to crop into a clean wide thumbnail. Group photos at 6000×4000 fail this even though their resolution is huge.

5. **Show the user a contact-sheet preview, not a folder full of full-res files.** Build a small HTML or use `qlmanage -t` to generate thumbnails. The user verifies "yes that's the person, and he's the focus" in 5 seconds instead of opening 5 files.

6. **If everything found is a group shot:** report this and fall back — Google Image Scraper (`&tbs=sur:cl,isz:l` for large CC images), or ask user to provide a photo. Do NOT settle for a group shot just because it's licensed.

**Quality bar (updated):**
- Subject's face occupies ≥ 30% of image height
- Single dominant subject (no other faces of similar size in frame)
- Min long-edge: 1400 px (unchanged)
- Reject: group photos, panel shots, signing ceremonies, photos where the subject wears sunglasses obscuring the face (unless deliberate like Enzo Ferrari)

```


---

## FILE: memory/feedback_carousel_text_only_avatar_leak.md

```markdown
---
name: Carousel Text-Only Slides — Forbid Avatar Reuse in Body Slot
description: When `client.images.edit(image=[avatar])` is called for a text-only slide, gpt-image-2 will often "spend" the input image by placing an enlarged copy of it as the bottom photo unless the prompt EXPLICITLY forbids any image below the body text
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For `/carroussel` text-only slides (any slide where `bottom == ""` AND `subject_photo_path` is unset), the prompt must include an EXPLICIT "no image anywhere below the body" block. Empty silence about the bottom region is not enough — gpt-image-2 reuses the provided avatar input and inserts a giant copy of it where it thinks an image should go.

**Why:** the user flagged this on the Dario Amodei carousel slide 2 (2026-05-04). Slide 2 was marked `layout: "text-only"` and had `"bottom": ""` in the manifest. My `build_bottom_block` returned an empty string for that case. The prompt rendered with no bottom-zone instructions, the API call passed `image=[avatar]`, and the model decided to fill the bottom half with an enlarged version of the user's headshot. Result: a "context" slide with the user's face dominating the bottom — the audience thinks the user IS Dario Amodei.

**Root cause:** `images.edit()` interprets every input image as something to be "used." If you don't tell the model where each input goes AND what the empty zones contain, it improvises. Empty zones become canvases.

**How to apply (script fix):**

In `scripts/carousel.py`, `build_bottom_block()` must return an explicit "no-bottom-image" instruction when both flags are off, not an empty string:

```python
if not bottom_image_description and not has_subject_photo:
    return (
        "\n\n"
        "ZONE 3 — INTENTIONALLY EMPTY (TEXT-ONLY SLIDE):\n"
        "- This slide has NO bottom image, NO photo, NO illustration, "
        "NO graphic, NO collage, NO inset card. The area below the body "
        "text is solid dark-green background ONLY (the same color as the "
        "rest of the card).\n"
        "- DO NOT place the avatar (Image 1) anywhere except the header "
        "slot. DO NOT enlarge it, duplicate it, copy it into the body "
        "area, or use it as a bottom image. The avatar appears ONCE, in "
        "the header, at 64 px diameter.\n"
        "- DO NOT generate any new image, photograph, screenshot, chart, "
        "or graphic in the bottom half of the canvas.\n"
        "- The card has exactly TWO content zones: header (top) and body "
        "text (middle). Below the body text is empty dark background.\n\n"
    )
```

**How to apply (script-format check):**
- During the script-writing step, every text-only slide must have `"bottom": ""` exactly (empty string), and `"layout": "text-only"`.
- Validation: if `layout == "text-only"` but `bottom` has content, raise an error — the schema is inconsistent.

**Why this matters even more for first-person carousels:**
- The audience identifies the avatar as the post author (the user).
- If the avatar's face appears AGAIN as the "subject of the story" image, the audience conflates author with subject — they think the user is the person being discussed.
- This destroys the entire narrative frame ("the user is telling a story ABOUT someone else").

**Anti-pattern:** assuming the model will leave the bottom zone empty just because the prompt doesn't mention it. The opposite is true — undefined zones get improvised content. Always explicitly state what each zone contains, including "nothing."

```


---

## FILE: memory/feedback_carousel_typography_consistency.md

```markdown
---
name: Carousel Typography & Header Sizing — Lock Across Slides
description: Body font size, avatar size, display name size, and handle size must be EXACTLY constant across every slide of an X-style Instagram carousel — not interpreted per-slide by the model
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
On every X-style Instagram carousel (`/carroussel`), four design elements must be **pixel-identical across all slides** in the deck:

1. **Avatar circle diameter** (header)
2. **Display name font size** (header)
3. **Handle font size** (header)
4. **Body text font size** (slide body)

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). When generating slides one at a time, gpt-image-2 reinterprets sizing each call — slide 1 might have a 90px avatar with 38px display name, slide 2 ends up with a 110px avatar and 32px display name. The variance is small per slide but obvious when the carousel is swiped through. It breaks the "this is one continuous post" illusion that makes the X-screenshot template work.

**How to apply:**
- The `assets/prompt_template.txt` in the carroussel skill must specify exact pixel sizes (not ranges, not "approximately") for all four elements.
- Locked values (1024×1280 canvas) — header is 25% smaller than the original spec; the bigger header dominated the slide and made it feel like a banner instead of an X post:
  - Avatar: **72 px diameter** (perfect circle)
  - Display name: **28 px**, bold sans-serif
  - Verified check badge: **16 px** circle, immediately to the right of name
  - Handle: **21 px**, regular weight, muted gray (#71767B)
  - Body text: **48 px**, regular weight, line-height ~64 px (body stays large — that's the post's center of attention)
- Add an explicit constraint line: "These sizes MUST be IDENTICAL across all slides in this carousel — do not vary, do not scale to fit, do not reinterpret per slide."
- The constraint block at the prompt's end should restate the lock: "Header dimensions and body font size are FIXED across all slides — same pixel values every time."
- When auditing slides post-generation, eyeball the header heights and body font sizes against each other. Stack two slides side by side — anything that looks visibly different in scale needs `--only N` retry.
- For slides with unusually short body text (e.g. lesson, hook), do NOT let the model auto-enlarge the font to fill the canvas. Keep body font at the locked size and leave generous empty space below.

```


---

## FILE: memory/feedback_carousel_visual_accuracy_audit.md

```markdown
---
name: Carousel — Audit Generated Visuals Against Real-World Ground Truth (Logos, Products, Faces)
description: When a slide's bottom image is supposed to depict something REAL and visually identifiable (a company logo, a recognizable product, a public figure's face, a famous building), the generated output must be verified to actually look like the real thing — gpt-image-2 invents plausible-looking-but-wrong stand-ins; the fix is to fetch real assets and pass them as image inputs to images.edit() instead of relying on text-prompt rendering
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For `/carroussel` slides whose bottom image references a REAL, identifiable visual (company logo, recognizable product silhouette, public-figure face, famous landmark), running the description through gpt-image-2's text-to-image renderer is unreliable. The model produces a "logo-like" or "product-like" or "face-like" output that's plausible at a glance but doesn't actually look like the real thing.

**Why:** the user flagged this on the Dario Amodei carousel slide 10 (2026-05-04). The slide called for "Anthropic logo vs OpenAI logo." gpt-image-2 rendered an orange six-pointed star (NOT Anthropic's actual logo, which is a stylized fanned-A sunburst) and a green hexagonal knot (close to OpenAI's actual mark, but only by accident). A reader who knows the brands instantly sees the wrong logo and the carousel loses credibility — the same way a wrong face on the hook slide kills the curiosity loop.

This is the same failure mode as the public-figure-face issue (`feedback_carousel_real_photos_public_figures.md`) but generalized to ALL real-world visuals, not just faces.

**Detection criteria (mandatory review pass before delivering a deck):**

For each `text+image` slide, ask: "Does the bottom image reference a real, identifiable thing?" If YES, the generated image MUST be visually compared against reality. Specifically:
- **Logos / brand marks** (Anthropic, OpenAI, Tesla, Nubank, etc.) — high failure rate; almost always wrong
- **Recognizable products** (iPhone, Air Jordan 1, specific car model, specific watch) — medium failure rate
- **Public-figure faces** — already covered by separate rule, but reaffirm here
- **Famous landmarks** (Eiffel Tower, Statue of Liberty, specific HQ building) — medium failure rate
- **Specific historical artifacts** (the Wright brothers' plane, a specific painting) — high failure rate

For each YES case, the rule is: **fetch the real asset and pass it as an image input to `images.edit()`** rather than relying on the text prompt to invent it.

**The fetch pipeline:**

1. **For logos:** Wikimedia Commons usually has SVG/PNG versions of major company logos under fair-use or trademark-display licenses. URL pattern: `https://commons.wikimedia.org/wiki/File:<Company>_logo.svg`
2. **For products:** manufacturer's press kit OR Wikipedia infobox image
3. **For landmarks:** Wikimedia Commons (CC-licensed photographs, same flow as `get_subject_photo.py`)
4. **For multiple assets in one slide (e.g. "Anthropic vs OpenAI logos side by side"):** pre-composite them into a single PNG using Pillow before passing to images.edit() — OR extend the harness to accept multiple `subject_photo_paths`

**How to apply (review checklist before final generation):**

For every text+image slide, walk this decision tree:
1. Does the bottom image describe a REAL, identifiable thing?
   - NO (atmospheric mood, abstract concept, generic illustration) → trust gpt-image-2 text rendering, proceed
   - YES → continue to step 2
2. Is the real asset fetchable (Wikimedia, press kit, etc.)?
   - YES → fetch it, pass as image input via subject_photo_path, prompt the model to "place AS-IS"
   - NO → describe it with disambiguating detail (color, shape, era) AND warn the user that the rendered version may not match reality; offer to swap in a user-provided asset
3. After generation, audit: open the image and ask "does this actually look like <real thing>?" If no, retry with a real-asset input.

**Anti-pattern:** describing a logo with adjectives ("orange six-pointed star", "green hexagonal knot") and hoping the model lands on the real logo. It won't — adjectives describe shapes, not brand identity. The real logo is a specific designed object, not a description.

**For the Anthropic vs OpenAI use case specifically:**
- Anthropic logo: stylized fanned "A" (looks like sunburst petals or a stylized starburst), peach/coral color (#D97757 or similar)
- OpenAI logo: hexagonal arrangement of three interwoven "petals" forming a knot, monochrome (white on black or black on white)
- Both available on Wikimedia Commons — fetch and composite, don't describe

```


---

## FILE: memory/feedback_carousel_zone_spacing.md

```markdown
---
name: Carousel Zone Spacing — Tight Vertical Rhythm
description: X-style carousel slides need tight vertical rhythm between header / body / bottom image. Default model output leaves header floating with excessive gap above body — must be specified in pixels, not "comfortable spacing"
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
On every X-style Instagram carousel (`/carroussel`), the **vertical gap between the three zones** (header, body, bottom image) must be tight and pixel-specified. The default model output puts ~120-160 px between header and body, making the header look orphaned. Real X posts have ~32-40 px there.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04, slide 1). The three zones were technically present and sized correctly, but the gaps between them violated the proximity principle — a reader perceives spaced elements as *unrelated*. The header should read as one unit, the body as the next, with just enough gap to separate (one line-height, not four).

**How to apply (1024×1280 canvas):**

```
┌─────────────────────────────────┐  ← top of card
│   ↕ 56 px outer padding         │
│  ●Avatar  Display Name ✓        │
│  (96px)   @handle               │  ← header zone
│                                 │
│   ↕ 40 px (one body line-height)│  ← header → body gap
│                                 │
│  Body text starts here          │
│  Lorem ipsum dolor sit amet     │  ← body zone
│  multi-paragraph body…          │
│                                 │
│   ↕ 48 px                       │  ← body → bottom image gap
│                                 │
│  ┌───────────────────────────┐  │
│  │                           │  │
│  │     Bottom image          │  │  ← bottom zone (text+image only)
│  │     (rounded ~12px)       │  │
│  │                           │  │
│  └───────────────────────────┘  │
│   ↕ 56 px outer padding         │
└─────────────────────────────────┘  ← bottom of card
```

**Horizontal alignment rules:**
- Avatar, body text, and bottom image all left-aligned to **64 px from card left edge**
- Same on the right: 64 px right padding
- Name+handle stack starts at avatar-right + 16 px gap (so 64 + 96 + 16 = 176 px from card left)

**Inside the header:**
- Name on top, handle directly below
- Vertical gap between name and handle: 4 px (they read as one stacked unit)

**For text-only slides:**
- Same header position
- Body fills the available space below, top-aligned (NOT centered)
- Empty dark background fills the bottom — do not stretch the body, do not center it vertically

**The constraints to encode in the prompt template:**
- "header → body gap: 40 pixels"
- "body → bottom image gap: 48 pixels"
- "name → handle gap: 4 pixels"
- "outer padding: 56 px top and bottom, 64 px left and right"
- "name+handle stack vertical-centered against the avatar circle"
- "body text top-aligned (NOT vertically centered)"

```


---

## FILE: memory/feedback_image_language_pt.md

```markdown
---
name: Image Generation Language — Portuguese (BR)
description: All generated/edited images for the user must render any in-image text in Brazilian Portuguese, never English (and never another language unless asked)
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
In any image generation or editing task — OpenAI gpt-image, Nano Banana, or any other model — all in-image text (quotes, captions, labels, taglines, billboard text, infographic labels, slide copy) MUST be rendered in **Brazilian Portuguese**.

**Why:** This is a hard preference the user stated after the first Enzo Ferrari Twitter/X-style image came back in English. Audience and use cases are BR.

**How to apply:**
- Default to BR Portuguese for any in-image text without asking.
- Translate quotes idiomatically, not literally — pick the rendering that sounds natural in BR (e.g., "Aerodinâmica é coisa de quem não sabe construir motores" rather than a word-for-word "Aerodinâmica é para pessoas que…").
- Localize timestamps and date formats to BR conventions (e.g., "18 de fev. de 1960" instead of "Feb 18, 1960", "9h42" or "9:42").
- Numeric engagement metrics (12.4K, 2.1M) stay universal.
- Only generate English text in-image if the user explicitly asks for English (e.g., "make this in English").

```


---

## FILE: memory/feedback_image_text_humanize.md

```markdown
---
name: Image Text — Run /humanizer Before Generating
description: Any text destined to appear inside a generated image must first pass through the /humanizer skill review step before the image generation call
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
Before generating any image where text will appear in the image (carousel slide bodies, ad copy, billboard text, infographic labels, slide headlines, etc.), **run the text through `/humanizer` first**. Apply the humanizer's edits, then send the polished text into the image-generation prompt.

**Why:** Generated images are public-facing; AI-tells in the body text undermine the post's credibility. the user caught the absence of this step on the Enzo Ferrari carousel (2026-05-02) and wants it as a default for the whole image-content pipeline.

**How to apply:**
- Whenever building an image-generation prompt that includes a `body_text`, `quote`, `caption`, `headline`, or in-image copy field — pause and run `/humanizer` on that text first.
- For carousels with multiple text slides, batch them: send all the slide bodies in one humanizer pass so the voice stays consistent.
- After humanizer returns edits, plug the revised text VERBATIM into the image prompt (still inside the BEGIN/END BODY TEXT block per `feedback_x_post_design_tallis.md`).
- Skip humanizer only when the text is already a verbatim quote from a real person (then preserve the original wording exactly) or when the user explicitly says "skip humanizer".
- Apply this BR-Portuguese-aware: humanizer should keep the BR-PT voice (per `feedback_image_language_pt.md`) and the script's natural connectors (per `feedback_script_natural_speech.md`).

```


---

## FILE: memory/feedback_x_post_design_tallis.md

```markdown
---
name: X-Post Carousel Design — Tallis Gomes Style
description: Default design template for Instagram carousels styled as X (Twitter) posts — Tallis Gomes aesthetic with dark-green background, rounded-square avatar, no metrics/timestamp
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
When generating Instagram carousels styled as X (Twitter) post screenshots, default to the **Tallis Gomes** design template (reference images in chat 2026-05-02).

**Visual specs:**
- Background: very dark, near-black with a subtle green/teal undertone (around #0A1814 / #0D1A14) — NOT pure X-black, NOT pure white
- Aspect ratio: portrait **4:5** (Instagram carousel) — `1024x1280` for gpt-image-2
- Header layout (top of card):
  - Avatar: **perfect CIRCLE** (~80–96 px) — matching X.com / Twitter convention. NOT a rounded square. (Earlier I described it as rounded-square — that was wrong; the user corrected on 2026-05-02.)
  - For consistency across multiple slides in a carousel, **pre-process the avatar into a circular PNG with transparent corners ONCE** (`scripts/make_avatar.py` is the helper) and pass that file as the input to every slide's `client.images.edit()` call. Instruct the model to "use the provided image AS-IS — do not redesign or recrop". Without pre-processing, gpt-image-2 reinterprets the face slightly each generation and the avatar drifts between slides.
  - Right of avatar, two stacked lines:
    - Display name in bold white sans-serif + blue verified check immediately to the right
    - Handle in muted gray below, smaller
- Body text: white, large sans-serif, multi-paragraph with double line breaks between paragraphs, generous line-height, left-aligned
- **No timestamp, no engagement metrics row, no action-icon row** — just header + body (+ optional collage)
- For text+image slides: bottom third occupied by a **2-photo side-by-side collage** with rounded corners
- Instagram carousel chrome (dots at bottom indicating slide position; chevron arrows on side edges) is OPTIONAL — include only if user wants the reposted-screenshot aesthetic; omit for clean upload-ready assets

**Why:** This is the user's chosen template for X-style Instagram content (Tallis Gomes uses it for high-engagement business storytelling threads). Replacing this with the standalone X post format from the Enzo Ferrari v3 image would lose the brand-recognized look.

**How to apply:**
- Default to this design any time the user asks for a "Twitter/X-style Instagram post" or carousel.
- For multi-slide carousels, alternate text+image (with bottom collage) and text-only formats — text+image is good for hooks and payoffs, text-only for narrative middle.
- Persona/avatar: use the topic's protagonist if it's first-person ("Enzo Ferrari @enzoferrari" telling his own story), otherwise a generic narrative handle.
- Always BR Portuguese (per `feedback_image_language_pt.md`).
- Use `gpt-image-2` at `quality="high"` for legibility on dense paragraphs.

```
