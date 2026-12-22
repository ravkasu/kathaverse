# Kathaverse architecture

How an episode goes from a story idea to YouTube and the website. Every tool is free and runs on your Mac. Nothing is uploaded until you have watched it.

```mermaid
flowchart TD
    subgraph PLAN["1 · Plan"]
        A1[Story idea<br/>EPISODES.md, GROWTH_PLAN.md,<br/>analytics report]
    end

    subgraph WRITE["2 · Write (Claude Code)"]
        B1[Episode JSON<br/>channels/kathaverse/episodes/epNN-*.json<br/>scenes · dialogue · voices · Shorts ·<br/>title · description · sources]
        B2[New art if needed<br/>characters/*.svg · backgrounds/*.svg<br/>registered in manifest.json]
    end

    subgraph RENDER["3 · Render: python -m pipeline.animate EP.json --shorts"]
        C1[Voices<br/>edge-tts en-IN, one file per line]
        C2[Timeline<br/>scene length fits the speech]
        C3[Frames<br/>resvg SVG → Pillow: camera, motions,<br/>blink + lip-sync, light, particles, captions]
        C4[Sound<br/>Pixabay music + FFmpeg-made SFX]
        C5[FFmpeg encode<br/>1920×1080 episode · 1080×1920 Shorts ·<br/>thumbnail]
    end

    subgraph REVIEW["4 · Review gate (you)"]
        D1[submit → channels/kathaverse/review/]
        D2{You watch it}
        D3[approved/]
        D4[rejected: fix the JSON, render again]
    end

    subgraph PUBLISH["5 · Publish"]
        E1[pipeline.upload --channel kathaverse run<br/>YouTube Data API, OAuth, private +<br/>scheduled 9:00 am IST · quota ledger]
        E2[uploaded/ + YouTube IDs]
        E3[pipeline.site_guard kathaverse<br/>rebuilds the site from live videos,<br/>refuses a much smaller one]
        E4[GitHub Pages<br/>ravkasu.github.io/kathaverse]
    end

    subgraph LEARN["6 · Learn"]
        F1[pipeline.analytics<br/>reports/kathaverse/DATE.md<br/>subs · views · watch hours · best hooks]
    end

    A1 --> B1
    B1 --> B2
    B1 --> C1 --> C2 --> C3 --> C5
    B2 --> C3
    C4 --> C5
    C5 --> D1 --> D2
    D2 -- approve --> D3
    D2 -- reject --> D4 --> B1
    D3 --> E1 --> E2 --> E3 --> E4
    E2 --> F1 --> A1
    S[schedule/kathaverse_schedule.sh<br/>runs upload ~1:35 pm IST and<br/>site publish 9:05 am IST each day] -.-> E1
    S -.-> E3
```

## Where things live

| Path in `kathaverse-engineering/` | What it is |
|---|---|
| `channels/kathaverse/episodes/` | One JSON per episode: the whole script, voices, Shorts, metadata and sources |
| `channels/kathaverse/characters/`, `backgrounds/` | Flat 2D SVG art. `manifest.json` lists every character's size and kind |
| `channels/kathaverse/{review,approved,uploaded}/` | Metadata, thumbnails and YouTube IDs for each video (the videos themselves are not in git) |
| `pipeline/animate/` | Renderer: voice, timeline, motion, effects, captions, Shorts, thumbnail |
| `pipeline/upload/`, `pipeline/site/`, `pipeline/analytics/` | YouTube upload, website build and publish, stats reports |
| `schedule/kathaverse_schedule.sh` | Daily release script (edit the dates for each batch) |
| `tools/kathaverse/` | Scripts that generated the Episode 10-14 art and episode JSONs, plus a contact-sheet preview |
| `config.yaml` | Channel IDs, quota budget, publish times |
| `EPISODES.md` | Episode guide: story names, lessons, places, Shorts, status, and what's next |

The same pipeline also runs the Itscrazyworldtour channel (`queue/`, `review/`, `approved/`, `uploaded/` at the top of this folder).

## Not in git (on purpose)

| What | Why | Where it lives |
|---|---|---|
| `.env`, `client_secret.json`, `token.json`, `kathaverse.token.json` | Keys and sign-ins; this repo is public | Your private store (copied to `~/Downloads/kathaverse-keys/` on 3 Dec 2026) |
| Music `.mp3` files | Pixabay licence does not allow re-sharing the raw files | `~/Downloads/kathaverse-keys/music/`; links in `assets/music/LICENSES.md` |
| Rendered `.mp4`/`.m4a`/`.wav` | Big; the finished videos are on YouTube | Re-render any time from the episode JSON |
| `.venv/`, `work/`, `site/`, `data/cache/` | Rebuilt automatically | Recreated by setup or the next run |

## Set up on a Mac (from a clone of this repo)

```bash
git clone https://github.com/ravkasu/kathaverse.git ~/Desktop/kathaverse
cd ~/Desktop/kathaverse/kathaverse-engineering
brew install ffmpeg
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt
cp ~/Downloads/kathaverse-keys/env.txt .env
cp ~/Downloads/kathaverse-keys/{client_secret.json,token.json,kathaverse.token.json} .
mkdir -p assets/music && cp ~/Downloads/kathaverse-keys/music/*.mp3 assets/music/
python -m pipeline.config      # checks config and quota plan
pytest -q
```

Make an episode:

```bash
python -m pipeline.animate channels/kathaverse/episodes/ep10-prahlada-narasimha.json --preview   # quick look
python -m pipeline.animate channels/kathaverse/episodes/ep10-prahlada-narasimha.json --shorts    # full render
python -m pipeline.animate submit channels/kathaverse/episodes/ep10-prahlada-narasimha.json      # -> review/
```
