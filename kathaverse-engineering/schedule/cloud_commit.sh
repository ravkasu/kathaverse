#!/bin/sh
# Commit <path> to main from the GitHub job and push it: cloud_commit.sh "<message>" <path>
set -e
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A -- "$2"
git diff --cached --quiet && { echo "Nothing to save"; exit 0; }
git commit -q -m "$1"
for wait in 5 15 30 0; do
  git push -q origin HEAD:main && exit 0
  sleep "$wait"
  git pull -q --rebase origin main
done
echo "Could not push the records"; exit 1
