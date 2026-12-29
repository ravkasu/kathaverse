# Uploads without the Mac

`.github/workflows/kathaverse-daily.yml` runs on GitHub every day. It uploads approved videos to
YouTube as private with a publish time (9:00 AM IST the next day), saves the records in
`channels/kathaverse/uploaded/`, and refreshes the website. Once a day it also
saves the channel's stats in `reports/kathaverse/`. The Mac can be off.

**Status:** switched off until `"enabled"` in `channels/kathaverse/cloud_queue.json` is `true`.

## How a video gets out

1. A new episode is rendered, and Claude checks it (below). The owner gave standing approval on
   29 Dec 2026, so nobody asks them per video.
2. `python -m pipeline.cloud.pack kathaverse <kathaverse-epNN.zip>... --checked "<what was checked>"
   --branch <your own branch>` locks the files, lists the exact folders and checksums in
   `cloud_queue.json`, and replaces that branch with one commit holding only the locked files.
   Do it last, once your work is in main, and never merge that commit.
3. The repo is public, but a locked file can only be opened with the YouTube sign-in that GitHub
   keeps as a secret.
4. Committing `cloud_queue.json` to main starts the job; it also runs three times a day.

## Claude's check, before an episode is queued

- Watch frames from every scene of the episode and both Shorts: nothing broken, empty, cut off or
  disrespectful, and the figures match the story.
- The sound is there from start to end, and the length is right (Shorts under 60 s).
- The story, place and sources were checked by web search; title and description match the video.
- All pictures, music and voices are ours or licensed, with credits. Nothing copied.
- It isn't a repeat of an episode that is already out.

If anything fails, fix and render again. If it can't be fixed, leave it out and tell the owner.

## Rules it keeps

- **Only approved videos.** It uploads the folders listed in the queue, only with an approval (the
  owner's standing one or a specific one), and only if each video's checksum is the listed one.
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
