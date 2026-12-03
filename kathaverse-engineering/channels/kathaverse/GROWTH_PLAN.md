# Kathaverse: plan to reach YouTube Partner Program in 1-2 months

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
