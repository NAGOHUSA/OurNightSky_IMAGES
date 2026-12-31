#!/bin/bash
# Copy the vertical YouTube ingest key from the stream server into the Mac Keychain.
# Never prints the key. Uses the same SSH key as the sky camera relay.
#   bash vertical/copy-key.sh
set -euo pipefail
DIR="${ONS_STREAM_DIR:-$HOME/Movies/OurNightSkyStream}"
SC="$DIR/skycam"
SERVER=${ONS_SERVER:-ubuntu@129.80.80.194}
KEY=
[ -f "$SC/skycam.conf" ] && KEY=$(. "$SC/skycam.conf"; printf %s "${KEY:-}")
if [ -z "$KEY" ]; then
  for k in "$HOME/Downloads/ssh-key-2026-12-14.key" "$DIR"/*.key "$DIR"/seestar/*.key; do
    [ -f "$k" ] && KEY=$k && break
  done
fi
SSH=(ssh -o BatchMode=yes -o ConnectTimeout=15 ${KEY:+-i "$KEY"} "$SERVER")
# Root-only file on the server. ubuntu reads it with sudo. The key never hits the terminal.
if ! "${SSH[@]}" 'sudo -n test -r /etc/ons/vertical-stream.env || test -r /home/ubuntu/.ons-vertical-stream'; then
  echo "The server does not have a vertical stream key yet. Enable vertical on the server first, then wait a minute."
  exit 1
fi
# Take everything after the first '='. Do not use a fixed character offset: that dropped the first key character.
KEYVAL=$("${SSH[@]}" 'if sudo -n test -r /etc/ons/vertical-stream.env; then sudo -n cat /etc/ons/vertical-stream.env; else cat /home/ubuntu/.ons-vertical-stream; fi' \
  | python3 -c '
import sys
for raw in sys.stdin:
    line = raw.rstrip("\r\n")
    if line.startswith("YT_VERTICAL_KEY="):
        sys.stdout.write(line.split("=", 1)[1])
        break
')
if [ -z "$KEYVAL" ]; then
  echo "Could not read the vertical stream key from the server."
  exit 1
fi
security add-generic-password -U -a youtube -s ons-vertical -w "$KEYVAL" >/dev/null
unset KEYVAL
echo "Saved the vertical stream key in the Mac Keychain (service ons-vertical)."
