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
