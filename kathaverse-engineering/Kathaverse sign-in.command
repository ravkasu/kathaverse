#!/bin/zsh
# Double-click to renew the YouTube sign-in and save it on GitHub. Nothing to type.
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
clear
.venv/bin/python -m pipeline.upload.renew --channel kathaverse --github ravkasu/kathaverse
echo
read -k 1 "?Press any key to close. "
