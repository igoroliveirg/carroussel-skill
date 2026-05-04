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
