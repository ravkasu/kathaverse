# Uploads without the Mac

`.github/workflows/kathaverse-daily.yml` runs on GitHub every day. It uploads approved videos to
YouTube as private with a publish time (9:00 AM IST the next day), saves the records in
`channels/kathaverse/uploaded/`, and refreshes the website. Once a day it also
saves the channel's stats in `reports/kathaverse/`. The Mac can be off.

**Status:** switched off until `"enabled"` in `channels/kathaverse/cloud_queue.json` is `true`.

## How a video gets out

1. The owner approves an episode in their own words.
2. `python -m pipeline.cloud.pack` locks its files into `epNN.locked` and lists the exact folders,
   checksums and the owner's words in `cloud_queue.json`.
3. The locked file goes to the `upload-queue` release of this repo. The repo is public, but the
   file can only be opened with the YouTube sign-in that GitHub keeps as a secret.
4. Committing `cloud_queue.json` to main starts the job; it also runs three times a day.

## Rules it keeps

- **Only approved videos.** It uploads the folders listed in the queue, only with an approval, and
  only if each video's checksum is the approved one.
- **Never twice.** Before uploading it reads every video on the channel, private and scheduled ones
  included. A video with the same title or description is recorded, not uploaded. If the list looks
  incomplete, nothing is uploaded.
- **One uploader.** Two runs can't overlap. The Mac loop (`schedule/kathaverse_daily.sh`) doesn't
  check the channel first, so it must stay off once this is on.
- **Right channel.** It stops if the sign-in belongs to another channel.

## Sign-in

The only secret is `YOUTUBE_TOKEN_JSON`: the whole content of `kathaverse.token.json`, saved by the
owner under Settings > Secrets and variables > Actions. The owner saves it; it never goes in a chat,
a commit or a log. If the Google app is in "Testing", Google ends each sign-in after 7 days, so the
app must be "In production" and the sign-in made after that change.

To renew the sign-in on the Mac, double-click `Kathaverse sign-in.command`. It opens Google's page,
checks the channel, says if Google will end the sign-in after 7 days, and saves it on GitHub (or
opens GitHub's page with the value already copied).

## Limits

Since June 2026 YouTube counts uploads apart from the 10,000 daily units: 100 uploads a day by
default. The queue's `max_uploads_per_run` and `per_day` are our own limits.

To stop everything: set `"enabled": false`, or disable the workflow on the repo's Actions tab.
