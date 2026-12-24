#!/bin/bash
# Stops this lab only. Killing the sandbox makes the kernel remove its
# processes, namespaces, links and firewall rules. Files are kept.
LAB=$(cd "$(dirname "$0")" && pwd); F="$LAB/logs/sandbox.pid"
P=$(cat "$F" 2>/dev/null)
if [[ $P =~ ^[0-9]+$ ]] && tr '\0' ' ' < "/proc/$P/cmdline" 2>/dev/null | grep -q '^unshare .*site-gateway-lab'; then
  kill -KILL "$P"; sleep 1; echo "stopped sandbox $P"
else echo "lab not running"; fi
rm -f "$F"
if pgrep -f '/run/lab/' >/dev/null; then echo "WARNING: lab processes remain"; pgrep -af '/run/lab/'; exit 1; fi
echo "no lab processes left"
