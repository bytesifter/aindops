#!/bin/bash
# 门 11 回传验收脚本（在目标机执行）：输出 runs/ 全部文件的 <hash> <相对路径>
cd ~/.andops/worktrees/andops/feature/converge-fingerprint-exclude-face
R="dev-notes/feature/2026.11.23-converge-fingerprint-exclude-face/test-reports/runs"
cd "$R" || exit 1
find . -type f | sort | while read -r f; do
  h=$(git hash-object "$f")
  printf '%s %s\n' "$h" "${f#./}"
done
