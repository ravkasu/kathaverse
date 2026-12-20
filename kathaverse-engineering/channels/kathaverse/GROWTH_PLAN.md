# Kathaverse growth plan (reworked 20 Dec 2026)

Owner's goal (20 Dec 2026): earn money from the channel by the end of January 2027.

## Where the channel stands (Studio, 20 Dec 2026)

| What | Now | Needed |
|---|---|---|
| Subscribers | 14 | 500 (fan funding tier), 1,000 (ad revenue tier) |
| Public uploads, last 90 days | 3+ (done) | 3 |
| Shorts views, last 90 days | 493 qualified | 3M (fan funding) or 10M (ad revenue) |
| Watch hours, last 12 months | 7 | 3,000 (fan funding) or 4,000 (ad revenue) |
| 2-Step Verification | **off** | required to apply |

Last 28 days: 3.2k views, 13.6 watch hours, 1.9k of the views from Shorts.
Shorts: **69.8% swiped away**, 30.2% stayed. Best Short: "Why is Ayyappa called Manikandan?" (318 views).
Several Shorts got 0 views (e.g. the Pole Star one): YouTube showed them to a few people,
they swiped, and it stopped showing them.

## Honest timeline

To reach 3M Shorts views in 90 days we need about 33,000 Shorts views a day. Today it's about 70.
Only one or more viral Shorts can close that gap, and nobody can promise one. After the
thresholds are met, YouTube's review usually takes 2-4 weeks, then AdSense setup.
**YouTube money from Kathaverse by 31 Jan 2027 is very unlikely (well under 1 in 10).**
A realistic target: a first viral Short in January, the 500-subscriber tier in Feb-Mar 2027.

Faster money: **Itscrazyworldtour** (7.3k subscribers, past Shorts with millions of views)
may already be close to, or over, the bar. Check its Earn tab first.

## What changes now

1. **New Short format ("fullbleed", pipeline/animate/shorts.py).** The old Short spent the
   first second on a static title card above a small square picture: that's the swipe.
   Now the picture fills the whole screen, the first frame is already moving (punch-in zoom
   and a hit sound), and the hook is a big **question** that the Short answers. No channel
   label, no 3-second end card (a small "Full story: Episode N" pill only at the very end, so
   it loops). Captions are 3 big words at a time.
2. **Cold opens.** Each Short starts on its most dramatic spoken line, not on narration.
3. **2 stronger Shorts a day instead of 4**, at 12:00 and 19:00 IST (batch_times in
   config.yaml), and **1 episode a day** at 9:00 IST instead of 2. Fewer, better uploads also
   look less "mass-produced" to YPP reviewers.
4. **Titles that make people curious**, not summaries. Shorts keep "#shorts #viral" (owner's rule).
5. **Audience: the whole family.** Indian mythology Shorts are watched by adults and teens
   far more than by small children. New titles and tags drop "for kids". Videos stay set to
   *not made for kids* only while that is honestly true; YouTube can override it (Studio shows
   "Made for kids (set by YouTube)"), which turns off comments, the notification bell and most
   recommendations. Check this in Studio and fix the content, not just the label, if it happens.

## Hindi and Telugu

- YouTube's multi-language audio is open to all creators (since Sep 2025): one video, extra
  audio tracks. Views all count on the same video, so this is better than separate channels.
- Step 1 (free, now): in Studio > Settings > Upload defaults > Advanced, check whether
  **auto-dubbing** is offered for this channel; if so, turn it on for Hindi.
- Step 2 (after the new Short format proves itself): our own Hindi and Telugu tracks with
  edge-tts voices (hi-IN-SwaraNeural / MadhurNeural, te-IN-ShrutiNeural / MohanNeural). Claude
  writes the translated lines; the pipeline renders a dub-only audio track fitted to each
  scene's timing. Uploading a track is done in Studio (the Data API can't), about 1 min per video.

## Weekly check (from analytics)

Subscribers, Shorts views last 90 days, "stayed to watch" % (target: over 50%),
top 3 Shorts and their hooks. Keep what works, drop what doesn't.

## Decisions log

