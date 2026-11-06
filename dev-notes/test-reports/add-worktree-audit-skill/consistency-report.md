# change↔代码一致性核对报告 add-worktree-audit-skill

- 时间：2026-11-06 21:23:18
- change：add-worktree-audit-skill（核对入参按 §三 口径步骤 4 重取 = `[add-worktree-audit-skill]`，source=branch，任务 12/12 complete）
- 档位（profile）：**delivery**
- 被测树代码指纹：`b0c70e52b9c930590479f69890a8a23c327c9471748e742f33fe001df2dd226e`（步骤 1 固化 + 步骤 2 同步主干后定稿）
- 核对方式：openspec `spec-driven` schema；specs 工件 = skipped（项目宪法 §六.9，落地层不设 specs）→ Spec Coverage / Requirement Mapping / Scenario Coverage **不适用**；适用检查 = **Task Completion + Design Adherence + Code Pattern Consistency**。核对全程只读（[禁止] 修改代码或 change 产物）。

## 结论

**可复核 CRITICAL 数：0**

无 CRITICAL、无 WARNING；SUGGESTION 1 条（带位置证据，记账继续，不构成停下条件——见 `verify-standards.md` §七「记账 + 继续」）。核对不适用项：specs 三检查（specs 工件 skipped，属项目宪法声明的刻意省略，非遗漏）。

## Task Completion

- `openspec status --change add-worktree-audit-skill --json`：12 任务 / 12 完成 / 0 剩余。
- `openspec instructions apply --change add-worktree-audit-skill --json`：progress.total=12 / complete=12 / remaining=0。
- 与前置门禁两次独立取数（门禁时刻 + 步骤 4 重取）结果一致，无回落。

## Design Adherence（D1-D9 红线抽查证据）

| 决策 | 抽查项 | 证据 |
|------|--------|------|
| D1 独立只读 skill | skill 面独立成包、不在 tidy 内 | `skills/and-worktree-audit/`（SKILL.md + references/audit-standards.md）；4.2 试运行实测入口纪律生效 |
| D2 命名 | `and-worktree-audit` 全链一致 | SKILL.md frontmatter name / 命令面文件名 / 目录名一致 |
| D3 采集复用 + 可选键 | 扩展字段无破坏性断言 | `skills/_shared/tests/test_worktree_value_fields.py`（可选键装配、detached 以 head sha 充当 ref） |
| D4 双判据核销 + 镜像四态 | 存疑态落地（[禁止] 臆断） | `skills/_shared/worktree_archive_reconcile.py:13,75,80,84`（undecidable 三态）；`skills/_shared/worktree_mirror_check.py:16,127,136,190`（undecidable 优先级） |
| D5 不读会话正文、走 API | [禁止] 直连 SQLite 的实现面核验 | `skills/_shared/worktree_inventory.py` 全文无 `sqlite` / `opencode.db` 命中；`worktree_inventory.py:115`（`GET /api/session?project=`）、`worktree_inventory.py:154`（`GET /api/project`）走 opencode API 契约面 |
| D6 锚定对象全集 | inventory 采集面覆盖 | 会话 + worktree 注册表对账 + git worktree 实测对账（inventory-contract） |
| D7 master 执行入口 + 只读 | 入口不符即停 + 无收敛动作路径 | SKILL.md §执行入口 / §停止纪律；4.2 试运行实测（feature worktree 触发 → 停） |
| D8 报告形态 | 对话内 + 落 dev-notes/analysis/ | `dev-notes/analysis/20261106-worktree-audit-trial.md`（真实落点） |
| D9 判定标准随包 | 标准唯一权威在 references | `skills/and-worktree-audit/references/audit-standards.md` 存在且被 SKILL.md 指针引用（SKILL.md 不复述正文） |

## Code Pattern Consistency

- 新判定模块与 `_shared` 既有模块同构：CLI 入参风格（`--help` 可识别）、三态/四态判定返回 dict、git 全部显式 `-C` 锁定（`worktree_mirror_check.py:43,109`）。
- 测试同构：pytest + fixture，负例与存疑反向断言齐备（存疑 [禁止] 判 mirror / [禁止] 静默作废）。
- 无逃逸模式：未引入新依赖面（python3 标准库 + 既有 opencode_api 复用）。

## finding 分组

### CRITICAL

无。

### WARNING

无。

### SUGGESTION

1. **`docs/user-guide/ops-skills-manual.md:10-17`（§一「skill 一览」表）未登记新 skill `and-worktree-audit`**。判定依据：该手册主题为收口 / 看管 / 废弃 skill 家族；本 skill 与 `and-env-tidy` 同 master 入口、共享采集引擎，其盘点结果直接决定 tidy / discard 的候选取舍，登记可帮读者建立闭环全景。属文档面补充（非实现缺陷），不影响本 change 的能力完整性；处理建议：随本轮或后续 docs 轮补登记（核对只读，本步 [禁止] 顺手修改）。
