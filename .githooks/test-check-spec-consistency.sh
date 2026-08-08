#!/usr/bin/env bash
# 测试：规范自一致性校验脚本 (.githooks/check-spec-consistency.sh)
# 用法: bash .githooks/test-check-spec-consistency.sh
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCRIPT="$ROOT/.githooks/check-spec-consistency.sh"
pass=0; fail=0

assert_pass() { # name dir  期望脚本退出 0
  if "$SCRIPT" "$2" >/dev/null 2>&1; then echo "PASS: $1"; pass=$((pass+1)); else echo "FAIL: $1 (应通过却未通过)"; fail=$((fail+1)); fi
}
assert_fail() { # name dir  期望脚本退出非 0
  if "$SCRIPT" "$2" >/dev/null 2>&1; then echo "FAIL: $1 (应不通过却通过)"; fail=$((fail+1)); else echo "PASS: $1"; pass=$((pass+1)); fi
}

# Case 1: 当前真实规范 -> 通过
assert_pass "当前规范通过校验" "$ROOT"

# Case 2: 注入 project.md 权威源回归行 -> 不通过
TMP1=$(mktemp -d)
cp "$ROOT"/AGENTS-*.md "$TMP1/"
printf '| 归档操作前 | 确认 `openspec/project.md` 目录结构描述与当前代码一致 | 阻止归档 |\n' >> "$TMP1/AGENTS-openspec.md"
assert_fail "检测到 project.md 权威源回归" "$TMP1"
rm -rf "$TMP1"

# Case 3: 移除 config.yaml 模板节标题 -> 不通过
TMP2=$(mktemp -d)
cp "$ROOT"/AGENTS-*.md "$TMP2/"
sed -i '/^## 三、项目配置要求与模板$/d' "$TMP2/AGENTS-openspec.md"
assert_fail "检测到 config.yaml 模板节缺失" "$TMP2"
rm -rf "$TMP2"

echo "---"
echo "结果: $pass 通过, $fail 失败"
[ "$fail" -eq 0 ] && exit 0 || exit 1
