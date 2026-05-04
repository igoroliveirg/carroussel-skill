# Anti-Hallucination — Locking Down In-Image Text

The model has two consistent failure modes when rendering text inside an image:

1. **Body text invention** — for short bodies (a single sentence hook, a tight aphorism), the model tends to fill the empty space with invented supporting paragraphs, often plausible-sounding but completely fabricated.
2. **Handle / spelling auto-correction** — when a handle, name, or word has an unusual spelling (missing letter, doubled letter, transposed letters), the model "corrects" it to the expected spelling. This happens silently — you only catch it when you audit the rendered slide.

Both were diagnosed during the the creator / Enzo Ferrari production. Both have proven fixes.

## Fix 1 — BEGIN/END BODY TEXT delimiter block

Wrap the body text in explicit verbatim delimiters with an exclusivity instruction. This is the single most reliable anti-hallucination pattern we have.

```
Body text — render the following text VERBATIM and ONLY this text. Do NOT add, expand, paraphrase, invent, or append additional sentences, paragraphs, attributions, or context. The text below is the COMPLETE and EXCLUSIVE body content. If it is short, leave the rest of the body area as empty dark background — do not fill it with extra writing. Render in large white sans-serif, generous line-height ~1.4, multi-paragraph with visible double line breaks between paragraphs, all Brazilian Portuguese diacritics correct (â, ê, ô, ã, õ, é, á, í, ó, ú, ç, à):

>>> BEGIN BODY TEXT (verbatim, exclusive) >>>
{body_text}
<<< END BODY TEXT (no further text after this) <<<
```

And reinforce it in the constraints block at the end of the prompt:

```
- ABSOLUTELY NO additional body text beyond what is shown in the BEGIN/END BODY TEXT block above. Do not add a second paragraph, do not invent backstory, do not append a quote attribution, do not add a question. The text shown is the exclusive, complete body.
```

### Why this works

The triple-delimiter pattern (`>>> BEGIN ... <<<`) is visually distinct, semantically explicit, and reinforced from two angles (the body instruction and the constraints block). The model treats the bracketed content as a literal asset to render rather than a starting point to expand.

The "if short, leave the rest empty" instruction is the load-bearing line for short hooks. Without it, the model defaults to "make it look like a real X post" and fills the space.

### When you still get hallucination

Strengthen progressively:
1. Add specific examples of what NOT to invent: "do not invent a date", "do not invent a quote", "do not add 'thread 🧵' or 'fio 👇'"
2. State the exact line count expected: "The body has exactly 1 sentence. Do not render any other text in the body area."
3. Move the constraint to the very last line of the prompt — the model weights recent instructions more heavily

## Fix 2 — Letter-by-letter spelling for handles

When a handle has an unusual spelling, the model auto-corrects on ~40% of generations. Counter this by spelling the handle character-by-character with explicit anti-correction language.

### Example: `@yourhandle` (note the missing "i" between "t" and "j")

```
- Handle in muted gray (#71767B), smaller, EXACTLY: "@yourhandle" — render this character-by-character: at-sign, then the letters i, g, o, r, g, o, n, t, j, o. Notice there is NO letter "i" between "t" and "j". The handle is "yourhandle" (10 characters), NOT "yourhandle" (11 characters). Do not auto-correct or "fix" this spelling — the handle is intentionally "yourhandle" without the second "i".
```

### Pattern

For any string the model might "fix", state:
1. **The exact string in quotes** — `EXACTLY: "@handle"`
2. **Character list** — `at-sign, then the letters x, y, z, ...`
3. **Negation of the expected error** — `there is NO letter "X" between "Y" and "Z"`
4. **Character count comparison** — `(N characters), NOT "wrongspelling" (N+1 characters)`
5. **Explicit anti-correction note** — `Do not auto-correct or "fix" this spelling — it is intentional`

This 5-part pattern caught the handle issue ~95% of the time on retry. The remaining 5% are caught in the audit pass and re-run via `--only`.

### Common cases requiring letter-by-letter spelling

- Brazilian Portuguese diacritics that the model might drop or substitute (`Açaí` not `Acai`)
- Brand names with intentional misspellings (`Gud`, `Lyft`, `Tumblr`)
- Personal handles with truncated letters (`yourhandle`, `mrlrn`)
- Foreign words the model might "translate" (`über`, `naïve`, `façade`)
- Hashtags with unusual capitalization (`#StopAAPIHate`)

## Fix 3 — The audit pass

No prompt is bulletproof. After generation, **manually open every slide** and check:

| Element | What to verify |
| --- | --- |
| Display name | Exact spelling, exact capitalization |
| Handle | Exact spelling — pixel-by-pixel match |
| Diacritics | Every accented vowel rendered correctly |
| Body text | Verbatim match — no invented sentences, no missing paragraphs |
| Avatar | Same face/shape across all slides |
| Constraints | No timestamp, no metrics, no action bar, no IG dots |

Use a one-line `find` to open the directory:

```bash
open ~/carrosseis/example/
```

Then preview each PNG. For a 12-slide carousel this takes about 2 minutes.

For misses, retry with `--only`:

```bash
python scripts/carousel.py --only 2,3,10
```

## Don't trust silence

The model never tells you it auto-corrected something. The only signal is the rendered image. Treat every generation as suspect until audited.

The Enzo Ferrari run had 5 of 12 slides with the wrong handle — caught only on manual audit. If we'd shipped without auditing, the carousel would have gone live with a typo on 42% of slides.
