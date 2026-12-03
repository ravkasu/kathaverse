# Getting every key and credential (all free)

You need 5 things. All are free, none needs a credit card.

| # | What | Used in | Where it goes | Time |
|---|---|---|---|---|
| 1 | YouTube Data API key | Phase 2 research | `.env` → `YOUTUBE_API_KEY` | 5 min |
| 2 | Pexels API key | Phase 4 footage | `.env` → `PEXELS_API_KEY` | 3 min |
| 3 | Pixabay API key | Phase 4 footage + music | `.env` → `PIXABAY_API_KEY` | 3 min |
| 4 | OAuth client (`client_secret.json`) | Phase 7 upload, Phase 9 analytics | file in repo root | 15 min |
| 5 | GitHub Secrets | Phase 8 scheduler | GitHub repo settings | 5 min |

**Before you start:**
- Use the channel's Google account (the one that owns Itscrazyworldtour) for steps 1 and 4,
  not your Claude account. A separate Chrome profile for the channel account avoids mix-ups.
- Create your `.env` once: `cp .env.example .env`, then open `.env` in any text editor.
- Never paste keys into chat, code, screenshots, or `config.yaml`. Only into `.env`.

---

## 1. YouTube Data API key

1. Go to https://console.cloud.google.com and sign in with the **channel's** Google account.
   Accept the terms if it's your first time.
2. At the top left, click the project picker → **New Project**. Name it `yt-pipeline` →
   **Create**. Make sure `yt-pipeline` is selected in the picker afterwards.
3. Left menu → **APIs & Services → Library**. Search for and **Enable** each of:
   - **YouTube Data API v3**
   - **YouTube Analytics API** (for Phase 9)
4. Left menu → **APIs & Services → Credentials** → **+ Create credentials → API key**.
5. Copy the key. Then click **Edit API key** (or the key's name):
   - Under **API restrictions** choose **Restrict key** and tick **YouTube Data API v3**.
   - **Save**.
6. In `.env`: `YOUTUBE_API_KEY=` followed by the key.

Limits: 10,000 units/day for the whole project (shared with uploads). Research uses about 300.

## 2. Pexels API key (stock video): optional, currently unavailable

> **As of Nov 2026 Pexels has paused new API keys** ("New API key issuance is currently
> paused"). Skip this step. The pipeline runs on Pixabay alone and picks up Pexels
> automatically if you add a key later.

1. Go to https://www.pexels.com and **Join** (free account), or log in.
2. Go to https://www.pexels.com/api/ → **Your API Key** (or "Get Started").
3. Fill the short form: project name `Itscrazyworldtour pipeline`, describe it as "Finding
   stock footage for my travel YouTube channel", and give your channel URL as the website.
   Accept the terms → the key is shown at once.
4. In `.env`: `PEXELS_API_KEY=` followed by the key.

Limits: 200 requests/hour, 20,000/month. Free for commercial use including monetised
YouTube. Attribution isn't required, but we'll credit creators in descriptions anyway.

## 3. Pixabay API key (stock video and music)

1. Go to https://pixabay.com → **Join** (free account), confirm your email, log in.
2. Go to https://pixabay.com/api/docs/. While logged in, the **Parameters** table shows
   your personal key next to `key` (highlighted).
3. In `.env`: `PIXABAY_API_KEY=` followed by the key.

Limits: 100 requests per 60 s. Results must be cached (we do). Content is free for
commercial use under the Pixabay Content License.

> Pixabay's API doesn't serve music. For music you download tracks by hand from
> https://pixabay.com/music/ or the YouTube Audio Library (Studio → Audio library) into
> `assets/music/` and note each in `assets/music/LICENSES.md`. No key needed.

## 4. OAuth client for uploading (`client_secret.json`)

This lets the pipeline upload to **your** channel. You sign in once in a browser, so no
password ever goes into the pipeline. Do this in the same `yt-pipeline` project.

**a. Consent screen**
1. Left menu → **APIs & Services → OAuth consent screen** (now called **Google Auth
   Platform**) → **Get started**.
2. App name: `yt-pipeline`. User support email: the channel's Gmail → **Next**.
3. Audience: **External** → **Next**. Contact email: the channel's Gmail → **Next** →
   agree → **Create**.

**b. Scopes**
4. **Data Access → Add or remove scopes**. Paste these into the "Manually add scopes" box
   → **Add to table** → **Update** → **Save**:
   ```
   https://www.googleapis.com/auth/youtube.upload
   https://www.googleapis.com/auth/youtube
   https://www.googleapis.com/auth/yt-analytics.readonly
   ```

**c. Who can sign in**
5. **Audience → Test users → + Add users** → the channel's Gmail → **Save**.
6. Then on the same page click **Publish app** → **Confirm** (status becomes "In production").
   - Why: in "Testing" mode Google expires your sign-in every **7 days**, which would break
     the scheduled uploads every week.
   - You won't be asked to get the app verified for personal use. When you sign in you'll see
     **"Google hasn't verified this app"**. That's expected because it's your own app: click
     **Advanced → Go to yt-pipeline (unsafe)**.

**d. Client file**
7. **Clients → + Create client**. Application type: **Desktop app**, name `yt-pipeline-desktop`
   → **Create**.
8. Click **Download JSON** in the dialog (or the download icon in the list later). Rename the
   file to `client_secret.json` and put it in the repo root, next to `config.yaml`. It's
   gitignored.

In Phase 7 I'll run a one-time sign-in. A browser opens, you pick the channel account, and
`token.json` is created. That's the only time you sign in.

**e. API audit (needed to publish publicly through the API)**
9. Until audited, every upload from this project is locked to **Private**. After Phase 7
   works, submit the free audit form: https://support.google.com/youtube/contact/yt_api_form
   (choose "API compliance audit"). Use the same form to ask for more quota if you keep
   6 uploads a day. It takes days to weeks. Meanwhile you can switch videos to public or
   scheduled in YouTube Studio yourself.

## 5. GitHub Secrets (Phase 8, later)

Only needed once the scheduler runs on GitHub Actions.

1. Create a **private** GitHub repo and push this project (I'll do the commands in Phase 8).
2. On GitHub: repo → **Settings → Secrets and variables → Actions → New repository secret**.
   Add one for each:

   | Name | Value |
   |---|---|
   | `YOUTUBE_API_KEY` | same as in `.env` |
   | `PEXELS_API_KEY` | same as in `.env` |
   | `PIXABAY_API_KEY` | same as in `.env` |
   | `GOOGLE_CLIENT_SECRET_JSON` | the full text of `client_secret.json` |
   | `GOOGLE_TOKEN_JSON` | the full text of `token.json` (after the Phase 7 sign-in) |

   Or from the terminal with the GitHub CLI: `gh secret set GOOGLE_TOKEN_JSON < token.json`.

---

## Checking it worked

```bash
.venv/bin/python -m pipeline.research   # uses YOUTUBE_API_KEY; shows "youtube" in sources
```

If a key leaks (for example, it's pasted somewhere public): Google Cloud → Credentials →
the key → **Regenerate key**. On Pexels or Pixabay, contact support or create a new key.
Then update `.env` and GitHub Secrets.
