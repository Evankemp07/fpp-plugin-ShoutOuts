#!/bin/bash
# Make dist/ShoutOuts-update.sh: the whole plugin in one file, for updating a
# player you can't reach with ssh (for example when you're away from home).
# Anyone on the player's network installs it from FPP's own pages, with no
# terminal: Content Setup > File Manager > upload the file, then on the
# Scripts tab select it and press Run Script.
# Also makes dist/ShoutOuts-undo-update.sh, which puts the previous version back.
# Usage: ./make-update.sh
set -euo pipefail

cd "$(dirname "$0")"
mkdir -p dist
OUT=dist/ShoutOuts-update.sh
UNDO=dist/ShoutOuts-undo-update.sh
STAMP=$(date +"%Y-%m-%d %H:%M")

cat > "$OUT" <<'UPDATE'
#!/bin/bash
# Shout Outs update, made __STAMP__.
# Run it from FPP: Content Setup > File Manager > Scripts tab, select this
# file, Run Script. It checks the new files first, then swaps them in and
# restarts the plugin. Your settings, ElevenLabs key and shout-outs are not touched.
# The previous version is kept, and ShoutOuts-undo-update.sh puts it back.

: "${FPPDIR:=/opt/fpp}"
. "${FPPDIR}/scripts/common"

PLUGIN=fpp-plugin-ShoutOuts
DEST="${PLUGINDIR}/${PLUGIN}"
BACKUP="${MEDIADIR}/plugindata/${PLUGIN}-previous.tgz"
NEW=$(mktemp -d "${MEDIADIR}/tmp/shoutouts-update.XXXXXX" 2>/dev/null || mktemp -d)

fail() {
    echo
    echo "NOT INSTALLED: $1"
    echo "Nothing was changed. Shout Outs is still running the version it had."
    rm -rf "$NEW"
    exit 1
}

echo "Shout Outs update, made __STAMP__"
echo

# The plugin's files are packed into the end of this file.
sed '1,/^__PAYLOAD__$/d' "${BASH_SOURCE[0]}" | tr -d '\r' | base64 -d 2>/dev/null | tar -xzf - -C "$NEW" 2>/dev/null \
    || fail "the update file is damaged. It may not have uploaded completely; upload it again."
[ -f "$NEW/shoutouts.py" ] && [ -f "$NEW/api.php" ] && [ -f "$NEW/scripts/fpp_install.sh" ] \
    || fail "the update file is incomplete."

# Check the new files on this player before touching the installed ones.
echo "Checking the new files..."
CHECK=$(python3 -c 'import ast, sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$NEW/shoutouts.py" 2>&1) \
    || fail "the new background program has an error: $(echo "$CHECK" | tail -1)"
if command -v php >/dev/null 2>&1; then
    for FILE in "$NEW"/*.php "$NEW"/*.inc; do
        [ -f "$FILE" ] || continue
        CHECK=$(php -l "$FILE" 2>&1) || fail "$(basename "$FILE") has an error: $(echo "$CHECK" | head -2 | tr '\n' ' ')"
    done
fi

# Keep the version that's installed now, so it can be put back.
if [ -f "$DEST/shoutouts.py" ]; then
    mkdir -p "$(dirname "$BACKUP")"
    tar -czf "$BACKUP" -C "$DEST" . 2>/dev/null && echo "Kept the previous version."
fi

echo "Installing..."
mkdir -p "$DEST"
if ! cp -R "$NEW"/. "$DEST"/; then
    [ -f "$BACKUP" ] && tar -xzf "$BACKUP" -C "$DEST" 2>/dev/null
    fail "the new files couldn't be copied (is the disk full?). The previous version was put back."
fi
rm -rf "$NEW"
if [ "$(id -u)" = "0" ]; then
    # FPP runs scripts as root; the plugin's files belong to FPP's own user.
    chown -R "${FPPUSER}:${FPPGROUP}" "$DEST"
    [ -f "$BACKUP" ] && chown "${FPPUSER}:${FPPGROUP}" "$BACKUP"
fi

# Restart the plugin's background program on the new version.
/bin/bash "$DEST/scripts/fpp_install.sh"
RUNNING=""
for _ in 1 2 3 4 5 6 7 8 9 10; do
    PID=$(cat "${MEDIADIR}/plugindata/${PLUGIN}/daemon.pid" 2>/dev/null)
    if [ -n "$PID" ] && grep -qs shoutouts.py "/proc/${PID}/cmdline"; then
        RUNNING=yes
        break
    fi
    sleep 0.5
done

echo
if [ -n "$RUNNING" ]; then
    echo "DONE: Shout Outs is updated and running."
else
    echo "DONE: Shout Outs is updated, but its background program hasn't started."
    echo "Restart FPPD (the button at the bottom of FPP's pages) to start it."
fi
echo "Reload the plugin page to see the new version."
exit 0
__PAYLOAD__
UPDATE

# The stamp, then the plugin itself (the same files install-on-fpp.sh copies).
sed -i.bak "s/__STAMP__/${STAMP}/g" "$OUT" && rm -f "$OUT.bak"
COPYFILE_DISABLE=1 tar --no-xattrs --exclude .git --exclude .DS_Store --exclude dist \
    --exclude install-on-fpp.sh --exclude make-update.sh --exclude tests --exclude README.md -czf - . | base64 | fold -w 76 >> "$OUT"

cat > "$UNDO" <<'UNDO'
#!/bin/bash
# Puts back the version of Shout Outs from before the last update.
# Run it from FPP: Content Setup > File Manager > Scripts tab, select this
# file, Run Script.

: "${FPPDIR:=/opt/fpp}"
. "${FPPDIR}/scripts/common"

PLUGIN=fpp-plugin-ShoutOuts
DEST="${PLUGINDIR}/${PLUGIN}"
BACKUP="${MEDIADIR}/plugindata/${PLUGIN}-previous.tgz"

if [ ! -f "$BACKUP" ]; then
    echo "NOT CHANGED: there's no previous version saved on this player."
    exit 1
fi
if ! tar -xzf "$BACKUP" -C "$DEST"; then
    echo "NOT FINISHED: the previous version couldn't be unpacked."
    exit 1
fi
if [ "$(id -u)" = "0" ]; then
    chown -R "${FPPUSER}:${FPPGROUP}" "$DEST"
fi
/bin/bash "$DEST/scripts/fpp_install.sh"
echo "DONE: Shout Outs is back on the version from before the update."
echo "Reload the plugin page."
exit 0
UNDO

chmod +x "$OUT" "$UNDO"
echo "Made $OUT ($(wc -c < "$OUT" | tr -d ' ') bytes) and $UNDO"
