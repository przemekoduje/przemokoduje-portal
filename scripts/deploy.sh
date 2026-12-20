#!/usr/bin/env bash
# ==============================================================================
# przemokoduje-portal/scripts/deploy.sh
# Centralne składanie i wdrożenie hostingu domeny głównej przemokoduje.com
# (Portal Hub + Speakling + KeepGoals + opcjonalnie Autopilot).
#
# Aktywny projekt Firebase Hosting dla przemokoduje.com: speakling-live-temp
# (Display Name w konsoli: przemokoduje-portal)
#
# Użycie:
#   ./scripts/deploy.sh           # składa dist/ i wdraża na Firebase Hosting
#   ./scripts/deploy.sh --dry-run # tylko składa i weryfikuje dist/ bez publikacji
# ==============================================================================

set -euo pipefail

PORTAL_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PORTAL_ROOT"

HOSTING_PROJECT="${FIREBASE_PROJECT:-speakling-live-temp}"
DRY_RUN=false
if [ "${1:-}" = "--dry-run" ]; then
  DRY_RUN=true
fi

echo "=================================================================="
echo "🌐 Centralny Deploy Portalu i Hostingu przemokoduje.com"
echo "   Katalog nadrzędny: $PORTAL_ROOT"
echo "   Projekt Hosting:   $HOSTING_PROJECT"
echo "=================================================================="

python3 scripts/assemble-and-verify.py

if [ "$DRY_RUN" = true ]; then
  echo "✅ Tryb --dry-run zakończony powodzeniem (dist/ zweryfikowane, bez publikacji)."
  exit 0
fi

if command -v firebase >/dev/null 2>&1; then
  FIREBASE_CMD=(firebase)
else
  FIREBASE_CMD=(npx firebase-tools)
fi

echo ""
echo "🚀 Publikacja na Firebase Hosting ($HOSTING_PROJECT → przemokoduje.com)..."
"${FIREBASE_CMD[@]}" deploy --only hosting --project "$HOSTING_PROJECT"

echo "=================================================================="
echo "✅ Wdrożenie przemokoduje.com zakończone sukcesem!"
echo "   🌐 Portal Hub:  https://przemokoduje.com"
echo "   🗣️  Speakling:   https://przemokoduje.com/speakling"
echo "   🎯 KeepGoals:   https://przemokoduje.com/keepgoals"
echo "   🏢 AgentOS:     https://agent.przemokoduje.com"
echo "=================================================================="
