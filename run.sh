#!/usr/bin/env bash
# OneAI — reproduce the whole pipeline from this repo.
#
#   ./run.sh                      # rank the bundled fixture inbox
#   ./run.sh fixtures/items.json  # rank your own items file
#   ./run.sh fixtures/items.json --no-tests
#
# Output: oneai-dashboard.html (open it) and brief.md (read it).
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
ITEMS="${1:-fixtures/demo_items.json}"
RUN_TESTS="${2:-}"

echo "==> OneAI"
echo "    items:    $ITEMS"
echo "    personas: profiles/profile.example.json profiles/profile.premed.json profiles/profile.founder.json"

if [ "$RUN_TESTS" != "--no-tests" ]; then
  echo "-> engine tests"
  ( cd engine && "$PY" tests_oneai.py ) | tail -2
fi

echo "-> ranking"
"$PY" engine/oneai_rank.py \
  --items "$ITEMS" \
  --profile profiles/profile.example.json \
  --format md --out brief.md
echo "   brief.md written"

echo "-> dashboard"
"$PY" dashboard/build_dashboard.py \
  --items "$ITEMS" \
  --profiles profiles/profile.example.json profiles/profile.premed.json profiles/profile.founder.json \
  --template dashboard/template.html \
  --css dashboard/styles.css \
  --out oneai-dashboard.html | tail -4

echo
echo "Done. Open oneai-dashboard.html — press j/k to move, 1-6 for tabs, / to search."
