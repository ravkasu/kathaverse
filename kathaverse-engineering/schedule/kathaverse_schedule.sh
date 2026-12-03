#!/bin/zsh
# Kathaverse release schedule (IST). Restarted 30 Nov after a Mac restart. Covers Episodes 7-9.
cd "$(dirname "$0")/.." || exit 1   # kathaverse-engineering/ inside your clone of the repo
PY=.venv/bin/python
up() { $PY -m pipeline.upload --channel kathaverse run --no-browser "$@"; }
site() { $PY -m pipeline.site.publish kathaverse; }
wait_until() { while [ "$(TZ=Asia/Kolkata date +%Y%m%d%H%M)" -lt "$1" ]; do sleep 60; done; echo "=== $(TZ=Asia/Kolkata date '+%d %b %H:%M IST') ==="; }

wait_until 202611301335; up --only ep07 --limit 4   # Ep 7 + 3 Shorts -> 1 Dec 9:00
wait_until 202612010905; site
wait_until 202612011337; up --only ep08 --limit 4   # Ep 8 + 3 Shorts -> 2 Dec 9:00
wait_until 202612020905; site
wait_until 202612021339; up --only ep09 --limit 4   # Ep 9 + 3 Shorts -> 3 Dec 9:00
wait_until 202612030905; site
echo "=== schedule done ==="
