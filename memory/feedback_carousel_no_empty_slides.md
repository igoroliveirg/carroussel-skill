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
