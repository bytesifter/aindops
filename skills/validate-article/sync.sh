#!/usr/bin/env bash
# 部署 validate-article skill 到 opencode 用户级 skills 目录
# 源（本目录）-> ~/.config/opencode/skills/validate-article/
# 因无法确认 opencode 是否穿过 symlink 加载 skill（见 change 1.1/1.2 结论），
# 采用 copy + 同步方式部署，源仍由 myagents.md 规范体系 git 版本控制。
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.config/opencode/skills/validate-article"
mkdir -p "$DEST"
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete --exclude='sync.sh' --exclude='*.pyc' --exclude='__pycache__' "$SRC/" "$DEST/"
else
  rm -rf "$DEST"
  cp -r "$SRC" "$DEST"
  rm -f "$DEST/sync.sh"
fi
chmod +x "$DEST/lint.py" 2>/dev/null || true
echo "已同步: $SRC -> $DEST"
