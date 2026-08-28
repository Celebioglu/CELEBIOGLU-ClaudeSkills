#!/usr/bin/env python3
"""
caption_hook_analyzer.py — Instagram caption hook + readability auditor.

Scores a caption on the signals that determine whether it stops the scroll
and earns comments/saves: first-line hook strength, length band, presence
of a real call-to-action (vs. engagement-bait phrasing Meta suppresses),
and mobile readability (line breaks, emoji density).

Stdlib only. No external deps, no network calls.

Usage:
  python3 caption_hook_analyzer.py --text "..."
  python3 caption_hook_analyzer.py --input caption.txt
  python3 caption_hook_analyzer.py --input caption.txt --output json
  python3 caption_hook_analyzer.py --sample
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Instagram truncates the caption on mobile feed after roughly this many
# characters, showing "... more" — this is the real estate that decides
# whether someone taps to read on.
HOOK_WINDOW_CHARS = 125

# Instagram's hard caption length cap (platform constant, not a guess).
MAX_CAPTION_CHARS = 2200

CURIOSITY_MARKERS = [
    r"\bsecret\b", r"\bmistake\b", r"\bnobody (tells|talks about)\b",
    r"\bhere'?s why\b", r"\bstop doing\b", r"\btruth about\b",
    r"\bwhat (i|we) (learned|wish)\b", r"\bthe (one|real) reason\b",
    r"\bhonestly\b", r"\bunpopular opinion\b",
]

DIRECT_ADDRESS = [r"\byou\b", r"\byour\b", r"\byou'?re\b"]

NUMBER_HOOK = r"\b\d+(\.\d+)?\b"

QUESTION_HOOK = r"\?"

# Legitimate, specific CTAs — tell the reader exactly what action to take.
CTA_PATTERNS = [
    r"\bsave this\b", r"\bshare (this|with)\b", r"\bcomment\b",
    r"\bdm (me|us)\b", r"\blink in bio\b", r"\btag (a|someone)\b",
    r"\bfollow for\b", r"\bswipe (to|for)\b", r"\bread more (at|on)\b",
]

# Phrasing Meta's own guidance and repeated enforcement actions since 2022
# flag as "engagement bait" — explicit vote-for-reach asks. These can trip
# reach-suppression rather than earn it, so they're a caution, not credit.
ENGAGEMENT_BAIT_PATTERNS = [
    r"\blike (this|if)\b", r"\bdouble tap if\b",
    r"\btag someone who\b.*\bif\b", r"\bcomment [a-z0-9]+ if\b",
    r"\bfollow if you\b",
]


def _count(patterns: list, text_lower: str) -> int:
    return sum(1 for p in patterns if re.search(p, text_lower))


def analyze(caption: str) -> dict[str, Any]:
    caption = caption.strip()
    lower = caption.lower()
    hook_text = caption[:HOOK_WINDOW_CHARS]
    hook_lower = hook_text.lower()

    words = caption.split()
    word_count = len(words)
    char_count = len(caption)
    line_breaks = caption.count("\n\n") + caption.count("\n")
    emoji_count = len(re.findall(
        r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]",
        caption,
    ))

    # --- Hook score (first HOOK_WINDOW_CHARS chars) ---
    hook_hits = {
        "curiosity_marker": _count(CURIOSITY_MARKERS, hook_lower),
        "direct_address": _count(DIRECT_ADDRESS, hook_lower),
        "number": 1 if re.search(NUMBER_HOOK, hook_text) else 0,
        "question": 1 if re.search(QUESTION_HOOK, hook_text) else 0,
    }
    hook_techniques_used = sum(1 for v in hook_hits.values() if v > 0)
    hook_score = min(100, hook_techniques_used * 28)
    if hook_score == 0:
        hook_verdict = "Flat hook — first line reads like a caption, not a stop-the-scroll line"
    elif hook_score < 56:
        hook_verdict = "One hook technique present — workable but thin"
    else:
        hook_verdict = "Strong hook — multiple techniques stacked in the visible window"

    # --- Length score ---
    if 40 <= word_count <= 150:
        length_score = 100
        length_verdict = "In the engagement sweet spot (40-150 words)"
    elif word_count < 40:
        length_score = max(20, int(word_count / 40 * 100))
        length_verdict = "Short — fine for a punchy meme-style post, thin for storytelling"
    else:
        overflow = word_count - 150
        length_score = max(20, 100 - overflow // 5)
        length_verdict = "Long — needs a stronger hook to earn the 'more' tap"

    if char_count > MAX_CAPTION_CHARS:
        length_verdict += f" — EXCEEDS the {MAX_CAPTION_CHARS}-char platform limit, will be truncated on publish"
        length_score = min(length_score, 10)

    # --- CTA vs engagement-bait ---
    cta_hits = _count(CTA_PATTERNS, lower)
    bait_hits = _count(ENGAGEMENT_BAIT_PATTERNS, lower)
    cta_score = 100 if cta_hits > 0 else 0
    if bait_hits > 0:
        cta_verdict = "Contains explicit engagement-bait phrasing ('like if', 'tag someone who...if') — Meta's enforcement has suppressed reach on this pattern; swap for a specific CTA"
        cta_score = max(0, cta_score - 40)
    elif cta_hits == 0:
        cta_verdict = "No clear CTA — reader isn't told what to do next (comment / save / share / DM)"
    else:
        cta_verdict = "Specific CTA present"

    # --- Readability ---
    readability_score = 0
    if line_breaks >= 2:
        readability_score += 50
    elif line_breaks == 1:
        readability_score += 25
    emoji_density = emoji_count / max(word_count, 1)
    if 0.02 <= emoji_density <= 0.15:
        readability_score += 50
    elif emoji_count == 0:
        readability_score += 20
    else:
        readability_score += 10
    readability_score = min(readability_score, 100)
    if line_breaks == 0:
        readability_verdict = "Wall of text — no paragraph breaks, hard to scan on mobile"
    elif emoji_density > 0.15:
        readability_verdict = "Emoji-heavy — risks reading as spam; break some into plain line breaks"
    else:
        readability_verdict = "Scannable on mobile"

    composite = int(round(
        hook_score * 0.35
        + length_score * 0.20
        + cta_score * 0.25
        + readability_score * 0.20
    ))
    verdict = "PASS" if composite >= 70 else ("REVISE" if composite >= 45 else "REWRITE")

    fixes = []
    if hook_score < 56:
        fixes.append("Open with a number, a question, or a curiosity gap inside the first 125 characters — that's all mobile shows before 'more'")
    if length_verdict.startswith("Long") and hook_score < 56:
        fixes.append("Long caption + weak hook is the worst combination — either trim to <150 words or fix the hook first")
    if bait_hits > 0:
        fixes.append("Replace engagement-bait phrasing ('like if', 'tag someone who...if') with a specific CTA (save/comment/DM)")
    elif cta_hits == 0:
        fixes.append("Add one specific CTA: 'save this', 'comment [word]', or 'DM me [word]'")
    if line_breaks == 0:
        fixes.append("Break the caption into 2-4 short paragraphs — mobile readers scan, they don't read blocks")
    if char_count > MAX_CAPTION_CHARS:
        fixes.append(f"Cut to under {MAX_CAPTION_CHARS} characters — the platform will truncate anything longer")

    return {
        "composite_score": composite,
        "verdict": verdict,
        "word_count": word_count,
        "char_count": char_count,
        "hook_window_chars": HOOK_WINDOW_CHARS,
        "dimensions": {
            "hook": {"score": hook_score, "verdict": hook_verdict, "signals": hook_hits},
            "length": {"score": length_score, "verdict": length_verdict},
            "cta": {"score": cta_score, "verdict": cta_verdict, "cta_hits": cta_hits, "bait_hits": bait_hits},
            "readability": {"score": readability_score, "verdict": readability_verdict, "line_breaks": line_breaks, "emoji_count": emoji_count},
        },
        "top_fixes": fixes[:5],
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Instagram Caption Review",
        "",
        f"**Composite Score:** {result['composite_score']}/100 — **{result['verdict']}**",
        f"**Length:** {result['word_count']} words / {result['char_count']} chars",
        "",
        "## Dimension Breakdown",
        "",
        "| Dimension | Score | Verdict |",
        "|---|---|---|",
    ]
    for name, d in result["dimensions"].items():
        lines.append(f"| {name.title()} | {d['score']}/100 | {d['verdict']} |")
    lines += ["", "## Top Fixes", ""]
    if result["top_fixes"]:
        for i, fix in enumerate(result["top_fixes"], 1):
            lines.append(f"{i}. {fix}")
    else:
        lines.append("None — caption clears every checked signal.")
    return "\n".join(lines)


SAMPLE_CAPTION = """we made every mistake in our first year of freelancing (so you don't have to)

Here's what nobody tells you when you go full-time:

1. Clients ghost. Build a pipeline of 3x more leads than you think you need.
2. "Exposure" doesn't pay rent. Price for the outcome, not the hours.
3. Your first "no" is data, not rejection.

We learned this the expensive way over 12 months. Save this so you don't repeat it.

What's the lesson that cost YOU the most? Comment below 👇"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--text", help="Caption text inline")
    p.add_argument("--input", help="Path to a text file containing the caption")
    p.add_argument("--output", choices=["markdown", "json"], default="markdown")
    p.add_argument("--sample", action="store_true", help="Run with a built-in sample caption")
    args = p.parse_args()

    if args.sample:
        caption = SAMPLE_CAPTION
    elif args.input:
        caption = Path(args.input).read_text(encoding="utf-8")
    elif args.text:
        caption = args.text
    else:
        p.error("must specify --text, --input, or --sample")

    result = analyze(caption)
    if args.output == "json":
        print(json.dumps(result, indent=2))
    else:
        print(render_markdown(result))


if __name__ == "__main__":
    main()
