#!/bin/bash
# Shout Outs uninstall: stop the background program and delete everything it
# made: the saved ElevenLabs key, shout-outs, settings, the "Shout Outs"
# playlist and any of its files left in the music and sequences folders.
# Safe to run more than once.

: "${FPPDIR:=/opt/fpp}"
. "${FPPDIR}/scripts/common"

/bin/bash "${PLUGINDIR}/fpp-plugin-ShoutOuts/scripts/preStop.sh"
rm -rf "${MEDIADIR}/plugindata/fpp-plugin-ShoutOuts"
rm -f "${MEDIADIR}/config/plugin.fpp-plugin-ShoutOuts.json" \
      "${MEDIADIR}/playlists/Shout Outs.json" \
      "${MEDIADIR}"/music/ShoutOut-*.wav \
      "${MEDIADIR}"/sequences/ShoutOut-*.fseq
exit 0
