#!/bin/bash
# Pulls the latest stream page from GitHub every 2 minutes (ons-sync.timer).
# The page reloads itself when version.js changes, so no stream restart is needed.
set -euo pipefail
cd /home/ubuntu/ons-live
git fetch -q --depth 1 origin live-stream
if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/live-stream)" ]; then
  git reset -q --hard origin/live-stream
  echo "updated to $(git log -1 --format='%h %s')"
  # Server files changed? Install them and restart the stream at the next boundary.
  if ! cmp -s server/run-stream.sh /usr/local/bin/ons-run-stream; then
    sudo install -m 755 server/run-stream.sh /usr/local/bin/ons-run-stream
    echo "run-stream.sh updated; restarting stream"; sudo systemctl restart ons-stream
  fi
fi
