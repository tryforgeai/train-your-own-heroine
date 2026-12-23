#!/bin/bash
# sentinel.sh — periodic progress heartbeat + wired-memory watchdog.
# On Apple Silicon, training processes can die silently (no traceback, signal-level
# kill). A watchdog that reports every interval converts silent death into a signal.
#
# Usage:  bash sentinel.sh &          (kill with: pkill -f sentinel.sh)
# Configure NOTIFY_CMD to anything that can message you (telegram CLI, osascript, ...).

### CONFIG ###
LOG="runs/YOUR_CHARACTER/train.log"          # training stdout+stderr
INTERVAL=900                                  # seconds between heartbeats
WIRED_LIMIT_GB=15                             # > this = restart the machine
NOTIFY_CMD="cat"                              # e.g. pipe to a telegram/mail notifier
### END CONFIG ###

while true; do
  sleep "$INTERVAL"
  STEP=$(tr '\r' '\n' < "$LOG" 2>/dev/null | grep -E '^steps:' | tail -1)
  ALIVE=$(pgrep -fc sdxl_train_network || true)
  WIRED_GB=$(vm_stat | awk '/wired/ {print int($6) * 16384 / 1073741824}')
  if [ "${ALIVE:-0}" = "0" ]; then
    MSG="TRAINING DEAD @ $(date '+%H:%M') | last: $STEP | wired ${WIRED_GB}GB"
  elif [ "$(echo "$WIRED_GB > $WIRED_LIMIT_GB" | bc 2>/dev/null)" = "1" ]; then
    MSG="MEMORY WARNING @ $(date '+%H:%M') | wired ${WIRED_GB}GB > ${WIRED_LIMIT_GB}GB | $STEP"
  else
    MSG="heartbeat @ $(date '+%H:%M') | $STEP | wired ${WIRED_GB}GB"
  fi
  echo "$MSG" | $NOTIFY_CMD
done
