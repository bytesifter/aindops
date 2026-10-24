# Tasks

## 1. 存量文本修正（先清存量，守卫后上）

- [x] 1.1 五处边界/调用方义务改写：`and-feature-discard` / `and-env-tidy` / `and-env-ready` / `and-machine-manage` 的 references 边界节（4 处「本文件 SHALL NOT…」）与 `_shared/references/gate-contract.md` 调用方义务（1 处）改等义方括号模态；验证：`grep -rn "SHALL" skills/` 该 5 处不再命中
- [x] 1.2 实质规则改写：`and-feature-qualify/references/verify-standards.md` 中「SHALL 作为 G3 输入」→「[必须] 作为 G3 输入」，语义不变；验证：同上 grep 该行不再命中，且上下文读法不变
- [x] 1.3 字面提及改写：`and-norm-audit/references/audit-dimensions.md` 维度表中「SHALL·MUST」提及 → 「模态词检查」；验证：同上 grep skills/ 全域 SHALL 归零
- [x] 1.4 扩域存量（2026-10-24 决策）：`_shared/worktree_gate.py`（4 处）/ `worktree_merge_check.py` / `worktree_ops_gate.py` docstring SHALL 改等义方括号模态；验证：`git grep -n "SHALL" -- skills/ "*.py"` 在非 tests 的 `.py` 上归零

## 2. 契约式 spec 对齐行

- [x] 2.1 `openspec/specs/and-feature-qualify/spec.md` Purpose 段末加「对齐版本: 0.4.5」（v = apply 时该 SKILL.md frontmatter 实际 version）；验证：行存在且字符串等值于 `skills/and-feature-qualify/SKILL.md` 的 version
- [x] 2.2 `and-feature-admit`（0.4.5）与 `and-machine-manage`（0.6.0）两份 spec 同法各加一行；验证：同上比对两份 SKILL.md version

## 3. 规范增补

- [x] 3.1 `norms/AGENTS-skill.md` §四 增补模态统一条：skill 产物模态只用 `[必须]/[禁止]/[推荐]`、[禁止] `SHALL`/`MUST`（反引号 token 写法，与根 AGENTS.md §六.3 同款），守卫为 `check_skill_contracts.py` I4；验证：`python skills/_shared/tests/check_norms.py .` 通过（0 error）
- [x] 3.2 同文件 §五 增补对齐版本条：行为正文变更 [必须] 提升 SKILL.md version 并同步受影响契约式 spec 的对齐行，守卫为 I5；验证：文件含该条
- [x] 3.3 更新该文件元数据（最后更新 2026-10-24 / 版本 2.6）；验证：`python skills/_shared/tests/check_norms.py .` 通过

## 4. 守卫实现（I4 / I5）

- [x] 4.1 `check_skill_contracts.py` 加 I4：`\b(SHALL NOT|SHALL|MUST NOT|MUST)\b` 大小写敏感匹配（与 check_norms #14 同正则），md 侧 fenced code block 与行内代码豁免，扫描域 `skills/**/*.md` + `skills/**/*.py`（含 `_shared/`，豁免 `_shared/tests/`）；验证：手跑脚本报模态 0 命中
- [x] 4.2 同文件加 I5：解析 `openspec/specs/and-*/spec.md` 的 `对齐版本:` 行与 `### Requirement:` 数，>1 必须携带、携带必等值于对应 SKILL.md version，沿用 I3 跳过清单（含 `and-version-release`）；验证：手跑守卫对齐 0 命中（3 份契约 spec 等值）
- [x] 4.3 `test_check_skill_contracts.py` 补用例：SHALL 正例报（md 与 py docstring）/ code span 豁免 / fence 豁免 / tests 目录豁免 / 对齐行缺失（requirement>1）报 / 等值通过 / 值不符报 / 占位 skill 跳过 / 纯指针 spec（1 requirement）不带行不报；验证：`pytest skills/_shared/tests/test_check_skill_contracts.py` 14 passed

## 5. 终检集成

- [x] 5.1 全量收口校验：`check_norms.py` + `check_skill_contracts.py` + 相关 pytest 全绿，I1–I5 全部 0 命中；验证：check_norms errors=0、契约守卫 0 处命中（五面/旧名/指针式/模态/对齐）、pytest 124 passed（2026-10-24 实测；副本发散已由 add-local-copy-sync 实施时的本地镜像同步修复）

## Workflow follow-up

- 按项目流程走 feature worktree 固化与收口（and-feature-qualify），master 侧准入归 and-feature-admit。
- 归档后复核 `.opencode/` 副本同步（`and update`）与 I1 五面终检（merge 之后复跑）。
