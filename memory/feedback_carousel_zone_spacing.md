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
