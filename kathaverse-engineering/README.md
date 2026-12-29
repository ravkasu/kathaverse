> **Moved here on 3 Dec 2026.** This folder is the full source of the Kathaverse Studio TV and
> Itscrazyworldtour pipeline, formerly `~/Desktop/claude-projects/youtube-automation-ch1`. Run it from a
> clone of this repo. Start with [ARCHITECTURE.md](ARCHITECTURE.md) (flow diagram and setup) and
> [EPISODES.md](EPISODES.md) (episode guide). Keys, music files and rendered videos are not in git; see
> ARCHITECTURE.md for where they are.

# YouTube content pipeline: Itscrazyworldtour

A semi-automated pipeline that turns researched topic ideas into original travel and
spiritual-destination videos (Shorts and long-form), holds each one for **human review**,
then uploads approved videos on a schedule. Free tools only.

```
research ──► queue/ideas.json
                 │  (Claude Code writes a script JSON when you ask)
                 ▼
          queue/scripts/*.json ──► media (footage, music, optional voice + captions)
                                        ▼
                                   assembly ──► review/   ◄── YOU watch it
                                                   │ move to approved/
                                                   ▼
                                               upload ──► uploaded/  (scheduled publish)
                                                   ▼
                                         analytics ──► reports/  ──► next topics
```

## Status

| Phase | Module | Status |
|---|---|---|
| 1 | Scaffold, config, quota estimate | done |
| 2 | Research (`pipeline/research`, incl. own-channel stats) | done |
| 3 | Script JSON (`queue/scripts`, `schemas/`) | done |
| 4 | Media (`pipeline/media`: Pixabay, Wikimedia photos, edge-tts, Whisper) | done |
| 5 | Assembly (`pipeline/assembly`) | done |
| 6 | Review gate (`pipeline/review`) | done |
| 7 | Upload (`pipeline/upload`) | next |
| 8 | Scheduler (`.github/workflows`) | |
| 9 | Analytics (`pipeline/analytics`) | |
| 10 | Monetisation tracker (`pipeline/monetisation`) | |

## Second channel: Kathaverse Studio TV (animated)

Animated Indian-mythology stories. Everything lives in `channels/kathaverse/`:
`manifest.json` (characters and backgrounds), `characters/*.svg`, `backgrounds/*.svg`,
`episodes/<id>.json` (scenes, voices, motions, metadata), written by Claude Code on request.

```bash
python -m pipeline.animate channels/kathaverse/episodes/<id>.json --preview   # fast check
python -m pipeline.animate channels/kathaverse/episodes/<id>.json             # -> work/<id>/render/video.mp4
```

Voices: edge-tts. Art: flat 2D SVG rendered with resvg, animated with Pillow, encoded with
FFmpeg. The render stops at `work/`; you watch it before anything is uploaded.

```bash
python -m pipeline.animate channels/kathaverse/episodes/<id>.json --shorts   # episode + Shorts + thumbnail
python -m pipeline.animate submit channels/kathaverse/episodes/<id>.json     # -> channels/kathaverse/review/
# then lock and queue it: docs/CLOUD_UPLOADS.md (GitHub uploads it)
python -m pipeline.upload --channel kathaverse auth        # once: sign in as the Kathaverse account
python -m pipeline.upload --channel kathaverse run         # Shorts always publish after their episode
python -m pipeline.site kathaverse                         # website of approved/uploaded videos -> site/kathaverse/
python -m pipeline.site.serve kathaverse                   # preview it at http://localhost:8790
python -m pipeline.site_guard kathaverse                   # publish it; refuses an empty or much smaller site
python -m pipeline.analytics --channel kathaverse          # stats + monetization progress -> reports/kathaverse/
```

Both channels share one Google Cloud project, so they share the 10,000 units/day quota.

## Setup

Requires Python 3.11 or 3.12 (newer versions lack wheels for some media libraries) and FFmpeg.

```bash
brew install ffmpeg
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env        # then add your free API keys: see docs/SETUP_KEYS.md
python -m pipeline.config   # checks config.yaml and prints the daily quota plan
pytest

# Make one video (after Claude Code writes queue/scripts/<id>.json)
python -m pipeline.script validate
python -m pipeline.media <id>        # footage/photos/music (+ voice & captions if voice: true)
python -m pipeline.assembly <id>     # -> work/<id>/render/video.mp4 + thumbnail.jpg
python -m pipeline.review submit <id> # -> review/<id>/ and opens the review page. STOPS here.
# Itscrazyworldtour: you approve by moving review/<id> to approved/ (or: python -m pipeline.review approve <id>)
```