- 2026-11-25: Publishing daily at 2:00 pm IST, 1 episode + 3 Shorts together.
- 2026-12-03: 2 episodes + 4 Shorts a day, all at 9:00 IST.
- 2026-12-20: Owner: "whatever you want you do, I want money before January end." Reworked to
  1 episode (9:00) + 2 Shorts (12:00, 19:00) a day, full-bleed question-hook Shorts, 2 per episode.
  Ep 23-26 Shorts re-cut and re-rendered in the new format.

---

## Earlier plan (25 Nov 2026), kept for reference


Goal: monetization eligibility by about 25 Jan 2027 (started 25 Nov 2026).

## The bar (YouTube Partner Program, full ad revenue)

Either path, plus 1,000 subscribers:

| Path | Requirement | Realistic for us? |
|---|---|---|
| Shorts | 10 million public Shorts views in the last 90 days | **Yes, main route.** Channel 1 got 5M views in a week from Shorts. |
| Long videos | 4,000 public watch hours in the last 12 months | Harder: about 80,000 views of a 7-min episode at 3 min average watch. It also counts, so episodes still help. |

Also needed (manual, by you): 2-step verification on kathaverse.studio.tv@gmail.com, an AdSense
account, no Community Guidelines strikes. After applying, YouTube's human review usually takes
about a month, so **the thresholds should be met by about week 5-6** to finish inside 2 months.

There is no guarantee. Views depend on the algorithm. What we control is volume, hooks and quality.

## What we do each week

| What | How many | Notes |
|---|---|---|
| Full episode (6-8 min) | 1 | Story + real place + lesson. Builds watch hours and subscribers. |
| Shorts cut from the episode | 4-5 | Hook question in the first 2 s, cliffhanger ending pointing to the episode. |
| Standalone "Kathaverse Minis" Shorts | 7-9 | 30-45 s one-scene stories with existing characters (e.g. "Why is Ganesha's vehicle a mouse?"). Fast to make: no new art. |
| **Total Shorts** | **~2 per day** | |

## Growth levers

1. **Cross-promotion from Itscrazyworldtour** (7.3k subs, viral temple Shorts): community post,
   pinned comments on top Shorts, and temple Shorts that pair with a Kathaverse story (e.g. a Palani
   darshan Short linking to Episode 1). This is the single biggest early boost.
2. **Hooks and loops**: first line is a question, last frame flows into the first.
3. **Series and continuity**: each episode answers something from the last (Ep 2 explains Ganesha's broken tusk from Ep 1).
4. **Festival timing**: stories tied to upcoming festivals get search traffic.
5. **Hindi versions** (later): the Hindi audience for mythology is much larger. edge-tts has Hindi voices, so this is cheap to test.

## Limits to keep in mind

- **Quota:** both channels share 10,000 API units per day, and one upload costs about 1,600, so
  about 6 uploads a day in total. Channel 1's plan is 5 Shorts a day, which leaves room for only
  1 Kathaverse upload. We need either a quota increase (free form, takes weeks) or a new split
  between the channels.
- **YouTube policy:** no bought views, sub-for-sub or misleading titles; those get channels rejected.
  Every video stays original (own story, own art, own edit) and goes through your review.
- **Inauthentic content check:** YPP reviewers look for mass-produced, repetitive videos. Each Short
  needs its own story or angle, not the same template with words swapped.

## Weekly check (from analytics)

Subscribers, Shorts views in the last 90 days, watch hours, top 3 Shorts by views, and which hooks worked.

## Decisions log

- 2026-11-25: Publishing is daily at 2:00 pm IST, 1 episode + 3 Shorts together (your call).
- 2026-11-25: Kathaverse gets quota first (6,450 units/day held for it).
- 2026-11-25: Episode 3 is Ayyappa, timed for the Sabarimala season (Nov-Jan search peak).
- 2026-11-25: Shorts are now cut to exact lines (target 25-35 s) and have original sound effects.
- 2026-11-25: Daily stats report: `python -m pipeline.analytics --channel kathaverse`.
- Next: "Why...?" question Shorts series; a Hindi and Telugu test of the same Short; festival episodes
  (Gita Jayanti, Vaikuntha Ekadashi, Sankranti/Pongal).
