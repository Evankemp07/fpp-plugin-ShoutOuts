#!/bin/bash
# Stop the Shout Outs background program started by postStart.sh.

: "${FPPDIR:=/opt/fpp}"
. "${FPPDIR}/scripts/common"

PIDFILE="${MEDIADIR}/plugindata/fpp-plugin-ShoutOuts/daemon.pid"

PID=$(cat "${PIDFILE}" 2>/dev/null)
if [ -n "${PID}" ] && grep -qs shoutouts.py "/proc/${PID}/cmdline"; then
    kill "${PID}"
    for _ in $(seq 30); do
        [ -d "/proc/${PID}" ] || break
        sleep 0.1
    done
fi
rm -f "${PIDFILE}"
