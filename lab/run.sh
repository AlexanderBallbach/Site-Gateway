#!/bin/bash
# Runs the whole lab in one throwaway network+mount+pid sandbox. Its network
# namespace starts empty and never gets a link to this machine's network.
set -u
LAB=$(cd "$(dirname "$0")" && pwd); mkdir -p "$LAB/logs"
exec 9>"$LAB/logs/lock"; flock -n 9 || { echo "lab already running"; exit 1; }
unshare --net --mount --pid --fork --kill-child --propagation private \
  bash -c 'mount -t tmpfs -o mode=755 sgl /run && mkdir /run/lab && mount --bind "$1" /run/lab && cd / && exec /run/lab/venv/bin/python -u /run/lab/lab.py' \
  site-gateway-lab "$LAB" 9>&- &
P=$!; echo "$P" > "$LAB/logs/sandbox.pid"
trap 'kill -KILL $P 2>/dev/null' INT TERM
wait $P; rc=$?
rm -f "$LAB/logs/sandbox.pid"; exit $rc
