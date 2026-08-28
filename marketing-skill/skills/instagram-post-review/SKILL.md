---
name: instagram-post-review
description: "Pre-publish review of a single Instagram post — captions, hashtags, and format-fit — scored against documented 2025-2026 platform behavior (mobile truncation, engagement-bait suppression, carousel/Reels ranking signals, hashtag discovery). Distinct from marketing-skill/skills/social-media-analyzer, which analyzes performance metrics (likes, reach, ROI) AFTER a post has data; this skill reviews a post's content and structure BEFORE or instead of publishing, with no engagement data required. Use when asked to review, critique, or audit an Instagram post, caption, or hashtag set; check a post before publishing; or explain why a post underperformed based on its content (not its metrics). Triggers — 'review this Instagram post', 'check my caption', 'audit my hashtags', 'is this post ready to publish', 'why didn't this post do well' (content-side, not metrics-side). Output is a markdown review report (default) or JSON. Stdlib-only Python tools, no network calls."
---

# Instagram Post Review

**Score a single Instagram post's content and structure before it goes live — caption hook, hashtags, format-fit, accessibility.**

This skill reviews what's *in* a post (caption text, hashtag set, format, alt text) against documented platform behavior. It does not fetch, scrape, or log into Instagram — it works from text you provide (a caption, a hashtag list) or a post URL's visible caption if you paste it in.

## Distinct From Adjacent Skills

| | This skill | `social-media-analyzer` |
|---|---|---|
| **Input** | Caption text, hashtags, format | Post metrics (likes, reach, comments) |
| **Timing** | Before publish, or post-hoc content review | After a post has collected engagement data |
| **Answers** | "Is this caption/hashtag set/format choice sound?" | "How did this post perform vs. benchmark?" |
| **Requires** | Nothing but the text | Real engagement numbers |

Run this skill first (nothing to publish should skip it), then `social-media-analyzer` once the post has real numbers to benchmark performance.

## When To Use

- Reviewing a caption or hashtag set before scheduling a post
- Explaining why a post reads weak, independent of whether you have its metrics yet
- Auditing a batch of drafted captions for consistency (hook strength, CTA discipline)
- Checking hashtag sets for flagged/banned tags or redundancy with the caption
- Sanity-checking format-specific choices (carousel swipe cues, Reels hook framing)

## When NOT To Use

- You have real engagement metrics and want performance analysis / ROI / benchmarking → use `marketing-skill/skills/social-media-analyzer`
- You need help *writing* the caption from scratch (voice, angle, story) → use `marketing-skill/skills/copywriting` or `marketing-skill/skills/social-content`, then run this skill on the draft
- You need a cross-platform campaign strategy → use `marketing-skill/skills/marketing-strategy-pmm`

## Core Capabilities

### 1. Caption hook + readability review

`caption_hook_analyzer.py` scores the caption alone:

