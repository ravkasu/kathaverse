#!/bin/zsh
# Kathaverse daily release loop (IST). Start once and leave it running:
#   nohup zsh schedule/kathaverse_daily.sh >> schedule/schedule.log 2>&1 &
# Every day:
#   13:35 IST (just after YouTube's daily quota resets): upload up to 2 episodes + 4 Shorts from
#             channels/kathaverse/approved/, private, set to go public next day 9:00 am IST.
#   09:05 IST: rebuild and publish the website with the videos that just went live.
# It only uploads what is in approved/, so nothing you haven't approved goes out.
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python
ist() { TZ=Asia/Kolkata date +%H%M; }
echo "=== daily loop started $(TZ=Asia/Kolkata date '+%d %b %H:%M IST') ==="
last_up=""; last_site=""
while true; do
  today=$(TZ=Asia/Kolkata date +%Y%m%d); now=$(ist)
  if [ "$now" -ge 1335 ] && [ "$last_up" != "$today" ]; then
    echo "=== $(TZ=Asia/Kolkata date '+%d %b %H:%M IST') upload ==="
    $PY -m pipeline.upload --channel kathaverse run --no-browser --limit 6
    last_up=$today
  fi
  if [ "$now" -ge 0905 ] && [ "$now" -lt 1335 ] && [ "$last_site" != "$today" ]; then
    echo "=== $(TZ=Asia/Kolkata date '+%d %b %H:%M IST') site ==="
    $PY -m pipeline.site.publish kathaverse
    last_site=$today
  fi
  sleep 300
done
