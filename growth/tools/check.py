"""Checks a post spec against growth/BRAND.md before anything is rendered or posted.

Usage: python3 growth/tools/check.py growth/posts/<id>/post.json
Exits 1 and lists every problem if the post breaks a rule.
"""
import json
import re
import sys

TEMPLATES = {"cover", "ledger", "screen", "quote", "end"}
ART = {"sun", "moon", "flower", "sprout", "lamp", "tree", None}
# Only screens with nothing that reads as a treatment or a supplement. plan-day.jpg and
# todo-day.jpg show supplements from a real plan, so they stay off posts until recaptured
# with the neutral demo plan (growth/backlog.md).
SHOTS = {"today-day.jpg", "today-night.jpg", "progress-week.jpg"}
CLIPS = {"lockscreen.mp4"}
PILLARS = {"night", "visit", "plan", "caregivers", "switching", "app", "parent"}

# Words and ideas we never put out (product principles 2 and 3, DESIGN.md §2 and §9).
BANNED = [
    r"\bcur(e|es|ed|ing)\b", r"\bheal(s|ed|ing)?\b", r"\btreat(s|ed|ing)?\b", r"\bremed(y|ies)\b", r"\bsooth(e|es|ed|ing)\b", r"\bcalms\b",
    r"\breduc(e|es|ed|ing) (flares?|itch(ing)?|symptoms)\b", r"\bflare[- ]free\b", r"\bclear skin\b",
    r"\bsteroids?\b", r"\btsw\b", r"withdrawal", r"\bsupplements?\b", r"\bdetox\b", r"\bprotocol\b",
    r"\bcauses?\b", r"\btriggers? (your|their|the) (eczema|flare)", r"\bproven\b", r"\bclinically\b",
    r"\b(doctor|dermatologist)[- ]approved\b", r"\bguarantee", r"\bmiracle\b",
    r"\bstreaks?\b", r"\byou missed\b", r"\bdon'?t miss\b", r"\bfailed?\b", r"\bbad parent\b",
    r"\bunlock\b", r"\bpowerful\b", r"\bget started\b", r"\bgame[- ]?changer\b", r"\bhack\b",
    r"\bbefore (and|&) after\b",
]
CAPS_OK = {"PDF", "CSV", "AM", "PM", "ID", "OK", "NEA", "iPhone", "App"}
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")

LIMITS = {"kicker": 60, "headline": 70, "lede": 160, "caption": 110, "note": 140, "row": 48, "row_meta": 16}


def texts(post):
    for k in ("caption", "pin_title", "pin_description"):
        if post.get(k):
            yield k, post[k]
    for i, s in enumerate(post.get("slides", []), 1):
        for k in ("kicker", "headline", "lede", "caption", "note", "cta", "where"):
            if s.get(k):
                yield f"slide {i} {k}", s[k]
        for r in s.get("rows", []):
            for cell in r:
                yield f"slide {i} row", cell


def check(post):
    problems = []
    for key in ("id", "no", "pillar", "link", "caption", "pin_title", "pin_description", "slides"):
        if key not in post:
            problems.append(f"missing {key}")
    if post.get("pillar") not in PILLARS:
        problems.append(f"pillar must be one of {sorted(PILLARS)}")
    if post.get("theme", "day") not in ("day", "night"):
        problems.append("theme must be day or night")
    link = post.get("link", "")
    if not link.startswith("/"):
        problems.append("link must be a path on calicare.vercel.app, like /get or /eczemawise")
    slides = post.get("slides", [])
    if not 1 <= len(slides) <= 7:
        problems.append("posts have 1 to 7 slides")
    if slides and slides[0].get("t") not in ("cover", "quote", "screen"):
        problems.append("the first slide is a cover, quote or screen")
    if len(slides) > 1 and slides[-1].get("t") != "end":
        problems.append("carousels end with the end slide")

    for i, s in enumerate(slides, 1):
        t = s.get("t")
        if t not in TEMPLATES:
            problems.append(f"slide {i}: template must be one of {sorted(TEMPLATES)}")
        if s.get("art") not in ART:
            problems.append(f"slide {i}: art must be one of the six ink drawings")
        if t == "screen":
            if s.get("shot") not in SHOTS:
                problems.append(f"slide {i}: shot must be a real app screen in web/shots/")
            if s.get("clip") and s["clip"] not in CLIPS:
                problems.append(f"slide {i}: clip must be one of {sorted(CLIPS)}")
        if t != "end" and not s.get("headline"):
            problems.append(f"slide {i}: needs a headline")
        if t == "ledger" and not 2 <= len(s.get("rows", [])) <= 5:
            problems.append(f"slide {i}: ledger has 2 to 5 rows")
        for k in ("kicker", "headline", "lede", "caption", "note"):
            if s.get(k) and len(s[k]) > LIMITS[k]:
                problems.append(f"slide {i}: {k} is {len(s[k])} characters (max {LIMITS[k]})")
        for r in s.get("rows", []):
            if len(r[0]) > LIMITS["row"]:
                problems.append(f"slide {i}: row '{r[0][:20]}…' is too long (max {LIMITS['row']})")
            if len(r) > 1 and r[1] and len(r[1]) > LIMITS["row_meta"]:
                problems.append(f"slide {i}: row note '{r[1]}' is too long (max {LIMITS['row_meta']})")

    if len(post.get("caption", "")) > 1500:
        problems.append("caption is over 1500 characters")
    tags = post.get("hashtags", [])
    if len(tags) > 5:
        problems.append("use at most 5 hashtags")
    for tag in tags:
        if re.search(r"tsw|steroid|cure|heal", tag, re.I):
            problems.append(f"hashtag #{tag} is not allowed")
    if len(post.get("pin_title", "")) > 100:
        problems.append("pin_title is over 100 characters")
    if len(post.get("pin_description", "")) > 480:
        problems.append("pin_description is over 480 characters")

    for where, text in texts(post):
        low = text.lower()
        for pat in BANNED:
            if re.search(pat, low):
                problems.append(f"{where}: '{re.search(pat, low).group(0)}' is not allowed")
        if EMOJI.search(text):
            problems.append(f"{where}: no emoji")
        for word in re.findall(r"\b[A-Z]{3,}\b", text):
            if word not in CAPS_OK:
                problems.append(f"{where}: no all-caps words ({word})")
        if "!" in text:
            problems.append(f"{where}: no exclamation marks; keep it calm")
    if post.get("pillar") != "switching":
        for where, text in texts(post):
            if "eczemawise" in text.lower():
                problems.append(f"{where}: mention EczemaWise only in 'switching' posts")
    return problems


if __name__ == "__main__":
    post = json.load(open(sys.argv[1]))
    problems = check(post)
    if problems:
        print("\n".join(f"- {p}" for p in problems))
        sys.exit(1)
    print("ok")
