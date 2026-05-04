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
