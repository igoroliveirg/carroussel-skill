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
