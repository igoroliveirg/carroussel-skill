# Carousel Script Format — From Research to Slides

This is the carousel-equivalent of `/script` in the reel pipeline. Where `/script` writes for voice narration, this guide turns a research document into a swipe-driven slide deck.

Read this during **Step 2** of the pipeline, after `/pesquisa` has produced the research doc.

## The Carousel Narrative Arc

Every X-style Instagram carousel follows the same dramatic arc — battle-tested across the Tallis Gomes corpus and refined on the the creator / Enzo Ferrari production. The arc maps to the dopamine ladder:

| Phase | Slides | Job | Layout default |
| --- | --- | --- | --- |
| **Hook** | 1 | Stop the scroll with a single curiosity-bait line | text+image |
| **Context** | 2 | Name the subject, hint at the stakes | text-only |
| **Origin** | 3 | The starting point — where this story began | text+image |
| **Turning Point** | 4 | The pivotal event that splits "before" from "after" | text-only |
| **Breakdown 1** | 5 | First mechanism / first piece of the puzzle | text+image |
| **Breakdown 2** | 6 | Second mechanism — escalates intensity | text-only |
| **Breakdown 3** | 7 | Third mechanism — the most surprising / memorable | text+image |
| **Climax** | 8 | The unifying insight — the thing that makes the breakdown click | text-only |
| **Results** | 9 | Concrete proof — numbers, outcomes, evidence | text+image |
| **Lesson** | 10 | The takeaway distilled to one or two sentences | text-only |
| **Engagement** | 11 | Provocation or question that invites a comment | text+image |
| **CTA** | 12 | Follow CTA — clean, no decoration | text-only |

This is the **canonical 12-slide structure**. Shorter carousels (3, 5, 8) compress the middle phases — see "Adapting the structure" below.

## Slide-Type → Layout Rules

The alternation between text+image and text-only is not random. It serves a specific purpose:

| Slide type | Layout | Why |
| --- | --- | --- |
| HOOK | text+image | Visual grabs the scroll; image carries the emotional charge of the curiosity gap |
| CONTEXT / SETUP | text-only | Clean reading rhythm; let the subject's name land without competition |
| ORIGIN / TURNING POINT | text+image (origin) / text-only (turning point) | Visual anchor for the moment / let the gut-punch line breathe |
| BREAKDOWN — numbered | alternate by item | Cadence — eye gets a breath every other slide |
| CLIMAX / PAYOFF | text-only | Let the revelation line land without visual distraction |
| RESULTS / EVIDENCE | text+image | Data deserves visual; numbers feel more credible with image support |
| LESSON / PROVERB | text-only | Aphorism quality — image would dilute it |
| ENGAGEMENT QUESTION | text+image | Visual hook for the question; gives the reader something to react to |
| CTA | text-only | "Me segue" should be unadorned; ornamentation cheapens it |

If you find yourself wanting to break alternation (e.g. two text+image slides in a row), check that you're not just hiding behind imagery for a slide that should let the text breathe.

## Voice Guidelines

The Tallis Gomes voice has a few non-negotiable qualities:

1. **First-person when the protagonist is alive or named.** "Eu rasguei o contrato" beats "Ele rasgou o contrato". For deceased historical figures (Enzo Ferrari, Steve Jobs), the narrator can be the user telling their story in third person — but the protagonist still gets quoted in first person whenever possible.

2. **Short paragraphs, big breaths.** Each paragraph is 1–3 sentences. Double line breaks between paragraphs (`\n\n`). White space carries meaning.

3. **Concrete > abstract.** "Em 1956, Dino morreu nos braços do pai" beats "Houve uma tragédia familiar". Names, dates, numbers, places.

4. **Verbs over adjectives.** "Cancelou o acordo" beats "Tomou uma decisão dramática". The reader should feel the action.

5. **No business-coach jargon.** No "alavancagem", "mindset", "execução", "impacto". The Tallis voice is a businessperson telling a story to a friend at a bar — vivid, specific, slightly profane in spirit (not vocabulary).

6. **One idea per slide.** If a slide has two ideas, split it into two slides. Density kills swipe rate.

7. **Every middle slide ends with a cliffhanger.** The last sentence of every slide between the hook and the final CTA must either (a) open a new loop with a curiosity-tease ("Foi aí que o jogo virou.", "Mas tem mais.", "Aí veio a virada.", "Olha o que aconteceu na semana seguinte.") OR (b) close the current loop with a punchy paradox-flavored line that begs the next slide. Flat factual endings ("...e cresceu 10x.") kill swipe momentum. The hook line of slide 1 ("Segue o fio.") solves it for slide 1 only — every subsequent middle slide needs its own micro-hook. See the cliffhanger library in the memory file `feedback_carousel_slide_endings.md`.

