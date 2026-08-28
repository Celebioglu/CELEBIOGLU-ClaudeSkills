# Hashtag Strategy (post-2021 discovery model)

Why `hashtag_auditor.py` scores count discipline and flagged-tag hygiene
instead of chasing maximum hashtag volume, and what changed to make the
older "use all 30" advice obsolete.

## 1. Hashtags are a minor discovery signal, not a reach lever

Instagram's head of product (Adam Mosseri) has repeatedly and publicly
stated, across Instagram's own "Ask Me Anything" video series and
subsequent press coverage, that hashtags are not a meaningful ranking
factor — discovery leans far more on keyword text in the caption, alt
text, and on-screen text (for Reels) that Instagram's systems can parse
directly. This is the reason the tool's overall composite weights
hashtags below caption quality, and why the count-discipline check
rewards a small, specific set over a maximized one.

**Sources:**
- Adam Mosseri (Head of Instagram), public statements on hashtags as a
  discovery signal (Instagram's official creator-facing video series and
  subsequent press summaries)
- Later Blog, "Are Hashtags Still Relevant on Instagram in 2026?"
- Hootsuite Blog, hashtag-strategy updates reflecting the post-2021 shift
- Social Media Examiner, coverage of Instagram's algorithm changes and
  hashtag de-emphasis
- Sprout Social, current hashtag best-practice guidance

## 2. Count discipline: 3-8, not "up to 30"

The 2017-2021 era of social advice treated Instagram's technical maximum
(30 hashtags) as a target. Current guidance across every major
scheduling-tool blog has reversed this: a small set of highly specific
tags outperforms a maximized set, both because irrelevant tags dilute
relevance signal and because a hashtag-stuffed caption reads as spam to
human readers, independent of any algorithmic effect. The tool's
`RECOMMENDED_MIN`/`RECOMMENDED_MAX` (3-8) and `SPAM_THRESHOLD` (15) reflect
this consensus; anything past 15 is flagged as stuffing regardless of
relevance.

**Sources:**
- Later Blog, "How Many Hashtags Should You Use on Instagram in 2026?"
- Hootsuite Blog, hashtag-count benchmarking across account sizes
- Tailwind Blog / Flick.tech, agency-side hashtag-performance tracking
- Buffer Blog, current hashtag-count recommendations
- Social Media Today, reporting on the shift away from maximum-hashtag
  advice

## 3. Flagged/restricted tags — verify, don't trust a static list

Instagram periodically restricts specific hashtags (temporarily or
permanently) when they're overrun with spam or policy-violating content —
sometimes tags as innocuous as `#alone` or `#curvy` have been restricted
at various points, then later unrestricted. No public, authoritative,
continuously-updated list exists; what circulates are agency trackers
that periodically resample which tags return zero or suppressed results
in-app.

`FLAGGED_HASHTAGS` in `hashtag_auditor.py` is therefore explicitly framed
as a **check, not a verdict** — a hit means "verify this tag's current
status in-app before relying on it," not "this tag is definitely banned
today." The list itself is a representative sample compiled from
recurring entries across multiple independent trackers, chosen for tags
that have appeared on more than one tracker's list over time (i.e., not a
single source's one-off finding).

**Sources:**
- Later Blog, periodic "banned hashtags" tracking posts
- Tailwind Blog, banned/restricted hashtag list tracking
- Flick.tech Blog, hashtag-restriction monitoring
- Hopper HQ Blog, banned hashtag coverage
- Social Media Examiner, reporting on Instagram hashtag restrictions

## 4. Caption redundancy

A hashtag that just restates a word already in the caption body
(`#candlemaking` next to a caption that already says "candle-making
process") adds no new discovery surface — the keyword is already present
for search/indexing purposes. The tool flags this as a **missed
opportunity**, not an error: the fix is to diversify the tag toward a
related-but-different term, not to remove the tag outright.

**Sources:**
- Later Blog, guidance on non-redundant hashtag selection
- Sprout Social, hashtag-diversity recommendations

## 5. Placement: caption vs. first comment

Instagram confirmed (via official statements reported across major social
media publications) that hashtags placed in the first comment carry equal
weight to hashtags placed in the caption itself — this has been true
since 2021. The persistent advice to move hashtags to the first comment
"for reach" is therefore a myth in its original form; it remains valid
purely as a **caption-cleanliness** choice. `post_review_scorer.py`
reflects this directly: it does not penalize either placement.

**Sources:**
- Meta / Instagram official statements on hashtag placement parity
  (reported by Hootsuite, Later, and Social Media Today in 2021 and
  reaffirmed in subsequent platform-update coverage)
- Sprout Social, current hashtag-placement guidance

## 6. Size mix (broad / mid / niche)

When post-count data is available, a tag mix spanning multiple size tiers
(mega >5M, broad 500K-5M, mid 50K-500K, niche <50K posts) is documented
across social strategy guides as improving the odds of surfacing in a
tag's recent/top posts long enough to be seen, versus an all-mega-tag set
where a post is buried within minutes. This tool never estimates a tag's
size itself (no network access) — the size-mix score only activates when
the caller supplies real counts via `--counts`.

**Sources:**
- Hootsuite Blog, hashtag-tier strategy (broad vs. niche)
- Later Blog, hashtag-size mixing guidance
- Sprout Social, hashtag reach strategy by tier

## Related

- `references/caption_hook_craft.md` — the companion caption review
- `references/algorithm_signals_2026.md` — how hashtag discovery fits
  into the broader per-format ranking picture
