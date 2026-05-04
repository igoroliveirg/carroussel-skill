"""Fetch a real licensed photo of a public figure for use as the hook-slide
bottom image in /carroussel.

Strategy (in order):
  1. Wikimedia Commons API with `intitle:"<Name>"` — files whose TITLE names
     the subject. Strong correlation with solo portraits (people don't title
     group meeting photos after one attendee).
  2. Wikimedia Commons API broad keyword search — fallback for figures whose
     dedicated portraits are titled differently.
  3. (TODO) Google Image Scraper with &tbs=sur:cl,isz:l Creative Commons
     filter — for niche figures Wikimedia doesn't have.

Usage:
    python get_subject_photo.py "Dario Amodei" --out ~/carrosseis/dario-amodei/subject/
    # → downloads top N candidates to <out>/candidates/, prints paths,
    #   opens the folder for the user to pick the best one

After the user picks, copy the chosen file to <out>/subject_photo.jpg and
reference it in the manifest's slide entry as "subject_photo_path".

Per feedback_carousel_real_photos_public_figures.md and
feedback_carousel_subject_photo_solo_only.md, the photo MUST be a SOLO
portrait — group shots are useless even if licensed and high-res.
"""

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
ACCEPTED_LICENSES = {
    "CC0", "Public domain", "PD", "CC BY", "CC BY-SA",
    "CC BY 1.0", "CC BY 2.0", "CC BY 2.5", "CC BY 3.0", "CC BY 4.0",
    "CC BY-SA 1.0", "CC BY-SA 2.0", "CC BY-SA 2.5", "CC BY-SA 3.0", "CC BY-SA 4.0",
}
MIN_LONG_EDGE = 1400  # px — anything smaller looks bad on 1024×1280 carousel slot
USER_AGENT = "carroussel-skill/1.0 (the creator personal use)"

# Title patterns that scream "group photo" — auto-reject regardless of resolution
GROUP_SHOT_PATTERNS = [
    r"\bmeets?\b", r"\bmeeting\b", r"\bsummit\b", r"\bconference\b",
    r"\bpanel\b", r"\bgroup photo\b", r"\bdelegation\b", r"\bceremony\b",
    r"\bsigning\b", r"\battendees?\b", r"\bgathering\b", r"\bvisit(ing|s|)\b",
    r"\baudience\b", r"\bforum\b", r"\bsession\b",
    r"\band\s+[A-Z]\w+", r"\bwith\s+[A-Z]\w+",  # "Dario and Sam", "Dario with Elon"
]
GROUP_SHOT_RE = re.compile("|".join(GROUP_SHOT_PATTERNS), re.IGNORECASE)


def wikimedia_search(query: str, limit: int = 20) -> list[dict]:
    """Search Wikimedia Commons for files matching the query.

    Returns a list of candidates with: title, url, width, height, license, license_short.
    """
    params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "generator": "search",
        "gsrsearch": query,
        "gsrlimit": limit,
        "gsrnamespace": 6,  # File: namespace
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 2048,
    }
    url = f"{WIKIMEDIA_API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read())

    pages = (data.get("query") or {}).get("pages") or {}
    candidates = []
    for page in pages.values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata") or {}
        license_short = (meta.get("LicenseShortName") or {}).get("value", "")
        license_name = (meta.get("License") or {}).get("value", "")
        candidates.append({
            "title": page.get("title", ""),
            "url": info.get("url", ""),
            "thumb_url": info.get("thumburl", info.get("url", "")),
            "width": info.get("width", 0),
            "height": info.get("height", 0),
            "mime": info.get("mime", ""),
            "license_short": license_short,
            "license": license_name,
            "description_url": info.get("descriptionurl", ""),
        })
    return candidates


def is_likely_solo(title: str, name: str) -> tuple[bool, str]:
    """Heuristic: does the title look like a solo portrait of `name`?

    True when the title is the subject's name (optionally with year, location,
    "(cropped)", etc.) and contains no group-shot keywords.
    """
    # Strip "File:" prefix and extension
    bare = re.sub(r"^File:", "", title)
    bare = re.sub(r"\.\w+$", "", bare)
    if GROUP_SHOT_RE.search(bare):
        return False, f"group-shot keyword in title: '{bare}'"
    # Title should mention the subject's name
    name_re = re.compile(re.escape(name), re.IGNORECASE)
    if not name_re.search(bare):
        return False, f"subject name not in title: '{bare}'"
    return True, ""


def is_acceptable(c: dict, name: str | None = None) -> tuple[bool, str]:
    """Check license, dimensions, and (if name given) solo-shot heuristics."""
    license_str = (c.get("license_short") or c.get("license") or "").strip()
    if not any(license_str.startswith(allowed) for allowed in ACCEPTED_LICENSES):
        return False, f"license '{license_str}' not in accepted set"
    long_edge = max(c.get("width", 0), c.get("height", 0))
    if long_edge < MIN_LONG_EDGE:
        return False, f"long edge {long_edge}px < {MIN_LONG_EDGE}px minimum"
    if not (c.get("mime") or "").startswith("image/"):
        return False, f"mime '{c.get('mime')}' is not an image"
    if name:
        ok, reason = is_likely_solo(c["title"], name)
        if not ok:
            return False, reason
    return True, ""