## Folders

| Folder | What goes there |
|---|---|
| `pipeline/` | One small, independent package per phase |
| `queue/ideas.json` | Ranked topic ideas from research |
| `queue/scripts/` | One script JSON per video, written by Claude Code on request |
| `work/` | Temporary media while building (gitignored) |
| `review/` | Finished videos waiting for you. The pipeline stops here. |
| `approved/` | Move a video folder here to approve it for upload |
| `uploaded/` | Uploaded videos and their YouTube IDs |
| `reports/` | Weekly analytics and monetisation reports |
| `assets/music/` | Royalty-free music you download, with `LICENSES.md` |
| `data/` | Quota ledger and run state (gitignored) |

## Secrets

Kept in `.env`, `client_secret.json` and `token.json`, all gitignored. YouTube access uses
OAuth only. The pipeline never asks for or stores a password. In GitHub Actions they go in
GitHub Secrets.

## Steps you have to do by hand

These cannot be automated, or shouldn't be:

1. **Channel setup.** The channel already exists. Verify it by phone (YouTube Studio →
   Settings → Channel → Feature eligibility) so custom thumbnails and videos over 15 minutes
   are unlocked.
2. **Google Cloud project** for the channel's Google account: enable YouTube Data API v3 and
   YouTube Analytics API, set up the OAuth consent screen, and create a Desktop OAuth client.
   Phase 7 walks you through it.
3. **First OAuth sign-in.** You sign in once in a browser as the channel account. That
   creates `token.json`.
4. **YouTube API compliance audit.** Videos uploaded through an unaudited API project are
   locked to **private**. To publish publicly through the API you must apply for an audit
   (free, takes days to weeks). Until then you can upload with the pipeline and switch
   visibility in Studio yourself.
5. **Quota increase request** if you keep 6 uploads a day (see Limits).
6. **Reviewing every video** before it is uploaded.
7. **Partner Program application** in YouTube Studio → Earn, once you meet the thresholds.
8. **AdSense account** creation and linking, plus tax info, done during the YPP application.
9. **Downloading music** and recording its licence in `assets/music/LICENSES.md`.

## Limits of the free tools

| Tool | Limit | What we do about it |
|---|---|---|
| YouTube Data API | 10,000 units/day. Upload ≈ 1,600, search 100, thumbnail 50 | `pipeline.config` estimates daily use; the upload module (Phase 7) keeps a ledger and holds uploads that would go over |
| Your plan: 5 Shorts + 1 long/day | 6 × 1,600 + 50 + 300 = **9,950 units**, more than the 9,700 budget | Ask Google for a quota increase, or drop to 5 uploads/day, or run research on another API project |
| Unaudited API project | Uploads forced to private | Audit request (manual step 4) |
| Shorts thumbnails | API cannot set custom thumbnails on Shorts | Thumbnails made for long videos only |
| pytrends | Unofficial, unmaintained, often blocked (HTTP 429) | Research treats Trends as optional and falls back to YouTube search |
| Pexels / Pixabay API | Pexels 200 req/hour, 20,000/month; Pixabay 100 req/min. Free for commercial use, attribution appreciated | Cache downloads; credit in descriptions. Specific places (e.g. Amarnath) often have little or no footage |
| edge-tts | Unofficial use of a Microsoft service, no SLA, may change | Voice is optional and swappable |
| GitHub Actions | 2,000 free minutes/month on private repos (unlimited on public) | Rendering stays local. Actions only runs research, upload and analytics |

## YouTube policy and monetisation risks

- **Inauthentic or reused content** is the biggest risk for this channel. Stock-footage
  compilations with only music are a common reason YPP applications get rejected. Each video
  needs something original: specific facts and travel info on screen, your own structure and
  edit, your own footage where you have it, and narration where it helps.
- **Volume.** Six near-identical videos a day can be flagged as mass-produced. Vary the
  structure, and keep the review gate honest: reject weak videos.
- **AI disclosure.** Set `contains_synthetic_media: true` on any video showing realistic
  AI-generated or altered scenes. Stock footage with text overlays doesn't need it.
- **Music.** Use only tracks whose licence allows monetised YouTube use, such as the YouTube
  Audio Library or Pixabay Music, and keep a record of each.
