#!/usr/bin/env bash
# 사용: bash mypatches/apply.sh [--push]
# upstream 최신 위에 mypatches 의 패치+overlay 를 다시 쌓는다. 실패하면 백업 브랜치로 복구 가능.
set -euo pipefail
cd "$(dirname "$0")/.."
BR=${BR:-carrot-wip}; UP=upstream/carrot-wip
git diff --quiet && git diff --cached --quiet || { echo "작업 트리에 미커밋 변경 있음"; exit 1; }
TMP=$(mktemp -d); cp -r mypatches "$TMP/"; trap 'rm -rf "$TMP"' EXIT   # reset 후에도 패치가 남도록 복사
git fetch upstream --tags
BK=backup/pre-sync-$(date +%Y%m%d-%H%M%S); git branch "$BK" HEAD; echo "백업: $BK"
git checkout -q -B "$BR" "$UP"
for p in "$TMP"/mypatches/0*.patch; do
  git apply --3way "$p" || { echo "충돌: $(basename "$p") — 해결 후 git add, 이후 수동 커밋. 되돌리기: git checkout -B $BR $BK"; exit 1; }
  git add -u
  git commit -q -m "fork: $(basename "$p" .patch)"
done
cp "$TMP"/mypatches/overlay/* . && git add README.md
git rm -rq --cached mypatches 2>/dev/null || true; rm -rf mypatches; cp -r "$TMP/mypatches" mypatches; git add mypatches
git commit -q -m "fork: overlay README + mypatches"
echo "완료: $(git rev-parse --short HEAD) (upstream $(git rev-parse --short $UP) 위)"
[ "${1:-}" = "--push" ] && git push --force-with-lease origin "$BR"
