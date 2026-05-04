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
