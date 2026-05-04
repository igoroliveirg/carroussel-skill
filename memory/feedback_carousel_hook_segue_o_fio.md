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
