# CLAUDE.md: rules for working in this repo

Semi-automated YouTube pipeline for the channel **Itscrazyworldtour** (travel and spiritual
destinations, India first). Shorts (9:16, 30-60 s) and long videos (16:9, 6-8 min). Default
style is music plus on-screen text; narration only when the user asks for it per video.

## Hard rules

- **Free tools only.** Python, FFmpeg, MoviePy, edge-tts, faster-whisper (local), Pexels and
  Pixabay APIs, YouTube Data API v3 and Analytics API, GitHub Actions.
- **Never call the paid Claude API.** Claude Code writes script JSON files into
  `queue/scripts/` when the user asks. The pipeline only reads them.
- **No secrets in code or config.** Use `.env` (see `.env.example`). `.env`,
  `client_secret.json` and `token.json` stay gitignored. In CI, use GitHub Secrets.
- **OAuth only** for YouTube. Never ask the user for a password. The channel's Google account
  is not the user's Claude account.
- **Review gate.** The pipeline stops at `review/`; upload code and CI read only from `approved/`,
  never from `review/` or `work/`. `review.required` must stay `true`.
  - *Itscrazyworldtour:* the user watches every video and Short before upload. After rendering,
    send them the file and stop.
  - *Kathaverse:* the user gave standing approval on 29 Dec 2026 ("Yes" to uploading new videos from
    now on without asking, starting with Ep 33 and 34). Don't ask per video. Claude does the
    review instead and queues an episode only when it passes "Claude's check" in
    `docs/CLOUD_UPLOADS.md`. If the user withdraws this, set `"standing_approval": null` in
    `channels/kathaverse/cloud_queue.json` and go back to asking.
- **Quota.** 10,000 units/day. Upload ≈ 1,600, search 100, thumbnail 50. Every API call goes
  through the quota ledger. Hold uploads that would go over the budget rather than failing
  halfway.
- **YouTube policy.** Original content that adds real value: specific facts, travel info,
  original edit. No reused or copied content, no spammy repetition across videos. Set the
  synthetic-media disclosure when a video has realistic AI-generated or altered scenes.
  Uploads start private with a scheduled publish time.
- **Licensing.** Record the source and licence of all footage and music. Credit Pexels and
  Pixabay creators in descriptions.

## How to work

- Work in phases (see README). After each phase: run it, show the result, wait for the
  user's OK.
- Each phase is a small, independent package in `pipeline/<module>` with a CLI entry point
  (`python -m pipeline.<module>`) and tests in `tests/`. Modules share data through files
  (`queue/`, `work/`, `review/`), not imports, so any tool can be swapped.
- Write tests for each module and run `pytest` before saying a phase is done. Mock network
  APIs in tests.
- Before building around a free tool, tell the user its limits (quota, rate limits, licence).
- Be honest about manual steps: channel verification, OAuth consent, API audit, YPP
  application, AdSense.

## Script JSON (written by Claude Code on request)

One file per video in `queue/scripts/<id>.json`, with: `id`, `format` (`short` | `long`),
`topic`, `hook`, `sections` (each with `narration`, `on_screen_text`, `footage_query`,
`duration`), `voice` (bool), `title`, `description`, `tags`, `contains_synthetic_media`,
and `sources` for facts. The exact schema is defined in Phase 3.

## Kathaverse Shorts (from 20 Dec 2026, overrides older notes and prompts)

- Exactly **2 Shorts per episode** (a third idea can go under "extra_shorts"; it isn't rendered).
- Each Short opens on its most dramatic spoken line (cold open), never on slow narration.
- Its `hook` is a **question** (about 8 words or fewer) that the Short answers, e.g.
  "Was the crocodile REALLY a crocodile? 😮". 20-40 s long.
- Titles make people curious; avoid "for kids" in new titles and tags.
- Publishing: 1 episode a day at 9:00 IST, Shorts at 12:00 and 19:00 IST (config.yaml).
- Plan, numbers and reasons: channels/kathaverse/GROWTH_PLAN.md.
- **No per-video OK needed for Kathaverse** (owner, 29 Dec 2026): asked "Shall I upload new videos from now on
  without asking, starting with Ep 33 and 34?", the owner answered "Yes". So the "watches every video before upload"
  rule above doesn't apply to new Kathaverse videos. Claude checks each one itself (picture, sound, facts) first.
  Quote those words as the approval in `pipeline.cloud.pack`. Itscrazyworldtour keeps the rule.
