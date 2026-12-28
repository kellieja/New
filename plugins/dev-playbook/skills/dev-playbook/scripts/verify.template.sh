#!/usr/bin/env bash
# One command that says whether this repo is healthy. Replace the example commands.
set -euo pipefail
cd "$(dirname "$0")/.."

STEP="startup"
SERVER_PID=""
finish() {
  code=$?
  [ -z "$SERVER_PID" ] || kill "$SERVER_PID" 2>/dev/null || true
  if [ "$code" -eq 0 ]; then echo "VERIFY: PASS"; else echo "VERIFY: FAIL at: $STEP (exit $code)" >&2; fi
}
trap finish EXIT
step() { STEP="$1"; shift; echo "==> $STEP"; "$@"; }

step "types" npm run typecheck
step "lint"  npm run lint
step "tests" npm test
step "build" npm run build

# Delete from here down if the project does not serve HTTP.
PORT="${PORT:-4173}"
STEP="smoke test"
echo "==> $STEP"
if curl -s -o /dev/null "http://127.0.0.1:$PORT/"; then
  echo "port $PORT is already in use" >&2
  exit 1
fi
# Start the server directly, not through "npm run", so it can be stopped cleanly.
node server.js &
SERVER_PID=$!
curl -fsS -o /dev/null --retry 20 --retry-delay 1 --retry-connrefused "http://127.0.0.1:$PORT/"