def score_candidate(c: dict, name: str) -> float:
    """Higher = better. Prefer titles that ARE just the name, prefer (cropped)
    suffix, prefer reasonable resolution (8MP+ is plenty; 24MP group shots
    aren't better than 4MP portraits)."""
    title = re.sub(r"^File:", "", c["title"])
    title = re.sub(r"\.\w+$", "", title)
    score = 0.0
    bare = title.strip()
    name_lower = name.lower()
    if bare.lower() == name_lower:
        score += 50  # exact-name title — almost always a solo portrait
    if "(cropped)" in bare.lower():
        score += 30  # explicitly cropped to the subject
    # Title brevity: shorter titles tend to be solo portraits
    extra_words = max(0, len(bare.split()) - len(name.split()))
    score -= extra_words * 2
    # Resolution sweet spot: 1400–4000 long edge. Above that adds little.
    long_edge = max(c["width"], c["height"])
    score += min(long_edge, 4000) / 100
    return score


def download(url: str, dest: Path, retries: int = 3) -> None:
    """Download with retry on 429 (rate limit)."""
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as resp:
                dest.write_bytes(resp.read())
            return
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429 and attempt < retries - 1:
                wait = 2 ** (attempt + 1)
                print(f"    rate-limited, waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            raise
        except Exception as e:
            last_err = e
            raise
    if last_err:
        raise last_err


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Subject name to search for, e.g. \"Dario Amodei\"")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--top", type=int, default=5, help="Max candidates to download")
    parser.add_argument("--no-open", action="store_true", help="Skip opening the folder")
    args = parser.parse_args()

    out_dir = Path(args.out).expanduser()
    candidates_dir = out_dir / "candidates"
    candidates_dir.mkdir(parents=True, exist_ok=True)

    name = args.name

    # Pass 1: intitle:"<Name>" — strong solo-portrait signal
    print(f"[1/2] Searching Wikimedia by title: intitle:\"{name}\"", flush=True)
    intitle_query = f'intitle:"{name}"'
    pass1 = wikimedia_search(intitle_query, limit=30)
    print(f"      {len(pass1)} raw hits", flush=True)

    accepted: list[dict] = []
    seen_titles: set[str] = set()
    for c in pass1:
        if c["title"] in seen_titles:
            continue
        ok, reason = is_acceptable(c, name=name)
        if ok:
            accepted.append(c)
            seen_titles.add(c["title"])
        else:
            print(f"      - reject {c['title']}: {reason}", flush=True)

    # Pass 2: broad search if intitle came up dry
    if len(accepted) < args.top:
        print(f"\n[2/2] Augmenting with broad search: \"{name}\"", flush=True)
        pass2 = wikimedia_search(name, limit=30)
        print(f"      {len(pass2)} raw hits", flush=True)
        for c in pass2:
            if c["title"] in seen_titles:
                continue
            ok, reason = is_acceptable(c, name=name)
            if ok:
                accepted.append(c)
                seen_titles.add(c["title"])
            else:
                print(f"      - reject {c['title']}: {reason}", flush=True)

    if not accepted:
        print(
            "\nNO ACCEPTABLE WIKIMEDIA HITS.\n"
            "Fallbacks (in order):\n"
            "  1. Try a different search term (full name, alternate spelling)\n"
            "  2. Use the Google Image Scraper with &tbs=sur:cl,isz:l filter (TODO)\n"
            "  3. Ask the user to provide a photo directly",
            flush=True,
        )
        sys.exit(2)

    # Score and rank
    accepted.sort(key=lambda c: -score_candidate(c, name))
    chosen = accepted[: args.top]

    print(f"\n{len(chosen)} accepted solo-portrait candidate(s). Downloading...", flush=True)
    manifest = []
    for i, c in enumerate(chosen, start=1):
        ext = Path(urllib.parse.urlparse(c["url"]).path).suffix or ".jpg"
        safe_title = c["title"].replace("File:", "").replace(" ", "_")
        local_name = f"{i:02d}_{safe_title}"
        if not local_name.lower().endswith(ext.lower()):
            local_name += ext
        local = candidates_dir / local_name
        try:
            download(c["url"], local)
            score = score_candidate(c, name)
            print(
                f"  ✓ {local.name}  ({c['width']}×{c['height']}, "
                f"{c['license_short']}, score={score:.0f})",
                flush=True,
            )
            manifest.append({
                "rank": i,
                "local_path": str(local),
                "title": c["title"],
                "dimensions": f"{c['width']}×{c['height']}",
                "license": c["license_short"],
                "description_url": c["description_url"],
                "score": round(score, 1),
            })
        except Exception as e:
            print(f"  ✗ {c['title']}: {e}", flush=True)

    (candidates_dir / "candidates.json").write_text(json.dumps(manifest, indent=2))

    print(f"\nCandidates saved to: {candidates_dir}", flush=True)
    print("\nNEXT STEP — pick the best one (verify it's actually the right person):", flush=True)
    print(f"  cp <chosen_candidate> {out_dir}/subject_photo.jpg", flush=True)
    print(f"  Then add 'subject_photo_path' to the slide in slides.json.", flush=True)

    if not args.no_open:
        import subprocess
        subprocess.run(["open", str(candidates_dir)], check=False)


if __name__ == "__main__":
    main()
