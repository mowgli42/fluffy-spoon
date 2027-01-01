#!/usr/bin/env bash
set -euo pipefail
: "${PORT:?}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

html="$(curl -fsS "http://127.0.0.1:${PORT}/")"
grep -q 'Fluffy Spoon' <<<"$html"

curl -fsS "http://127.0.0.1:${PORT}/manifest.webmanifest" | grep -q 'Fluffy Spoon'

curl -fsS -r 0-8191 "http://127.0.0.1:${PORT}/classic/recipe-box.html" | grep -qi 'recipe'

curl -fsS -r 0-511 "http://127.0.0.1:${PORT}/data/seed.json" | grep -q '"recipes"'

npm --prefix pwa run check