- **Hook strength** in the first ~125 characters (Instagram's mobile truncation point before "... more") — number, question, curiosity gap, or direct address
- **Length band** — engagement sweet spot is roughly 40-150 words; flags the 2,200-character hard platform limit
- **CTA vs. engagement bait** — rewards a specific CTA ("save this", "comment X"); penalizes "like if..." / "tag someone who...if" phrasing Meta's enforcement has repeatedly suppressed
- **Readability** — paragraph breaks and emoji density for mobile scanning

### 2. Hashtag set audit

`hashtag_auditor.py` scores the hashtag set alone:

- **Count discipline** — 3-8 specific tags outperforms the old "up to 30" era; flags hashtag-stuffing
- **Flagged/restricted tags** — checks against a representative list of tags with a documented flagged history (verify current status in-app; this list drifts)
- **Caption redundancy** — flags tags that just restate a word already in the caption body
- **Size mix** (optional, needs `--counts`) — broad/mid/niche balance when you supply in-app post-counts per tag

### 3. Full post review

`post_review_scorer.py` is the primary entry point — combines caption + hashtags + format-fit + accessibility (alt text) into one **PUBLISH / REVISE / HOLD** verdict with a priority-ordered fix list. Run this first; drop to the two sub-tools only when you need an isolated report.

## References

- `references/caption_hook_craft.md` — hook mechanics, the 125-char truncation point, CTA vs. engagement-bait distinction
- `references/hashtag_strategy_2026.md` — post-2021 hashtag discovery model, count discipline, flagged-tag hygiene
- `references/algorithm_signals_2026.md` — what Instagram's ranking system is documented to weight per format (Reels watch time, carousel completion, saves/shares/sends)

## Workflow

```
1. Full review (default entry point)
   $ python3 scripts/post_review_scorer.py --caption caption.txt --hashtags "#a,#b,#c" \
       --format carousel --has-alt-text
   → PUBLISH / REVISE / HOLD + priority fix list

2. Isolated caption review (when you only need the hook/CTA/readability read)
   $ python3 scripts/caption_hook_analyzer.py --input caption.txt

3. Isolated hashtag review (when you only need the tag-set read)
   $ python3 scripts/hashtag_auditor.py --hashtags "#a,#b,#c" --caption caption.txt

4. Revise the draft against the fix list, re-run step 1 until PUBLISH
```

## Output Format

### Markdown report (default)

```markdown
# Instagram Post Review

**Format:** carousel
**Composite Score:** 75/100 — REVISE

## Sub-Scores
| Signal | Score |
|---|---|
| Caption | 81/100 |
| Hashtags | 100/100 |
| Format Fit | 75/100 |
| Accessibility | 40/100 |

## Priority Fixes (in order)
1. No alt text set — add a custom alt text description
2. No swipe cue in the caption ('swipe to see...') — carousel completion rate is a ranking signal
```

### JSON for pipelines

```bash
python3 scripts/post_review_scorer.py --caption caption.txt --output json
```

## Format-Specific Notes

| Format | What ranking leans on | What this tool checks |
|---|---|---|
| Reel | Watch time / replays / sends in the first 1-3 seconds | Caption hook still costs saves/comments if weak |
| Carousel | Swipe-through / completion rate | Caption contains a swipe cue ("swipe to see...") |
| Single image | No watch-time or swipe signal available | Leans hardest on caption + hashtag quality |
| Story | Different engagement model (replies, sticker taps) | Not scored by this tool's model — informational only |

## Anti-Patterns Rejected

- **Chasing 30 hashtags** — the pre-2021 "maximum hashtags" advice; current guidance (including Instagram's own head of product) treats hashtags as a minor discovery signal, not a reach multiplier
- **"Like this if..." engagement bait** — explicit vote-for-reach phrasing Meta has repeatedly targeted in enforcement; this tool penalizes it rather than rewarding the apparent CTA
- **Treating first-comment hashtag placement as a reach hack** — Instagram confirmed first-comment and in-caption tags carry equal weight since 2021; this tool notes it as a cleanliness choice, not a scoring factor
- **Publishing without alt text** — treated as a real fix, not a nice-to-have: it's both an accessibility requirement and an extra indexable-keyword surface
- **Fabricating hashtag post-counts** — the size-mix check only runs when you supply real `--counts`; it never guesses at tag popularity

## Dependencies

- **stdlib-only** for all 3 scripts — no `pip install` required, no network calls
- This tool does not fetch Instagram content itself — Instagram access from automated tools is restricted by the platform; provide caption/hashtag text directly

## Trigger Phrases

- "review this Instagram post"
- "check my caption before I post"
- "audit my hashtags"
- "is this post ready to publish"
- "score this caption"
- "why is this caption weak"

## Related Skills

- `marketing-skill/skills/social-media-analyzer` — post-publish metrics analysis (companion, run after this)
- `marketing-skill/skills/social-content` — content ideation and drafting
- `marketing-skill/skills/social-media-manager` — broader social calendar/ops
- `marketing-skill/skills/copywriting` — voice and tone for the caption draft itself

---

**Version:** 1.0.0
**License:** MIT
