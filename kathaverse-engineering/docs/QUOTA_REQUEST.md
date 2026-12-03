# YouTube API quota increase: ready-to-paste answers

Form: https://support.google.com/youtube/contact/yt_api_form → choose **"I would like to request
additional quota"** (YouTube API Services audit and quota extension form).

Sign in as the Google account that owns the Cloud project. Answers below; fill in the bits in [brackets].

---

**Organization / developer name:** [Your name], independent creator

**Website / contact email:** [your email]

**Google Cloud project number:** 526642194104

**API(s):** YouTube Data API v3, YouTube Analytics API

**Current quota:** 10,000 units/day. **Requested quota:** 30,000 units/day.

**Describe your API client:**
> A private, internal publishing tool used only by me to upload and schedule videos to the two
> YouTube channels I own: "Itscrazyworldtour" (travel and temple guides) and "Kathaverse Studio TV"
> (original animated stories from Indian mythology, about 6-minute episodes plus Shorts). The tool
> is a command-line Python program on my own computer. It is not offered to other users and
> stores no data about other people.

**How does it use the API?**
> - `videos.insert` to upload my own finished videos as private with a scheduled publish time
>   (`status.publishAt`), plus `thumbnails.set` for episode thumbnails.
> - `channels.list` (mine=true) to confirm it is signed in to the right channel before uploading.
> - `videos.list` and the YouTube Analytics API (my own channels only) for a daily report of my
>   channels' views and watch time.
> Every video is reviewed by me before upload; the tool only uploads videos I have approved.

**Why do you need more quota?**
> I publish on a fixed daily schedule: Kathaverse Studio TV releases 1 episode and 3 Shorts every
> day at 2 pm IST, and Itscrazyworldtour publishes about 5 Shorts a day. One upload costs 1,600
> units, so this needs about 9 uploads a day (≈14,500 units) plus thumbnails and reporting,
> which is more than the default 10,000. 30,000 units gives room for both channels and occasional
> re-uploads without hitting the limit.

**Expected daily usage:**
| Use | Per day | Units |
|---|---|---|
| Kathaverse: 1 episode + 3 Shorts | 4 × videos.insert | 6,400 |
| Kathaverse: extra Shorts (series, language tests) | 3 × videos.insert | 4,800 |
| Itscrazyworldtour Shorts | 5 × videos.insert | 8,000 |
| Thumbnails | 2 × thumbnails.set | 100 |
| Channel checks and reports | lists | ~20 |
| **Total** | | **≈19,300** (requesting 30,000 for headroom) |

**Do you comply with the YouTube API Services Terms and Developer Policies?** Yes.

**Does the client display YouTube data to other users?** No. It is used only by me, for my own channels.

---

Tips:
- Google may ask for a screen recording of the tool. Record the terminal running
  `python -m pipeline.upload --channel kathaverse run --dry-run` and the review page.
- Approval usually takes a few days to a few weeks. Until then the quota priority in `config.yaml`
  keeps Kathaverse's daily batch safe.
