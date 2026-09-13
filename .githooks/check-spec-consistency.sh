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

# 5. AGENTS.md 须为层归属单一权威源，且定义触发层
if ! grep -qF '层归属与加载的唯一权威源' "$DIR/AGENTS.md" 2>/dev/null; then
  echo "FAIL: AGENTS.md 缺少「层归属单一权威源」声明" >&2
  fail=1
fi
if ! grep -qF '### 触发层' "$DIR/AGENTS.md" 2>/dev/null; then
  echo "FAIL: AGENTS.md 缺少「触发层」定义" >&2
  fail=1
fi

# 6. 禁止残留「工具层」（应由「触发层」取代）
if grep -rn '工具层' "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md 2>/dev/null; then
  echo "FAIL: 检测到残留「工具层」，应由「触发层」取代" >&2
  fail=1
fi

# 7. 加载表须收敛为指针（project / notebook 指向 AGENTS.md §二）
if ! grep -qF 'AGENTS.md` §二' "$DIR/AGENTS-project.md" 2>/dev/null; then
  echo "FAIL: AGENTS-project.md 加载规则未指向 AGENTS.md §二" >&2
  fail=1
fi
if ! grep -qF 'AGENTS.md` §二' "$DIR/AGENTS-notebook.md" 2>/dev/null; then
  echo "FAIL: AGENTS-notebook.md 加载规则未指向 AGENTS.md §二" >&2
  fail=1
fi

# 8. 禁止中英夹杂的强调英文词（规范正文应为中文）
if grep -rnE '\b(CRITICAL|IMPORTANT|WARNING)\b' "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md 2>/dev/null; then
  echo "FAIL: 检测到中英夹杂的强调英文词（CRITICAL/IMPORTANT/WARNING），应改用中文" >&2
  fail=1
fi

# 9. 章节号连续性：子节号（阿拉伯）须与所属章序号对应（忽略代码块内的 ##）
chap_report=$(awk '
  FNR == 1 { chap = 0; infence = 0 }
  /^```/ { infence = !infence; next }
  infence { next }
  /^## / { chap++; next }
  /^### [0-9]+\./ { n = $2; sub(/\..*/, "", n); if (n != chap) print FILENAME ":" FNR ": 子节号 " n " 与第 " chap " 章不符" }
' "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md 2>/dev/null)
if [ -n "$chap_report" ]; then
  echo "$chap_report" >&2
  echo "FAIL: 检测到章节号不一致" >&2
  fail=1
fi

# 10. 提示：含 heredoc 示例须标注适用平台（非阻断）
if grep -rq "<< 'EOF'" "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md 2>/dev/null; then
  echo "提示: 检测到 heredoc 示例，请确认已标注适用平台（如「Unix shell」）"
fi

# 11. 禁止加粗承担模态（加粗片段含模态词，且不以 [标记] 开头）
#     放行 **[必须] 整句**（模态由方括号承担）；退休 [参考]，不再入检查
bold_modal=$(grep -rnE '\*\*[^*]*(必须|禁止|推荐)[^*]*\*\*' "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md 2>/dev/null \
  | grep -vE '\*\*\[(必须|禁止|推荐)\]')
if [ -n "$bold_modal" ]; then
  echo "$bold_modal" >&2
  echo "FAIL: 检测到加粗承担模态，应改用方括号标记 [必须]/[禁止]/[推荐]" >&2
  fail=1
fi

# 12. 元数据齐全且不重复（每个文件一处「最后更新」+ 一处「版本」）
for f in "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md; do
  [ -f "$f" ] || continue
  u=$(grep -c '\*\*最后更新\*\*' "$f" || true)
  v=$(grep -c '\*\*版本\*\*' "$f" || true)
  if [ "${u:-0}" -ne 1 ] || [ "${v:-0}" -ne 1 ]; then
    echo "FAIL: $(basename "$f") 元数据不合规（最后更新=${u:-0}，版本=${v:-0}）" >&2
    fail=1
  fi
done

# 13. 引用的 AGENTS 文件须存在（引用可达的粗检）
refs=$(grep -hoE '\./AGENTS-[A-Za-z0-9_-]+\.md' "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md 2>/dev/null | sort -u)
for r in $refs; do
  case "$r" in ./AGENTS-x.md) continue ;; esac
  if [ ! -f "$DIR/${r#./}" ]; then
    echo "FAIL: 引用了不存在的文件 $r" >&2
    fail=1
  fi
done

# 14. 禁止散文使用 SHALL/MUST
#     例外: AGENTS-language.md §七 RFC2119 对照表（被翻译对象）
#           反引号包裹的 token 提及（如 §六.3「禁止 `SHALL`/`MUST`」）
shall_hits=$(grep -rnE '\b(SHALL|MUST)\b' "$DIR"/AGENTS.md "$DIR"/AGENTS-*.md 2>/dev/null \
  | grep -v 'AGENTS-language.md' \
  | grep -vE '`(SHALL|MUST)')
if [ -n "$shall_hits" ]; then
  echo "$shall_hits" >&2
  echo "FAIL: 检测到散文中的 SHALL/MUST，应改用中文模态标记 [必须]/[禁止]/[推荐]" >&2
  fail=1
fi

# 15. skills/ 下禁止硬编码具体 AGENTS-*.md 文件名（放行入口 AGENTS.md 与通配 AGENTS-*.md）
#     skill 应经项目根 AGENTS.md 定位规范，不得写死具体规范文件名
skill_hardcodes=$(grep -rnE 'AGENTS-[A-Za-z0-9_-]+\.md' "$DIR/skills" 2>/dev/null \
  | grep -vE 'AGENTS-x\.md')
if [ -n "$skill_hardcodes" ]; then
  echo "$skill_hardcodes" >&2
  echo "FAIL: skills/ 下硬编码了具体 AGENTS-*.md 文件名，应经项目根 AGENTS.md 定位规范" >&2
  fail=1
fi

if [ "$fail" -ne 0 ]; then
  exit 1
fi
echo "OK: 规范自一致性校验通过"
exit 0
