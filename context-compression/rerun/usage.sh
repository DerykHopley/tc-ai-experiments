#!/usr/bin/env bash
# Read the account's 5-hour and weekly usage, stamp it, and append it to usage-log.txt here.
# Usage: rerun/usage.sh "<label>"   e.g. "condense before round 1"
# CLAUDE_CONFIG_DIR picks the account (defaults to Claude Code's own default).
set -euo pipefail
label=${1:?give a label, e.g. "safeagents before"}
out=$(cd "$(mktemp -d)" && timeout 60 claude -p "/usage" 2>&1)
line="$(date +%Y-%m-%dT%H:%M:%S) $label | $(grep -E '^Current (session|week \(all)' <<<"$out" | sed 's/ · resets.*//' | tr '\n' '|')"
echo "$line" | tee -a "$(dirname "$0")/usage-log.txt"
