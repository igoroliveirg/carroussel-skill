---
name: Carousel Subject Photo — Solo Portraits Only, Never Group Shots
description: When fetching real photos for a public figure's hook slide, the photo MUST be a solo/close-up of that person — group meetings, summits, or photos where the subject is one of many faces are useless even if licensed and high-res
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For `/carroussel` hook slides featuring real public figures, the fetched subject photo must be a **solo portrait or close-up** where the subject's face is dominant in the frame — at least 30% of the image height. Group photos, summit attendee shots, conference panels, or anything where the subject is one of N faces are USELESS for this purpose, even if perfectly licensed and 6000×4000.

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). My first Wikimedia search returned the UK Downing Street "Prime Minister meets with AI developers" group photos at 6000×4000 CC BY 2.0 — technically perfect, but Dario was a tiny background figure. The hook slide cropped to those would either show the wrong person prominently or zoom into a blurry pixel mess. The reader's first reaction must be "that's clearly Dario," not "who am I looking for in this group?"

**How to apply (search strategy fix):**

1. **Search by `intitle:` first** — Wikimedia's `gsrsearch=intitle:"<Name>"` returns files where the name is in the FILENAME, which strongly correlates with solo portraits (people don't title group meeting photos after one attendee). Use this BEFORE the broader keyword search.

2. **Reject filenames that scream group-shot.** Auto-reject patterns in title:
   - "meets with", "meeting", "summit", "conference", "panel", "group photo", "delegation", "ceremony", "signing", "attendees"
   - Any title containing 3+ proper nouns (likely lists multiple people)

3. **Prefer titles like:**
   - "<Name>.jpg", "<Name> portrait.jpg", "<Name> 2023.jpg", "<Name> headshot.jpg", "<Name> at <event> (cropped).jpg"
   - Titles with "(cropped)" suffix are GOLD — usually solo headshots cropped from a group shot specifically because the subject was the focus

4. **Aspect ratio is NOT a quality signal — face-dominance is.** The carousel bottom slot is HORIZONTAL (wide), so landscape sources are fine; portrait sources also work because the model crops tight on the face. What matters is whether the subject's face occupies enough of the source frame to crop into a clean wide thumbnail. Group photos at 6000×4000 fail this even though their resolution is huge.

5. **Show the user a contact-sheet preview, not a folder full of full-res files.** Build a small HTML or use `qlmanage -t` to generate thumbnails. The user verifies "yes that's the person, and he's the focus" in 5 seconds instead of opening 5 files.

6. **If everything found is a group shot:** report this and fall back — Google Image Scraper (`&tbs=sur:cl,isz:l` for large CC images), or ask user to provide a photo. Do NOT settle for a group shot just because it's licensed.

**Quality bar (updated):**
- Subject's face occupies ≥ 30% of image height
- Single dominant subject (no other faces of similar size in frame)
- Min long-edge: 1400 px (unchanged)
- Reject: group photos, panel shots, signing ceremonies, photos where the subject wears sunglasses obscuring the face (unless deliberate like Enzo Ferrari)
