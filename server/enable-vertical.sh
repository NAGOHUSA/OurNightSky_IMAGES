#!/bin/bash
# Turn on the vertical YouTube stream manager. Run on the Oracle server:
#   sudo bash /home/ubuntu/ons-live/server/enable-vertical.sh
# Until this file exists, ons-live.py ignores the vertical stream completely.
set -euo pipefail
if [ "$(id -u)" != 0 ]; then
  echo "Run with sudo."
  exit 1
fi
mkdir -p /etc/ons
touch /etc/ons/vertical.enable
chmod 644 /etc/ons/vertical.enable
echo "Vertical broadcasts are enabled. Within a minute ons-live.py will create the"
echo "second live stream if needed and write the ingest key."
echo "If /etc/ons is not writable by the ubuntu user, the key lands in"
echo "/home/ubuntu/.ons-vertical-stream (mode 600). Then run:"
echo "  sudo install -m 600 -o root -g root /home/ubuntu/.ons-vertical-stream /etc/ons/vertical-stream.env"
echo "  sudo shred -u /home/ubuntu/.ons-vertical-stream"
echo "Then on the Mac: bash vertical/copy-key.sh"
echo "To turn it off: sudo rm /etc/ons/vertical.enable"
