#!/bin/bash
# Shout Outs install (also run on update and "Reinstall All Plugins").
# Restarts the background program so a new version takes effect without
# waiting for the next FPP restart. Nothing else on the player is changed.

: "${FPPDIR:=/opt/fpp}"
. "${FPPDIR}/scripts/common"

PLUGIN="${PLUGINDIR}/fpp-plugin-ShoutOuts"
DATA="${MEDIADIR}/plugindata/fpp-plugin-ShoutOuts"
mkdir -p "${DATA}/clips"
if [ "$(id -u)" = "0" ]; then
    chown -R "${FPPUSER}:${FPPGROUP}" "${DATA}"
fi
chmod 700 "${DATA}"

/bin/bash "${PLUGIN}/scripts/preStop.sh"
/bin/bash "${PLUGIN}/scripts/postStart.sh"
exit 0
