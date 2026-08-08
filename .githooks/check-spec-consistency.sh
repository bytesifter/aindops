#!/usr/bin/env bash
# 规范自一致性校验
# 确保 AGENTS-*.md 不再以 openspec/project.md 为目录结构权威源，
# 且 openspec/config.yaml 模板节存在。
# 用法: check-spec-consistency.sh [目标目录]   # 默认当前目录
set -uo pipefail
DIR="${1:-.}"
fail=0

# 1. 禁止任何 AGENTS-*.md 将 openspec/project.md 作为目录结构权威源
#    特征：同一行同时出现 openspec/project.md 与 目录结构描述（归档一致性表述）
if grep -rnE 'openspec/project\.md.*目录结构描述|目录结构描述.*openspec/project\.md' "$DIR"/AGENTS-*.md 2>/dev/null; then
  echo "FAIL: 检测到 openspec/project.md 被作为目录结构权威源" >&2
  fail=1
fi

# 2. AGENTS-openspec.md 必须含 config.yaml 模板节
if ! grep -qF '项目配置要求与模板' "$DIR/AGENTS-openspec.md" 2>/dev/null; then
  echo "FAIL: AGENTS-openspec.md 缺少 config.yaml 模板节（项目配置要求与模板）" >&2
  fail=1
fi

# 3. AGENTS-openspec.md archive 检查须引用 config.yaml 的 context 作为目录结构权威源
if ! grep -qF 'openspec/config.yaml` 的 `context` 目录结构描述与当前代码一致' "$DIR/AGENTS-openspec.md" 2>/dev/null; then
  echo "FAIL: AGENTS-openspec.md archive 检查未引用 config.yaml context 目录结构" >&2
  fail=1
fi

# 4. AGENTS-project.md §6.2 须引用 config.yaml context 目录结构
if ! grep -qF 'openspec/config.yaml` 的 `context` 目录结构描述与当前代码一致' "$DIR/AGENTS-project.md" 2>/dev/null; then
  echo "FAIL: AGENTS-project.md §6.2 未引用 config.yaml context 目录结构" >&2
  fail=1
fi

if [ "$fail" -ne 0 ]; then
  exit 1
fi
echo "OK: 规范自一致性校验通过"
exit 0
