#!/usr/bin/env python3
"""
post_review_scorer.py — full pre-publish Instagram post review.

Combines caption quality, hashtag quality, format-fit, and accessibility
into one PUBLISH / REVISE / HOLD verdict with a priority-ordered fix list.
This is the primary entry point for the instagram-post-review skill — run
this first; drop to caption_hook_analyzer.py or hashtag_auditor.py only
when you need the isolated sub-report.

Self-contained (stdlib only, no imports from the sibling scripts) so it
stays portable if this file is copied out on its own.

Usage:
  python3 post_review_scorer.py --caption caption.txt --hashtags "#a,#b,#c" --format reel --has-alt-text
  python3 post_review_scorer.py --caption caption.txt --format carousel
  python3 post_review_scorer.py --sample
"""

import argparse
import json
import re
from pathlib import Path
from typing import Any

HOOK_WINDOW_CHARS = 125
MAX_CAPTION_CHARS = 2200
RECOMMENDED_TAG_MIN, RECOMMENDED_TAG_MAX = 3, 8

CURIOSITY_MARKERS = [
    r"\bsecret\b", r"\bmistake\b", r"\bnobody (tells|talks about)\b",
    r"\bhere'?s why\b", r"\bstop doing\b", r"\btruth about\b",
    r"\bwhat (i|we) (learned|wish)\b", r"\bthe (one|real) reason\b",
    r"\bunpopular opinion\b",
]
CTA_PATTERNS = [
    r"\bsave this\b", r"\bshare (this|with)\b", r"\bcomment\b",
    r"\bdm (me|us)\b", r"\blink in bio\b", r"\btag (a|someone)\b",
    r"\bfollow for\b", r"\bswipe (to|for)\b",
]
BAIT_PATTERNS = [
    r"\blike (this|if)\b", r"\bdouble tap if\b", r"\bcomment [a-z0-9]+ if\b",
]
SWIPE_CUES = [r"\bswipe\b", r"\btap through\b", r"\bnext slide\b", r"\bkeep swiping\b"]

FORMATS = ["reel", "carousel", "single", "story"]

# What each format's ranking signal actually leans on. This is a review
# checklist, not a ranking-model reimplementation — see references/
# algorithm_signals_2026.md for the sourcing.
FORMAT_NOTES = {
    "reel": "Reels ranking leans on watch time / replays / sends in the first 1-3 seconds — the caption hook matters less than the first frame, but a weak caption hook still costs saves and comments.",
    "carousel": "Carousel ranking leans on swipe-through / completion rate — a caption with no reason to swipe (no 'swipe to see...' cue) leaves that signal on the table.",
    "single": "Single-image posts lean hardest on caption + hashtag quality since there's no watch-time or swipe signal to lean on.",
    "story": "Stories aren't scored by this tool's caption/hashtag model — story engagement (replies, sticker taps, exits) works differently; run this only for feed-style Story content with a caption.",
}


def _count(patterns: list, text: str) -> int:
    return sum(1 for p in patterns if re.search(p, text))


