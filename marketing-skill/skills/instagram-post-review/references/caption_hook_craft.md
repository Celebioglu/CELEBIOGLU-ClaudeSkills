# Caption Hook Craft

How the first visible characters of an Instagram caption determine whether a
reader taps "more," and what actually earns a comment, save, or share once
they do.

## 1. The 125-character truncation point

On the mobile feed, Instagram cuts a caption after roughly two lines /
~125 characters and shows "... more." Everything before that cut is the
only guaranteed-seen text — the rest is opt-in. This is a stable, widely
documented platform behavior (not an algorithm weight that shifts release
to release), which is why `caption_hook_analyzer.py` scores the first
`HOOK_WINDOW_CHARS = 125` characters as its own dimension rather than
averaging hook quality across the whole caption.

**Sources:**
- Later, "How to Write Instagram Captions That Get Engagement" (caption
  truncation length and mobile display behavior)
- Hootsuite Blog, "How to Write Instagram Captions" (truncation point +
  first-line strategy)
- Sprout Social, "Instagram Captions: Tips and Examples" (mobile display
  constraints)
- Buffer Blog, "The Ultimate Guide to Instagram Captions" (hook placement
  guidance)
- Social Media Examiner, caption-writing coverage (recurring emphasis on
  front-loading the hook)

## 2. What makes a hook work — four repeatable techniques

The tool checks for four independently-documented hook techniques inside
the visible window, and scores by how many are present (0-4), not by
which one:

1. **Curiosity gap** — "the mistake nobody tells you," "here's why," "the
   real reason." Withholds the payoff to earn the tap.
2. **Direct address** — "you," "your." Makes the reader the subject of the
   sentence instead of a bystander.
3. **A number** — "3 mistakes," "12 months." Numbers set a concrete,
   scannable expectation for what follows.
4. **A question** — invites an internal answer before the reader has
   decided whether to keep reading.

These four map to the general "pattern interrupt / specificity / open
loop" hook vocabulary used across copywriting and content-marketing
literature — the tool doesn't score literary merit, only presence of a
mechanism.

**Sources:**
- Sprout Social, hook-writing guidance for short-form social copy
- Buffer Blog, caption hook examples and breakdowns
- HubSpot Blog, "How to Write a Hook" (curiosity gap / open loop framing)
- Copyhackers / direct-response copywriting canon on curiosity gaps and
  specificity (widely cited across marketing blogs, not proprietary to
  any one platform)

## 3. CTA vs. engagement bait — a real distinction, not a style choice

A **specific CTA** ("save this," "comment [word]," "DM me [word]") tells
the reader exactly what to do and why. **Engagement bait** ("like this if
you agree," "tag someone who...") explicitly asks for a vote-style
interaction purely to inflate a metric.

Meta has stated engagement-bait phrasing is targeted by platform
enforcement, and agencies tracking reach data since the 2022 policy
tightening report suppressed distribution on posts using it. This is why
`caption_hook_analyzer.py` treats bait-pattern hits as a **penalty**, not
as CTA credit, even though both read as "asking for interaction" on the
surface.

**Sources:**
- Meta Newsroom / Instagram Help Center, "Engagement Bait" policy pages
  (Meta's own definition and enforcement stance)
- Later Blog, "Instagram Engagement Bait: What It Is and Why to Avoid It"
- Hootsuite Blog, coverage of Instagram's engagement-bait enforcement
- Social Media Today, reporting on reach-suppression patterns tied to
  bait-style CTAs

## 4. Length — a band, not a rule

Caption length correlates with format and intent more than with a single
"ideal" number. The tool uses **40-150 words** as the sweet-spot band
because it's the range that consistently appears across independent
guides as balancing "enough context to earn a comment" against "short
enough that the hook still carries the whole caption." Below 40 words is
fine for punchy meme-style posts; above 150 words needs an even stronger
hook to survive the truncation cut.

The **2,200-character hard cap** is a platform constant (not a heuristic)
— exceeding it means Instagram truncates the caption regardless of how
good the hook is, so the tool treats this as a near-automatic score
penalty rather than a soft signal.

**Sources:**
- Hootsuite Blog, Instagram caption length benchmarks
- Sprout Social, caption length guidance by post type
- Later Blog, "What's the Ideal Instagram Caption Length?"
- Meta / Instagram Help Center, character-limit documentation

## 5. Readability on a small screen

Paragraph breaks and moderate emoji use (roughly 2-15% of word count) aid
scanning on a phone screen; a wall of text or emoji-per-word density reads
as low-effort or spammy. This dimension is weighted lowest (20%) in the
composite because it's a hygiene factor, not a differentiator — nearly any
caption can fix it in seconds, unlike hook quality.

**Sources:**
- Nielsen Norman Group, mobile-reading and scanning-pattern research
  (general web/mobile UX findings applied to caption formatting)
- Sprout Social, formatting guidance for mobile-first captions
- Buffer Blog, caption formatting examples

## Related

- `references/hashtag_strategy_2026.md` — the companion hashtag-set review
- `references/algorithm_signals_2026.md` — format-specific ranking signals
  this caption sits inside (Reels, carousel, single image)
