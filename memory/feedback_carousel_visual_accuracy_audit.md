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
