#!/usr/bin/env bash
# 部署 validate-article skill 到 opencode 用户级 skills 目录
# 源（本目录）-> ~/.config/opencode/skills/validate-article/
# 采用 copy + 同步方式部署；源由 myagents.md 规范体系 git 版本控制。
# 共享缓存模块从 skills/_shared/skill_cache.py 拷入部署目录为 cache.py；
# 规则集缓存目录在 skill 目录之外（不随部署同步，避免被 rsync --delete 清除）。
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.config/opencode/skills/validate-article"
SHARED="$SRC/../_shared/skill_cache.py"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/opencode/skill-cache/validate-article"
mkdir -p "$DEST" "$CACHE"
if [ ! -f "$SHARED" ]; then
  echo "缺少共享缓存模块: $SHARED" >&2
  exit 1
fi
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete --exclude='sync.sh' --exclude='tests' --exclude='*.pyc' --exclude='__pycache__' "$SRC/" "$DEST/"
else
  rm -rf "$DEST"
  cp -r "$SRC" "$DEST"
  rm -f "$DEST/sync.sh"
  rm -rf "$DEST/tests"
  find "$DEST" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
fi
cp "$SHARED" "$DEST/cache.py"
chmod +x "$DEST/engine.py" "$DEST/cache.py" 2>/dev/null || true
echo "已同步: $SRC -> $DEST"
echo "共享模块: $SHARED -> $DEST/cache.py"
echo "缓存目录: $CACHE"