8. **The final slide is an explicit comment prompt — not a self-introduction.** The "Meu nome é X, eu falo sobre Y, me segue" pattern is a leftover from reels (where audio carries it naturally). In a carousel it reads as awkward and drives zero comments. The last slide MUST be an explicit "comenta aqui embaixo" with a SPECIFIC, easily-answerable question (binary or short-list works best, e.g. "Comenta aqui embaixo: OpenAI ou Anthropic? Quem você aposta que ganha essa corrida?"). The reader should be able to answer in 3–5 words. Friction kills engagement — open-ended philosophical questions get no replies.

9. **Short-text slides MUST have a bottom image — no empty slides.** Any slide with ≤ 3 short sentences (lesson, CTA, single-quote slides) MUST be `layout: "text+image"`. The empty 60% of canvas below short text reads as "broken layout" — the image carries the visual weight that the text doesn't. Pure `text-only` is reserved for dense slides (≥ 4 paragraphs OR ≥ 6 rendered lines). The lesson and the CTA used to be two separate text-only slides; they're now COMBINED into one final slide (lesson punchline + comment prompt + image). This shrinks the default deck from 12 → 10–11 slides AND makes every slide earn its place. For binary "X vs Y" CTA prompts, the image is a side-by-side visualization of the two options (logos, founders' silhouettes, color marks) — makes the binary visceral. See `feedback_carousel_no_empty_slides.md`.

## Length Per Slide

| Slide type | Target length | Reasoning |
| --- | --- | --- |
| Hook | 1 sentence (5–15 words) | Single curiosity gap; everything else is a distraction |
| Context | 2–4 short paragraphs | Set the stakes without info-dumping |
| Origin / Turning Point | 2–4 short paragraphs | Narrative beats with breathing room |
| Breakdown (each) | 3–6 short paragraphs | Most reading time happens here — readers are committed |
| Climax | 2–3 short paragraphs | The line you want them to remember |
| Results | 2–4 short paragraphs | Numbers benefit from short bursts, not prose |
| Lesson | 1–2 sentences | Aphoristic, memorable, screenshotable |
| Engagement / CTA (FINAL slide) | 1–2 sentences ending in an explicit "Comenta aqui embaixo: <binary or short-answer question>" | Last slide of the deck; replaces the old self-intro CTA |

If a slide goes over 200 words, split it. If it goes under the floor, expand or restructure.

## How to Convert `/pesquisa` Output to Slides

The research doc from `/pesquisa` typically contains:
- Subject and context
- Multiple narrative angles / hooks
- Key data points and dates
- Quotes (when available)
- Lessons / takeaways
- Source links

Process:

1. **Pick the angle.** A research doc usually surfaces 2–3 viable narrative angles. Pick the one with the strongest emotional core (grief, betrayal, vindication, obsession beat ambition, growth, success). The hook line lives or dies on this choice.

2. **Draft the hook (slide 1).** A single sentence that opens a curiosity loop the reader can't resolve without swiping. Patterns that work:
   - **The hidden fact.** "Por 32 anos, ninguém viu os olhos desse homem."
   - **The numerical surprise.** "A Ford gastou mais respondendo ao orgulho da Ferrari do que teria pagado pra comprá-la inteira."
   - **The contradiction.** "Ele recusou 18 milhões de dólares — e ganhou 80 bilhões."
   - **The named mystery.** "Em 1956, algo aconteceu que mudou Enzo Ferrari pra sempre."

3. **Map the dramatic beats to the 12 slides.** Use the canonical arc. Some research subjects don't have a clean 12-beat arc — adapt by compressing breakdowns or expanding context.

4. **Assign slide types and layouts.** Use the alternation rule.

5. **Write the bottom-image description for text+image slides.** This is a separate prompt that goes into the image-generation step. Match the slide's mood:
   - Vintage business stories → black-and-white film grain, 35mm, 1960s/70s aesthetic
   - Modern tech stories → clean architectural shots, magazine quality
   - Industrial / factory → moody documentary, single subject, no people in conflict
   - Avoid: 2-photo collages (moderation triggers), real-person depictions in opposition, conflict imagery
   - See `references/moderation.md` for the patterns that trip OpenAI safety
   - See `references/design.md` for the visual specs

   **CRITICAL — slide 1 (HOOK) must show the protagonist.** The hook image is NOT atmospheric mood — it's a portrait or strongly identifying visual of the person/subject the carousel is about. The scroll-stop happens when the reader sees the FACE attached to the curiosity-bait line; mood imagery does half the work.
   - For real-person subjects: describe a stylized editorial portrait with neutral generic descriptors (age, hair, build, clothing, era) without naming them in the prompt — avoids OpenAI moderation blocks while still producing a face the reader associates with the subject. Example for Dario Amodei: "stylized editorial portrait of a man in his early 40s with short curly brown hair, soft round face, wearing a casual button-down shirt, neutral background, soft natural lighting, magazine editorial style. Original artwork, not a copy of any specific photo."
   - For brands/products: show the product or signature brand visual, not industry mood
   - For abstract concepts: show the most concrete physical artifact (building, document, tool)
   - This rule is HOOK-only. Subsequent text+image slides can use atmospheric/contextual imagery.

6. **Write the lesson and CTA last.** The lesson should distill the entire arc into a single transferable insight. The CTA is unchanged across the user's carousels — it's their brand voice (e.g. "Meu nome é the user e eu analiso as maiores histórias de negócios do mundo todo dia. Me segue pra não perder a próxima.")

## Hook Patterns That Work

The hook is the single most important slide. If it fails, nothing else matters. Battle-tested patterns:

| Pattern | Example | When to use |
| --- | --- | --- |
| **Hidden fact** | "Por 32 anos, ninguém viu os olhos desse homem." | When the subject has a specific quirky behavior |
| **Numerical contradiction** | "A Ferrari produz menos de 14 mil carros por ano. De propósito." | When the numbers tell a counterintuitive story |
| **Stake reveal** | "Esta decisão custou US$ 18 milhões. Ele tomou no almoço." | When the choice is dramatic and the consequences are large |
| **Identity twist** | "O homem que criou a Ferrari nunca aprendeu a dirigir um carro de F1." | When the subject contains a contradiction with their reputation |
| **Time compression** | "Em 30 segundos, ele perdeu o império que levou 40 anos pra construir." | When the inflection point is fast and brutal |
| **Question as hook** | "Por que a Ford gastou bilhões pra vencer uma corrida que não tinha prêmio?" | Last resort — questions are weaker than statements |

Don't use:
- Generic openers ("A história que vou te contar...", "Você não vai acreditar...")
- "Thread 🧵" or "Fio 👇" (this is the X-style aesthetic but the chrome is stripped — don't pretend it's a real thread)
- Anything starting with "Sabia que..."

## The JSON Output Schema

The script-writing step must produce `script/slides.json` with this exact structure:

```json
{
  "topic": "string — short topic name, used in directory paths",
  "display_name": "string — exact display name to render (e.g. 'the creator')",
  "handle": "string — @handle to render (e.g. '@yourhandle')",
  "handle_spelling_note": "string — letter-by-letter constraint if handle has unusual spelling, otherwise empty string",
  "language": "pt-BR",
  "avatar_path": "string or null — absolute path to pre-processed circular avatar PNG, or null for non-personal carousels",
  "slides": [
    {
      "id": 1,
      "filename": "01_hook.png",
      "type": "hook",
      "layout": "text+image",
      "text": "Body text exactly as it should appear on the slide. Use \\n\\n for paragraph breaks. All BR-PT diacritics correct.",
      "bottom": "Description of the bottom image — only for text+image slides. Include style cues (B&W, film grain, lighting). Empty string for text-only slides."
    }
  ]
}
```

Field rules:

- **`type`** — one of: `hook`, `context`, `origin`, `turning_point`, `breakdown`, `climax`, `results`, `lesson`, `engagement`, `cta`. Used for documentation and audit; not consumed by the prompt template.
- **`layout`** — one of: `text+image`, `text-only`. If `text-only`, `bottom` must be empty string.
- **`text`** — the verbatim body text. Use `\n\n` (literal escaped newlines in JSON) between paragraphs. The image renderer respects them.
- **`bottom`** — the bottom-image description. Match slide mood. Avoid moderation triggers (see `references/moderation.md`).
- **`filename`** — zero-padded 2-digit prefix (`01_`, `02_`, ...) so files sort alphabetically. Use a short slug for the suffix (`hook`, `context`, `breakdown1_oculos`).
- **`handle_spelling_note`** — only fill if the handle has an unusual spelling. Use the 5-part letter-by-letter pattern from `references/anti-hallucination.md`. Otherwise empty string.

## Adapting the Structure

For shorter carousels, compress the middle:

| Slide count | Structure |
| --- | --- |
| **3** | Hook (text+image) → Climax (text-only) → CTA (text+image) |
| **5** | Hook → Context → Climax → Lesson → CTA |
| **8** | Hook → Context → Origin → Turning Point → Breakdown 1 → Breakdown 2 → Climax + Lesson (one slide) → CTA |
| **12** | Canonical (above) |
| **14+** | Add additional Breakdown slides, or split a long Context into two slides. Don't expand Hook/Lesson/CTA — those benefit from brevity. |

For pure quote/aphorism stacks (3–5 slides, all text-only), drop the narrative arc and use the structure: Hook quote → 2–3 supporting quotes → CTA.

## Roteiro markdown format

In addition to `slides.json`, write a human-readable `roteiro-<topic>.md` for the user to review. Format:

```markdown
# Carrossel — <Topic>

**Display name:** the creator
**Handle:** @yourhandle
**Voice:** First-person the user narrating Enzo Ferrari's story
**Total slides:** 12

---

## Slide 1 — HOOK (text+image)

> Por 32 anos, ninguém viu os olhos desse homem.

**Bottom image:** An extreme close-up of vintage 1960s black-lens Italian sunglasses...

---

## Slide 2 — CONTEXT (text-only)

> O nome dele é Enzo Ferrari.
>
> E a marca que ele criou hoje vale mais do que Bugatti, McLaren e Pagani somadas.
>
> Mas a história que ninguém te conta...

---
```

The user reads this format in 30 seconds and can flag changes before any image is generated.
