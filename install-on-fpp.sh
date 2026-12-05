#!/bin/bash
# Copy this folder to an FPP player and (re)install the Shout Outs plugin there.
# Usage: ./install-on-fpp.sh [player address, default fpp.local]
# Asks for the player's "fpp" password (the default is "falcon").
#
# On the player, the new pages are checked with its own PHP before the plugin
# is restarted. If one has an error, the version from before is put back and
# nothing else is touched.
set -euo pipefail

HOST="${1:-fpp.local}"
cd "$(dirname "$0")"

# What runs on the player. (No apostrophes in here: it is one quoted string.)
REMOTE='D="${SHOUTOUTS_DEST:-/home/fpp/media/plugins/fpp-plugin-ShoutOuts}"
mkdir -p "$D" || exit 1
OLD=$(mktemp) || exit 1
tar -czf "$OLD" -C "$D" . 2>/dev/null
back() {
    tar -xzf "$OLD" -C "$D" 2>/dev/null
    rm -f "$OLD"
    exit 1
}
if ! tar -xzf - -C "$D"; then
    echo "NOT INSTALLED: the files did not arrive whole. The version from before was put back."
    back
fi
if command -v php >/dev/null 2>&1; then
    for F in "$D"/*.php "$D"/menu.inc; do
        [ -f "$F" ] || continue
        if ! CHECK=$(php -l "$F" 2>&1); then
            echo "NOT INSTALLED: $(basename "$F") has an error. The version from before was put back."
            echo "$CHECK" | head -3
            back
        fi
    done
fi
rm -f "$OLD"
bash "$D/scripts/fpp_install.sh" && echo "Shout Outs installed."'

COPYFILE_DISABLE=1 tar --no-xattrs --exclude .git --exclude .DS_Store --exclude dist \
    --exclude install-on-fpp.sh --exclude make-update.sh --exclude tests --exclude README.md -czf - . |
    ssh "fpp@${HOST}" "$REMOTE"
