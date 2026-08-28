# Format-Specific Ranking Signals

What Instagram's ranking systems are documented to weight per post format,
and how `post_review_scorer.py`'s format-fit check maps to it. This is a
**review checklist**, not a reimplementation of Instagram's ranking model —
the actual model is proprietary and changes without notice. The signals
below are the ones Instagram's own product leadership and independent
tracking have repeatedly named as directionally stable across updates.

## 1. The general framework: interest, timeliness, relationship, signals

Instagram's head of product has publicly described ranking as leaning on
a consistent set of inputs across surfaces: predicted interest in the
content, how recent it is, the account's relationship with the poster,
and a set of engagement-probability signals (likely to comment, share,
spend time). Format-specific signals below sit inside this general
framework rather than replacing it.

**Sources:**
- Adam Mosseri (Head of Instagram), public explanations of ranking
  factors (Instagram's official creator-facing communications, widely
  reported by trade press)
- Meta Newsroom, "How Instagram Feed Works" and related explainer content
- Social Media Today, ongoing coverage of Instagram ranking-factor
  statements

## 2. Reels — watch time, replays, sends

Instagram has repeatedly named watch time (including whether a viewer
watches to the end and whether they replay) and "sends" (a viewer sharing
the Reel via DM) as strong signals for Reels distribution — more so than
for static posts. The practical implication the tool encodes: for Reels,
the *video's* first 1-3 seconds (the hook on-screen, not the caption)
carries more ranking weight than caption quality. `post_review_scorer.py`
therefore treats a weak caption hook on a Reel as a secondary note (it
still costs saves/comments) rather than the primary format-fit penalty it
is for a single-image post.

**Sources:**
- Adam Mosseri, statements on Reels ranking signals (watch time, replays,
  sends) via Instagram's official channels
- Meta for Business, Reels best-practices documentation
- Social Media Examiner, Reels algorithm coverage
- Later Blog, "How the Instagram Reels Algorithm Works"

## 3. Carousels — swipe-through / completion rate

Instagram has confirmed that carousel posts are evaluated partly on how
far viewers swipe through the slides (completion / swipe-through rate),
which is why a "swipe to see..." or "keep swiping" cue in the caption is
a documented tactic for lifting that signal rather than just a copywriting
nicety. `post_review_scorer.py`'s carousel format-fit check specifically
looks for this cue and treats its absence as a real, scoreable gap — not
just a style preference.

**Sources:**
- Adam Mosseri, statements confirming carousel completion/swipe metrics
  factor into ranking
- Later Blog, "Instagram Carousel Posts: Complete Guide"
- Hootsuite Blog, carousel-format engagement guidance
- Sprout Social, carousel best-practices coverage

## 4. Single-image posts — no watch-time or swipe signal to lean on

A static single-image post has no analog to watch time or completion
rate — its performance leans more heavily on caption quality, hashtag
relevance, and traditional engagement (likes, comments, saves, shares)
than either Reels or carousels do. `post_review_scorer.py` reflects this
by weighting caption and hashtag sub-scores identically across formats,
but the *practical* implication is that a single-image post has fewer
other signals to fall back on if the caption is weak.

**Sources:**
- Sprout Social, format-comparison coverage (Reels vs. carousel vs.
  single image)
- Later Blog, "Which Instagram Post Format Performs Best in 2026?"
- Hootsuite Blog, format-performance benchmarking

## 5. Saves and shares as cross-format signals

Across formats, saves and shares are consistently named (by Instagram's
own product leadership and by independent trend tracking) as stronger
long-term ranking signals than likes — a save signals the content was
valuable enough to revisit; a share signals it was worth sending to
someone else. This is the underlying reason `caption_hook_analyzer.py`
rewards a "save this" CTA specifically rather than treating all CTA
phrasing as interchangeable — a save-oriented CTA targets the signal
Instagram is documented to weight more heavily.

**Sources:**
- Adam Mosseri, statements on saves/shares as stronger signals than likes
- Later Blog, "Why Saves Matter More Than Likes on Instagram"
- Social Media Today, coverage of Instagram's shift toward save/share
  weighting
- Sprout Social, engagement-signal hierarchy guidance

## 6. Stories — a different model, out of scope for this tool's scoring

Story engagement (replies, sticker interactions, forward/back taps, exit
rate) works on a materially different model than feed ranking — it's
closer to a real-time attention-retention loop than a discovery-ranking
problem. `post_review_scorer.py` accepts `--format story` for bookkeeping
but does not claim its caption/hashtag scoring model applies meaningfully
to Stories; this is stated explicitly in `FORMAT_NOTES` rather than
silently producing a misleading score.

**Sources:**
- Meta for Business, Stories engagement documentation
- Later Blog, "How Does the Instagram Stories Algorithm Work?"

## Related

- `references/caption_hook_craft.md` — the caption-level review this
  format context sits around
- `references/hashtag_strategy_2026.md` — hashtag discovery, a smaller
  signal than any of the format-level factors above
