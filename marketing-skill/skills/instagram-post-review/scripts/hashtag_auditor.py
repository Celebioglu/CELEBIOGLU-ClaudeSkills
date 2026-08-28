#!/usr/bin/env python3
"""
hashtag_auditor.py — Instagram hashtag set auditor.

Scores a hashtag set for the signals that matter post-2023 (Instagram head
Adam Mosseri has repeatedly said hashtags are a minor discovery signal, not
a reach lever): count discipline, avoidance of flagged/restricted tags,
non-duplication with the caption body, and — when tag-level post counts are
supplied — a broad/mid/niche size mix.

Stdlib only. No external deps, no network calls (this tool does not query
Instagram; supply --counts yourself if you have them from in-app search).

Usage:
  python3 hashtag_auditor.py --hashtags "#smallbusiness,#candlemaking,#etsyshop"
  python3 hashtag_auditor.py --input hashtags.txt --caption caption.txt
  python3 hashtag_auditor.py --hashtags "#love,#instagood" --counts "love:2000000000,instagood:1500000000"
  python3 hashtag_auditor.py --sample
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

RECOMMENDED_MIN = 3
RECOMMENDED_MAX = 8
SPAM_THRESHOLD = 15  # above this, the set reads as hashtag-stuffing

# A representative set of tags that agency trackers (Later, Tailwind,
# Flick) and social teams have repeatedly reported as flagged, shadowban-
# associated, or restricted at various points. This list drifts over time
# and by account history — treat it as "verify before use", not gospel.
FLAGGED_HASHTAGS = {
    "alone", "beautyblogger", "bikinibody", "curvy", "costumes", "dating",
    "direct sales", "eggplant", "elevator", "girlsonly", "gunsforsale",
    "hardworkpaysoff", "humpday", "hustler", "ilovemyinstagram",
    "instagramreels", "instalike", "instasize", "kissing", "linesofsymmetry",
    "master", "models", "mustfollow", "nasty", "newyearsresolution",
    "petite", "powerfulwomen", "pushup", "saltwater", "sexy", "shit",
    "single", "skateboarding", "snapchat", "snapchatme", "sopretty",
    "streetphotography", "thought", "todayimwearing", "valentinesday",
    "vegas", "video", "workflow",
}

MEGA_THRESHOLD = 5_000_000
BROAD_THRESHOLD = 500_000
MID_THRESHOLD = 50_000


def _norm(tag: str) -> str:
    return tag.strip().lstrip("#").lower()


def extract_hashtags(text: str) -> list[str]:
    return [t for t in re.findall(r"#([A-Za-z0-9_]+)", text)]


def size_bucket(count: int) -> str:
    if count >= MEGA_THRESHOLD:
        return "mega"
    if count >= BROAD_THRESHOLD:
        return "broad"
    if count >= MID_THRESHOLD:
        return "mid"
    return "niche"


def audit(hashtags: list[str], caption: str | None, counts: dict[str, int] | None) -> dict[str, Any]:
    tags = [_norm(t) for t in hashtags if _norm(t)]
    n = len(tags)

    # --- Count discipline ---
    if RECOMMENDED_MIN <= n <= RECOMMENDED_MAX:
        count_score = 100
        count_verdict = f"{n} tags — in the disciplined range ({RECOMMENDED_MIN}-{RECOMMENDED_MAX})"
    elif n == 0:
        count_score = 0
        count_verdict = "No hashtags — fine if discovery relies on caption/alt-text keywords, otherwise a missed low-effort channel"
    elif n < RECOMMENDED_MIN:
        count_score = 60
        count_verdict = f"Only {n} tag(s) — a couple more targeted tags cost nothing"
    elif n <= SPAM_THRESHOLD:
        count_score = 70
        count_verdict = f"{n} tags — above the disciplined range but not spammy"
    else:
        count_score = 30
        count_verdict = f"{n} tags — reads as hashtag-stuffing; trim to {RECOMMENDED_MIN}-{RECOMMENDED_MAX} high-relevance tags"

    # --- Flagged/restricted check ---
    flagged_hits = sorted(t for t in tags if t in FLAGGED_HASHTAGS)
    flagged_score = 100 if not flagged_hits else max(0, 100 - 25 * len(flagged_hits))
    flagged_verdict = (
        "No known flagged tags in the set"
        if not flagged_hits
        else f"Contains tag(s) with a flagged/restricted history: {', '.join('#' + t for t in flagged_hits)} — verify current status in-app before relying on them"
    )

    # --- Caption duplication ---
    dup_hits = []
    if caption:
        caption_words = set(re.findall(r"[a-z0-9]+", caption.lower()))
        dup_hits = [t for t in tags if t in caption_words]
    dup_score = 100 if not dup_hits else max(40, 100 - 15 * len(dup_hits))
    dup_verdict = (
        "No redundant overlap with caption body"
        if not dup_hits
        else f"{len(dup_hits)} tag(s) restate a word already in the caption ({', '.join('#' + t for t in dup_hits[:5])}) — diversify instead"
    )

    # --- Size mix (only if counts supplied) ---
    mix_score = None
    mix_verdict = "No post-counts supplied — pass --counts to score broad/mid/niche mix"
    buckets_seen = {}
    if counts:
        buckets = [size_bucket(counts[t]) for t in tags if t in counts]
        for b in buckets:
            buckets_seen[b] = buckets_seen.get(b, 0) + 1
        distinct = len(buckets_seen)
        if distinct >= 3:
            mix_score = 100
            mix_verdict = f"Balanced mix across {distinct} size tiers: {buckets_seen}"
        elif distinct == 2:
            mix_score = 70
            mix_verdict = f"Two size tiers present: {buckets_seen} — add a niche tag to improve discoverability odds"
        elif distinct == 1 and "mega" in buckets_seen:
            mix_score = 30
            mix_verdict = "All tags are mega-size (>5M posts) — your post is invisible in that flood within minutes; add mid/niche tags"
        elif distinct == 1:
            mix_score = 60
            mix_verdict = f"Single size tier: {buckets_seen}"

    scored = [count_score, flagged_score, dup_score]
    weights = [0.35, 0.35, 0.15]
    if mix_score is not None:
        scored.append(mix_score)
        weights.append(0.15)
    else:
        weights = [w / sum([0.35, 0.35, 0.15]) for w in [0.35, 0.35, 0.15]]

    composite = int(round(sum(s * w for s, w in zip(scored, weights))))
    verdict = "PASS" if composite >= 70 else ("REVISE" if composite >= 45 else "REWRITE")

    fixes = []
    if n > SPAM_THRESHOLD:
        fixes.append(f"Cut from {n} down to {RECOMMENDED_MIN}-{RECOMMENDED_MAX} tags most specific to this exact post")
    if flagged_hits:
        fixes.append(f"Swap out flagged-history tags: {', '.join('#' + t for t in flagged_hits[:5])}")
    if dup_hits:
        fixes.append("Replace tags that just restate caption words with tags that add new discovery surface area")
    if mix_score is not None and mix_score < 70:
        fixes.append("Add niche/mid-size tags (<500K posts) — mega tags bury the post within minutes")
    if n == 0:
        fixes.append("Add 3-8 specific hashtags if you want any hashtag-driven discovery at all")

    return {
        "composite_score": composite,
        "verdict": verdict,
        "hashtag_count": n,
        "dimensions": {
            "count_discipline": {"score": count_score, "verdict": count_verdict},
            "flagged_check": {"score": flagged_score, "verdict": flagged_verdict, "hits": flagged_hits},
            "caption_duplication": {"score": dup_score, "verdict": dup_verdict, "hits": dup_hits},
            "size_mix": {"score": mix_score, "verdict": mix_verdict, "buckets": buckets_seen},
        },
        "top_fixes": fixes[:5],
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Instagram Hashtag Audit",
        "",
        f"**Composite Score:** {result['composite_score']}/100 — **{result['verdict']}**",
        f"**Hashtag Count:** {result['hashtag_count']}",
        "",
        "## Dimension Breakdown",
        "",
        "| Dimension | Score | Verdict |",
        "|---|---|---|",
    ]
    for name, d in result["dimensions"].items():
        score = d["score"] if d["score"] is not None else "—"
        lines.append(f"| {name.replace('_', ' ').title()} | {score} | {d['verdict']} |")
    lines += ["", "## Top Fixes", ""]
    if result["top_fixes"]:
        for i, fix in enumerate(result["top_fixes"], 1):
            lines.append(f"{i}. {fix}")
    else:
        lines.append("None — hashtag set clears every checked signal.")
    return "\n".join(lines)


def parse_counts(spec: str) -> dict[str, int]:
    out = {}
    for pair in spec.split(","):
        pair = pair.strip()
        if not pair:
            continue
        tag, _, count = pair.partition(":")
        try:
            out[_norm(tag)] = int(count)
        except ValueError:
            sys.stderr.write(f"[hashtag_auditor] skipping malformed --counts entry: {pair!r}\n")
    return out


SAMPLE_HASHTAGS = ["smallbusiness", "candlemaking", "etsyshop", "handmadecandles", "loveisland2026"]
SAMPLE_CAPTION = "Every candle in this shop is hand-poured in small batches — here's the process."


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--hashtags", help="Comma-separated hashtags, e.g. '#a,#b,#c'")
    p.add_argument("--input", help="Path to a file with one hashtag per line, or free text containing #tags")
    p.add_argument("--caption", help="Path to a caption file, to check for redundant overlap")
    p.add_argument("--counts", help="Comma-separated tag:postcount pairs, e.g. 'love:2000000000,niche:12000'")
    p.add_argument("--output", choices=["markdown", "json"], default="markdown")
    p.add_argument("--sample", action="store_true", help="Run with a built-in sample hashtag set")
    args = p.parse_args()

    if args.sample:
        hashtags = SAMPLE_HASHTAGS
        caption = SAMPLE_CAPTION
        counts = None
    else:
        if args.hashtags:
            hashtags = [t for t in args.hashtags.split(",") if t.strip()]
        elif args.input:
            raw = Path(args.input).read_text(encoding="utf-8")
            hashtags = extract_hashtags(raw) or [line.strip() for line in raw.splitlines() if line.strip()]
        else:
            p.error("must specify --hashtags, --input, or --sample")
        caption = Path(args.caption).read_text(encoding="utf-8") if args.caption else None
        counts = parse_counts(args.counts) if args.counts else None

    result = audit(hashtags, caption, counts)
    if args.output == "json":
        print(json.dumps(result, indent=2))
    else:
        print(render_markdown(result))


if __name__ == "__main__":
    main()
