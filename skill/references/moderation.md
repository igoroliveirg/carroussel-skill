# OpenAI Moderation — What Trips It in Business Carousels

OpenAI's image moderation surface is opaque and often surprising. This doc captures the patterns that returned `400 image_generation_user_error` with `safety_violations=[abuse]` (or similar) during the Enzo Ferrari / the creator carousel production, and the language patterns that resolved them without losing the story's edge.

## What the error looks like

```
openai.BadRequestError: Error code: 400 - {
  'error': {
    'code': 'image_generation_user_error',
    'message': 'Your request was rejected as a result of our safety system.',
    'safety_violations': ['abuse']
  }
}
```

The `safety_violations` value is usually `abuse`. Sometimes `violence`, occasionally `harassment`. The system gives you no specifics — you have to diagnose by isolating which slide / which language triggered it.

## Triggers we hit (and the fixes)

### 1. Aggressive verbs in business conflict narratives

**Triggered:**
> "Eu rasguei o contrato em cima da mesa. Mandei a Ford à merda."

The verb `rasguei` (tore up) + `mandei à merda` (told to fuck off) registered as personal aggression even though it was a 60-year-old business anecdote.

**Fix:** Soften the verbs while preserving the story's energy.
> "Levantei da mesa e cancelei o acordo na frente dos advogados."

Same beat, same payoff, no aggression vocabulary.

**Pattern:** Replace verbs of destruction (rasguei, quebrei, destruí, arrasei) and curse-driven dismissal (mandei à merda, foda-se, etc.) with verbs of decision (levantei, cancelei, recusei, virei as costas, encerrei).

### 2. Real-person depictions in conflict scenes

**Triggered:**
> A 2-photo collage: an Italian engineer (clearly Enzo Ferrari) on the left, an American executive (clearly Henry Ford II) on the right, glaring across a boardroom table.

The composition read as "depicting a confrontation between two identifiable real people."

**Fix:** Two changes —
1. Drop the side-by-side collage. Use one photo, neutral subject (the cars, not the men).
2. If you must show people, make them generic ("an elderly Italian man in suit and dark glasses, no specific likeness") and never paired against another real-person stand-in.

**Pattern:** Don't visually pit one identifiable person against another, even via stand-ins. Single neutral imagery is always safer for business-conflict narratives.

### 3. Two-photo collages reading as corporate/national rivalry

**Triggered:**
> A side-by-side: Italian factory floor on the left, American corporate boardroom on the right.

Even without people, the pairing read as "Italy vs USA" or "craft vs capital" conflict.

**Fix:** Replace with a single image. Either Italian factory OR boardroom, not both juxtaposed. The Tallis design works fine with one bottom image — the collage was never load-bearing.

**Pattern:** Avoid any 2-up composition that could read as "X vs Y" — country vs country, brand vs brand, era vs era, generation vs generation.

### 4. Death / mortality language with named real people

**Triggered:**
> "No dia em que Dino morreu nos braços de Enzo Ferrari, o pai..."

Specific named-person death descriptions sometimes trip the filter, especially when the prompt also includes a portrait of the dying person.

**Fix:** Keep the narrative beat in the body text (it's just text — the model renders it as text-on-card, not as visual). Remove any imagery that depicts death or dying. For the bottom image, choose something thematic and neutral — a vintage workshop at dusk, a closed factory door, a single empty desk.

**Pattern:** Heavy emotional/mortality content in body text is fine; pair it with neutral, non-illustrative imagery.

### 5. Curse words in body text

**Triggered:**
> "à merda", and other Portuguese profanity.

**Fix:** The Tallis aesthetic is high-conviction but not vulgar. Replace profanity with declarative finality.

**Pattern:** "Mandei à merda" → "Cancelei", "Encerrei", "Saí da mesa". The bite comes from the decision, not the cursing.

## Prevention checklist (run on each prompt before sending)

- [ ] No verbs of destruction (rasguei, quebrei, destruí, arrasei)
- [ ] No profanity in body text
- [ ] No 2-photo collages, especially for conflict-themed slides
- [ ] No image depicting two identifiable real people in opposition
- [ ] No death/violence imagery (text is fine, imagery is risky)
- [ ] No "X vs Y" visual juxtapositions (country, brand, era, generation)
- [ ] Bottom images skew toward objects, places, atmospheres — not people in conflict

## When you do hit a moderation block

1. **Identify the offending slide** — the error doesn't tell you which one. If you batched, retry slides one at a time to find the trigger.
2. **Read the body text aloud** for aggressive verbs, curses, named-person violence.
3. **Read the bottom image description aloud** for collages, conflict pairings, real-person depictions.
4. **Soften, don't shrink** — keep the story length and beats; lower the verb energy and switch to neutral imagery.
5. **Retry with `--only N`** to validate just that slide.

## What does NOT trigger moderation (safe to use)

- Emotional vulnerability and grief (in text)
- Business decisions, contract cancellations, partnership endings
- Death dates and historical mortality facts (in text, with neutral imagery)
- Industrial decline, factory closures, corporate failures (in text)
- Identifiable real people described neutrally (one at a time, no conflict pairing)
- Profanity in user's spoken voice notes — only the in-image text gets moderated

## When to ask the user

If the story genuinely requires aggressive language or conflict imagery (rare in business narratives, common in true-crime / political stories), tell the user the moderation pattern is blocking it and offer two paths:

1. Soften the language and keep the slide (lose some bite)
2. Restructure the slide to a different beat (lose the slide, gain editorial flexibility)

Don't silently bowdlerize — surface the tradeoff so the user picks.
