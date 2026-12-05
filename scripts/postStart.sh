#!/bin/bash
# Start the Shout Outs background program. preStop.sh stops it again.

: "${FPPDIR:=/opt/fpp}"
. "${FPPDIR}/scripts/common"

PLUGIN=fpp-plugin-ShoutOuts
DATADIR="${MEDIADIR}/plugindata/${PLUGIN}"
PIDFILE="${DATADIR}/daemon.pid"
PLUGIN_LOG="${LOGDIR}/plugin-${PLUGIN}.log"

PID=$(cat "${PIDFILE}" 2>/dev/null)
if [ -n "${PID}" ] && grep -qs shoutouts.py "/proc/${PID}/cmdline"; then
    exit 0  # already running
fi

# Run as the fpp user rather than root when the hook runs as root.
RUNAS=""
mkdir -p "${DATADIR}"
if [ "$(id -u)" = "0" ]; then
    chown "${FPPUSER}:${FPPGROUP}" "${DATADIR}"
    chmod 700 "${DATADIR}"
    RUNAS="runuser -u ${FPPUSER} --"
fi

setsid ${RUNAS} env MEDIADIR="${MEDIADIR}" python3 "${PLUGINDIR}/${PLUGIN}/shoutouts.py" run \
    >> "${PLUGIN_LOG}" 2>&1 < /dev/null &
