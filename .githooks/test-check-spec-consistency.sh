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
cp "$ROOT"/AGENTS*.md "$TMP1/"
printf '| 归档操作前 | 确认 `openspec/project.md` 目录结构描述与当前代码一致 | 阻止归档 |\n' >> "$TMP1/AGENTS-openspec.md"
assert_fail "检测到 project.md 权威源回归" "$TMP1"
rm -rf "$TMP1"

# Case 3: 移除 config.yaml 模板节标题 -> 不通过
TMP2=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP2/"
sed -i '/^## 三、项目配置要求与模板$/d' "$TMP2/AGENTS-openspec.md"
assert_fail "检测到 config.yaml 模板节缺失" "$TMP2"
rm -rf "$TMP2"

# Case 4: 删除某文件元数据「版本」行 -> 不通过
TMP3=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP3/"
sed -i '/\*\*版本\*\*/d' "$TMP3/AGENTS-java.md"
assert_fail "检测到元数据「版本」缺失" "$TMP3"
rm -rf "$TMP3"

# Case 5: 注入不存在的引用目标 -> 不通过
TMP4=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP4/"
printf '\n见 ./AGENTS-nonexistent.md\n' >> "$TMP4/AGENTS-go.md"
assert_fail "检测到引用不存在的文件" "$TMP4"
rm -rf "$TMP4"

# Case 6: 注入加粗模态从句 -> 不通过
TMP5=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP5/"
printf '\n**禁止使用旧工具**\n' >> "$TMP5/AGENTS-go.md"
assert_fail "检测到加粗承担模态" "$TMP5"
rm -rf "$TMP5"

# Case 7: 加粗整句但以方括号标记开头 -> 通过
TMP6=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP6/"
printf '\n**[禁止] 使用旧工具**\n' >> "$TMP6/AGENTS-go.md"
assert_pass "加粗整句已由方括号承担模态" "$TMP6"
rm -rf "$TMP6"

# Case 8: 注入散文 SHALL -> 不通过
TMP7=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP7/"
printf '\n写作规划 SHALL 包含以下部分。\n' >> "$TMP7/AGENTS-article.md"
assert_fail "检测到散文 SHALL" "$TMP7"
rm -rf "$TMP7"

# Case 9: skills/ 下硬编码具体 AGENTS-*.md 文件名 -> 不通过
TMP8=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP8/"
mkdir -p "$TMP8/skills/foo"
printf '依据见 AGENTS-docs.md 相应条款\n' > "$TMP8/skills/foo/SKILL.md"
assert_fail "检测到 skills/ 硬编码具体 AGENTS 文件名" "$TMP8"
rm -rf "$TMP8"

# Case 10: skills/ 下仅入口 AGENTS.md 与通配 AGENTS-*.md -> 通过
TMP9=$(mktemp -d)
cp "$ROOT"/AGENTS*.md "$TMP9/"
mkdir -p "$TMP9/skills/foo"
printf '先读 AGENTS.md，规范文件为 AGENTS-*.md\n' > "$TMP9/skills/foo/SKILL.md"
assert_pass "skills/ 仅入口与通配不触发" "$TMP9"
rm -rf "$TMP9"

echo "---"
echo "结果: $pass 通过, $fail 失败"
[ "$fail" -eq 0 ] && exit 0 || exit 1
