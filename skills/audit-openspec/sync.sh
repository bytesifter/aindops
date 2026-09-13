#!/usr/bin/env bash
# 部署 audit-openspec skill 到 opencode 用户级 skills 目录
# 源（本目录）-> ~/.config/opencode/skills/audit-openspec/
# 采用 copy + 同步方式部署；源由 myagents.md 规范体系 git 版本控制。
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.config/opencode/skills/audit-openspec"
mkdir -p "$DEST"
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete --exclude='sync.sh' --exclude='tests' --exclude='*.pyc' --exclude='__pycache__' "$SRC/" "$DEST/"
else
  rm -rf "$DEST"
  cp -r "$SRC" "$DEST"
  rm -f "$DEST/sync.sh"
  rm -rf "$DEST/tests"
  find "$DEST" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
fi
chmod +x "$DEST/lint.py" 2>/dev/null || true
echo "已同步: $SRC -> $DEST"
