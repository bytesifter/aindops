#!/usr/bin/env bash
# 部署 audit-implementation skill 到 opencode 用户级 skills 目录
# 源（本目录）-> ~/.config/opencode/skills/audit-implementation/
# 采用 copy + 同步方式部署，源由 myagents.md 规范体系 git 版本控制。
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.config/opencode/skills/audit-implementation"
mkdir -p "$DEST"
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete --exclude='sync.sh' --exclude='*.pyc' --exclude='__pycache__' "$SRC/" "$DEST/"
else
  rm -rf "$DEST"
  cp -r "$SRC" "$DEST"
  rm -f "$DEST/sync.sh"
fi
echo "已同步: $SRC -> $DEST"