def score_caption(caption: str) -> dict[str, Any]:
    lower = caption.lower()
    hook_lower = caption[:HOOK_WINDOW_CHARS].lower()
    words = caption.split()
    word_count = len(words)
    char_count = len(caption)

    hook_techniques = (
        (1 if _count(CURIOSITY_MARKERS, hook_lower) else 0)
        + (1 if re.search(r"\byou\b|\byour\b", hook_lower) else 0)
        + (1 if re.search(r"\d", caption[:HOOK_WINDOW_CHARS]) else 0)
        + (1 if "?" in caption[:HOOK_WINDOW_CHARS] else 0)
    )
    hook_score = min(100, hook_techniques * 28)

    if 40 <= word_count <= 150:
        length_score = 100
    elif word_count < 40:
        length_score = max(20, int(word_count / 40 * 100))
    else:
        length_score = max(20, 100 - (word_count - 150) // 5)
    if char_count > MAX_CAPTION_CHARS:
        length_score = min(length_score, 10)

    cta_hits = _count(CTA_PATTERNS, lower)
    bait_hits = _count(BAIT_PATTERNS, lower)
    cta_score = (100 if cta_hits > 0 else 0) - (40 if bait_hits > 0 else 0)
    cta_score = max(0, cta_score)

    line_breaks = caption.count("\n")
    readability_score = 50 if line_breaks >= 2 else (25 if line_breaks == 1 else 0)
    readability_score += 30 if word_count > 0 else 0

    composite = int(round(hook_score * 0.35 + length_score * 0.20 + cta_score * 0.25 + min(readability_score, 100) * 0.20))
    return {
        "score": composite, "word_count": word_count, "char_count": char_count,
        "hook_score": hook_score, "cta_hits": cta_hits, "bait_hits": bait_hits,
        "over_limit": char_count > MAX_CAPTION_CHARS,
    }


def score_hashtags(tags: list[str], caption: str) -> dict[str, Any]:
    n = len(tags)
    if RECOMMENDED_TAG_MIN <= n <= RECOMMENDED_TAG_MAX:
        count_score = 100
    elif n == 0:
        count_score = 40
    elif n < RECOMMENDED_TAG_MIN:
        count_score = 65
    elif n <= 15:
        count_score = 70
    else:
        count_score = 30
    caption_words = set(re.findall(r"[a-z0-9]+", caption.lower()))
    dup = [t for t in tags if t.lower().lstrip("#") in caption_words]
    dup_score = 100 if not dup else max(40, 100 - 15 * len(dup))
    composite = int(round(count_score * 0.65 + dup_score * 0.35))
    return {"score": composite, "count": n, "duplicates": dup}


def review(caption: str, hashtags: list[str], fmt: str, has_alt_text: bool, hashtag_location: str) -> dict[str, Any]:
    cap = score_caption(caption)
    tags = score_hashtags(hashtags, caption)

    format_score = 100
    format_notes = []
    if fmt == "carousel" and not _count(SWIPE_CUES, caption.lower()):
        format_score -= 25
        format_notes.append("No swipe cue in the caption ('swipe to see...') — carousel completion rate is a ranking signal, give people a reason to keep swiping")
    if fmt == "reel" and cap["hook_score"] < 56:
        format_notes.append("Reels lean on the first-frame hook more than the caption, but pair it with a strong caption hook to convert views into saves/comments")

    a11y_score = 100 if has_alt_text else 40
    a11y_note = None if has_alt_text else "No alt text set — add a custom alt text description (Advanced Settings > Accessibility) both for accessibility and for an extra searchable-keyword surface"

    placement_note = None
    if hashtag_location == "caption" and tags["count"] > 5:
        placement_note = "Hashtags in the caption body are fine — Instagram has confirmed first-comment and in-caption tags carry equal weight since 2021. Move them to the first comment only for caption cleanliness, not for reach."

    weights = {"caption": 0.40, "hashtags": 0.20, "format": 0.20, "a11y": 0.20}
    composite = int(round(
        cap["score"] * weights["caption"]
        + tags["score"] * weights["hashtags"]
        + format_score * weights["format"]
        + a11y_score * weights["a11y"]
    ))
    if cap["over_limit"]:
        composite = min(composite, 25)

    verdict = "PUBLISH" if composite >= 80 else ("REVISE" if composite >= 50 else "HOLD")

    fixes = []
    if cap["over_limit"]:
        fixes.append(f"Caption exceeds {MAX_CAPTION_CHARS} chars and will be truncated — cut it before anything else matters")
    if cap["hook_score"] < 56:
        fixes.append("Rewrite the opening line: put a number, a question, or a curiosity gap in the first 125 characters")
    if cap["bait_hits"] > 0:
        fixes.append("Remove engagement-bait phrasing ('like if...') — replace with a specific CTA")
    elif cap["cta_hits"] == 0:
        fixes.append("Add one specific CTA (save / comment / DM)")
    if not has_alt_text:
        fixes.append(a11y_note)
    if tags["duplicates"]:
        fixes.append(f"{len(tags['duplicates'])} hashtag(s) just restate a caption word — swap for tags that add new discovery surface")
    if tags["count"] > 15:
        fixes.append(f"Trim hashtags from {tags['count']} to 3-8 highly specific tags")
    fixes.extend(format_notes)

    return {
        "composite_score": composite,
        "verdict": verdict,
        "format": fmt,
        "format_note": FORMAT_NOTES.get(fmt),
        "sub_scores": {
            "caption": cap["score"],
            "hashtags": tags["score"],
            "format_fit": format_score,
            "accessibility": a11y_score,
        },
        "placement_note": placement_note,
        "top_fixes": [f for f in fixes if f][:6],
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Instagram Post Review",
        "",
        f"**Format:** {result['format']}",
        f"**Composite Score:** {result['composite_score']}/100 — **{result['verdict']}**",
        "",
        "## Sub-Scores",
        "",
        "| Signal | Score |",
        "|---|---|",
    ]
    for name, score in result["sub_scores"].items():
        lines.append(f"| {name.replace('_', ' ').title()} | {score}/100 |")
    if result.get("format_note"):
        lines += ["", f"**Format note:** {result['format_note']}"]
    if result.get("placement_note"):
        lines += ["", f"**Hashtag placement:** {result['placement_note']}"]
    lines += ["", "## Priority Fixes (in order)", ""]
    if result["top_fixes"]:
        for i, fix in enumerate(result["top_fixes"], 1):
            lines.append(f"{i}. {fix}")
    else:
        lines.append("None — this post clears every checked signal. Publish.")
    return "\n".join(lines)


SAMPLE_CAPTION = """we made every mistake in our first year of freelancing (so you don't have to)

Here's what nobody tells you when you go full-time:

1. Clients ghost. Build a pipeline of 3x more leads than you think you need.
2. "Exposure" doesn't pay rent. Price for the outcome, not the hours.
3. Your first "no" is data, not rejection.

Save this so you don't repeat it. What's the lesson that cost YOU the most?"""
SAMPLE_HASHTAGS = ["freelancetips", "smallbusinessowner", "creativeentrepreneur"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--caption", help="Path to a caption text file")
    p.add_argument("--caption-text", help="Caption text inline (alternative to --caption)")
    p.add_argument("--hashtags", default="", help="Comma-separated hashtags")
    p.add_argument("--format", choices=FORMATS, default="single", help="Post format (default: single)")
    p.add_argument("--has-alt-text", action="store_true", help="Set if custom alt text has been added to the image/cover")
    p.add_argument("--hashtag-location", choices=["caption", "first_comment"], default="caption")
    p.add_argument("--output", choices=["markdown", "json"], default="markdown")
    p.add_argument("--sample", action="store_true", help="Run with a built-in sample post")
    args = p.parse_args()

    if args.sample:
        caption = SAMPLE_CAPTION
        hashtags = SAMPLE_HASHTAGS
        fmt = "carousel"
        has_alt_text = False
        hashtag_location = "caption"
    else:
        if args.caption:
            caption = Path(args.caption).read_text(encoding="utf-8")
        elif args.caption_text:
            caption = args.caption_text
        else:
            p.error("must specify --caption, --caption-text, or --sample")
        hashtags = [t for t in args.hashtags.split(",") if t.strip()]
        fmt = args.format
        has_alt_text = args.has_alt_text
        hashtag_location = args.hashtag_location

    result = review(caption, hashtags, fmt, has_alt_text, hashtag_location)
    if args.output == "json":
        print(json.dumps(result, indent=2))
    else:
        print(render_markdown(result))


if __name__ == "__main__":
    main()
