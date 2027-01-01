#!/usr/bin/env bash
# Start PWA preview on assigned PORT (static build + vite preview).
set -euo pipefail
: "${CHECKOUT_ARTIFACTS:?}"
: "${PORT:?}"
: "${LOOP_ROOT:?}"

# shellcheck source=/dev/null
source "${LOOP_ROOT}/scripts/checkout/_lib.sh"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

: >"${CHECKOUT_ARTIFACTS}/pids.txt"

if [[ ! -d pwa/node_modules ]]; then
  npm --prefix pwa ci
fi

if [[ ! -f dist/index.html ]]; then
  npm run build
fi

LOG="${CHECKOUT_ARTIFACTS}/preview.log"
setsid npm --prefix pwa run preview -- --host 127.0.0.1 --port "$PORT" >>"$LOG" 2>&1 &
echo $! >>"${CHECKOUT_ARTIFACTS}/pids.txt"

wait_for_port "$PORT" 30