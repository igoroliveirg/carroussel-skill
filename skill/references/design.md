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
