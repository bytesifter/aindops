# 场景走查 principle-driven-skills

- 时间：2026-10-09
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 变更：`principle-driven-skills`（规范 + skill 契约，纯文本）
- 入口：游离态 sandbox worktree（`openspec apply` 上下文）
- 目的：对照 `skills/_shared/references/base-definition.md` 的不变量，走查本变更消解的「报告残渣」症状与保留的安全行为。

## 一、场景 A：`and-tidy` 产出报告后工作区含该报告

**期望**：报告由 `and-tidy` 自提交推送；`and-admit` 不再因**证据类**残渣停下问人。

**走查**：

1. `and-tidy` 运行末（`governance-standards.md` §八 新增义务）：以**显式路径** `git -C <master worktree> add <报告路径>` → commit，HEAD 领先 `origin/master` 时 `push`。→ 报告入 git 并达 master。
2. `and-admit` 运行（`integration-standards.md` §六）：**证据类**产物（各 skill 产出报告）由产出 skill 各自提交推送，不构成「超出本次产物」，[禁止] 因此停下问人。
3. 结果：不再触发原「master 历史滞留 → 停下问人」的周期性摩擦。

## 二、场景 B：master 工作区含**他人未提交代码**（非报告）

**期望**：仍「停下问人」，不擅自纳入。

**走查**：

1. `and-admit` §六：出现**非证据类**的超出改动（他人代码改动 / 历史滞留实现）→ 停下报告，不擅自纳入。
2. 结果：安全边界保持——不把他人半成品并入主干。

## 三、不变量逐条对照

| base-definition 不变量 | 场景 A | 场景 B |
|------------------------|--------|--------|
| 不可逆动作失败即停、禁 `--force` | N/A（仅提交 / 推送） | N/A |
| 产物必达（入 git 且达归属主干） | ✓ 报告入 git 达 master | N/A |
| 单一归属（对象 / 动作唯一 owner） | ✓ 报告归 `and-tidy` | ✓ 他人代码归他人，不碰 |
| 决定留痕（失败也是证据） | ✓ 报告落盘 | ✓ 停下报告记「异常」 |
| 委托边界：可逆可记账 → AI 裁量 + 留痕 | ✓ 报告提交路径 / 时机由 AI 定 | — |
| 委托边界：触不可逆 / 红线 → 写下交人 | — | ✓ 停下问人 |

## 四、分层结论

- **unit（本地）**：契约检查全绿 —— `check_norms`（errors=0/warnings=0）、`check_no_loose_defaults`（0）、`check_declaration_keys`（0）、`check_no_action_verbs`（0）、`check_skill_copy_sync`（0）、`check_base_definition`（0）；`python -m pytest skills/_shared/tests -q` → 43 passed。
- **spec**：`openspec validate principle-driven-skills --strict` → valid；`openspec validate --all` → 12 passed / 0 failed（12 项）。
- **系统内 / e2e（环境层）**：**不适用**——本变更为纯文本契约，无标准入口 `deploy/deploy.sh`、无运行时服务、无环境测试资产。

**结论**：两场景结论与 `base-definition.md` 不变量逐条对齐；摩擦消解（场景 A），安全边界保留（场景 B）。失败：0。
