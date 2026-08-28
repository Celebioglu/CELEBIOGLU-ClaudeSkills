---
name: "cs-instagram-post-review"
description: "/cs:instagram-post-review — pre-publish review of an Instagram post's caption, hashtags, and format-fit. Scores hook strength, CTA vs. engagement-bait, hashtag count/flagged-tag/redundancy checks, and carousel/Reels format signals into a PUBLISH/REVISE/HOLD verdict with a priority fix list. Distinct from post-publish metrics analysis (social-media-analyzer) — no engagement data required or used."
---

# /cs:instagram-post-review — Instagram Post Review

**Command:** `/cs:instagram-post-review [action] [args]`

The `cs-instagram-post-review` command reviews an Instagram post's content
and structure **before** it goes live: caption → hashtags → format-fit →
accessibility → verdict.

## Distinct From `/cs:social-media-analyzer` (or equivalent)

- **`/cs:instagram-post-review`** (this command) — reviews what's *in* a
  post (text, hashtags, format). No engagement metrics needed.
- **social-media-analyzer skill** — analyzes real engagement metrics
  (likes, reach, ROI) once a post has been live long enough to collect
  data.

Run this command first on any draft; once the post has real numbers, hand
off to metrics analysis for performance benchmarking.

## When To Run

- Reviewing a caption or hashtag set before scheduling a post
- Sanity-checking a carousel/Reel caption for its format-specific signal (swipe cue, hook framing)
- Auditing a batch of drafted captions for CTA discipline / engagement-bait phrasing
- Checking a hashtag set for flagged tags or redundancy with the caption

## When NOT To Run

- You have real engagement metrics and want performance/ROI analysis → use the `social-media-analyzer` skill instead
- The caption doesn't exist yet and needs to be written → draft it first (`copywriting` / `social-content`), then run this
- You need a full content calendar or cross-platform strategy → out of scope for this command

## Actions

### `review` — Full post review (default)

```bash
/cs:instagram-post-review review --caption caption.txt --hashtags "#a,#b,#c" --format carousel --has-alt-text
/cs:instagram-post-review review --sample
```

Runs `post_review_scorer.py`. Returns composite score, PUBLISH/REVISE/HOLD
verdict, per-signal sub-scores, and a priority-ordered fix list.

### `caption` — Isolated caption review

```bash
/cs:instagram-post-review caption --input caption.txt
```

Runs `caption_hook_analyzer.py`. Returns hook, length, CTA, and
readability sub-scores.

### `hashtags` — Isolated hashtag review

```bash
/cs:instagram-post-review hashtags --hashtags "#a,#b,#c" --caption caption.txt
/cs:instagram-post-review hashtags --hashtags "#love,#niche" --counts "love:2000000000,niche:8000"
```

Runs `hashtag_auditor.py`. Returns count-discipline, flagged-tag,
redundancy, and (if `--counts` supplied) size-mix sub-scores.

## Minimal Intake (2-4 Questions)

| Q | Asks | When |
|---|---|---|
| Q1 | Caption text (paste or file path) | Always |
| Q2 | Hashtags, if any | Always (skip check runs with count=0 if none) |
| Q3 | Format — reel / carousel / single / story | Always (defaults to single-image scoring if unanswered) |
| Q4 | Has alt text been set? | Only for `review` action |

## Workflow

```bash
# Phase 1: Full review
python3 marketing-skill/skills/instagram-post-review/scripts/post_review_scorer.py \
  --caption <file> --hashtags "<tags>" --format <format> [--has-alt-text]
# → composite score + PUBLISH/REVISE/HOLD + priority fixes

# Phase 2: Revise against the fix list (manual — the user edits the draft)

# Phase 3: Re-review until PUBLISH
python3 marketing-skill/skills/instagram-post-review/scripts/post_review_scorer.py \
  --caption <revised-file> --hashtags "<tags>" --format <format> --has-alt-text
```

## Format-Specific Signals

| Format | Ranking leans on | This command checks |
|---|---|---|
| Reel | Watch time / replays / sends (first 1-3 seconds of video) | Caption hook still costs saves/comments if weak |
| Carousel | Swipe-through / completion rate | Presence of a swipe cue in the caption |
| Single image | No watch-time or swipe signal | Leans hardest on caption + hashtag sub-scores |
| Story | Different engagement model (replies, sticker taps) | Not scored — informational note only |

## Anti-Patterns Rejected

- Chasing 30 hashtags instead of 3-8 specific ones
- "Like this if..." engagement-bait phrasing scored as a CTA
- Treating first-comment hashtag placement as a reach hack (parity with in-caption confirmed since 2021)
- Publishing without alt text
- Predicting engagement numbers this tool has no data to compute

## Trigger Phrases

- "review this Instagram post"
- "check my caption before I post"
- "audit my hashtags"
- "is this post ready to publish"
- "score this caption"

## Related

- Agent: [`cs-instagram-post-review`](agents/marketing/cs-instagram-post-review.md)
- Skill: [`instagram-post-review`](marketing-skill/skills/instagram-post-review/SKILL.md)
- Companion (metrics-side): `marketing-skill/skills/social-media-analyzer`

---

**Version:** 1.0.0
**License:** MIT
