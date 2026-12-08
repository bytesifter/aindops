# Proposal

## Why

台账投影的文档头把 skill 名写死进代码：`skills/_shared/scripts/ledger/ledger.py` 的 `LEDGER_TEMPLATES` 中，问题册 `doc_header` 点名四个收口 skill（`aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`），任务册点名 `aind-workitem-grade`（`.dsh/skills/` 镜像同源）。这些文本由 `render` 输出，而四册 md 是**逐字节对拍**守卫的只读投影（`skills/_shared/tests/check_issue_ledger.py:108-129`：md 与 `render_ledger()` 结果不一致即红）。

于是任何改名类 change 都没有合法路径：

- **不改 `ledger.py`**：旧名留在活跃面，`norms/core/retired-names.yaml` 的扫描范围含 `skills/`（排除 `dev-notes/**`），`check_skill_contracts` 直接红；
- **改 `ledger.py`**：`render` 输出随之变化，`dev-notes/issues.md` / `backlog.md` / `milestones.md` / `tasks.md` 必须重渲染，而这些文件属三项台账单写者产物，经 feature 分支承载即被 `skills/_shared/worktree_merge_check.py` 判 `ledger_conflict`（`allowed=false`，`_ELIGIBILITY_BOOKKEEPING` 见 `:781-783`、命中即阻断见 `:844-849`），且两本 checker 会因投影 ≠ render 而红。

近三月已发生三例（`2026-09-27-rename-skills-and` / `2026-10-17-harden-skill-rename-resi…` / `2026-11-30-rename-aindops-surface`）。最后一例的实证：分支 `feature/rename-aindops-surface`（5af2eceb，retired 台账 +117 行、`dev-notes/ledger/` 零改动）跑 `merge_check --profile delivery` → `allowed=false`、`reasons=[台账写产物经 feature 分支承载（应在 master 侧独立提交）：dev-notes/issues.md]`——改名类工作被投影耦合卡死。

## What Changes

- **解耦**：四册 `doc_header` 去 skill 名，改角色泛称（「收口 skill」「准入 / 看护 / 废弃 skill」「定级能力」）；状态闭集 / 单写者 / 投影纪律等实质规则正文保留。目标 = 今后改名类 change 不再产生 `dev-notes/**` diff。
- **一次性迁移（master 侧）**：`ledger.py`（含 `.dsh` 镜像）改写与 `ledger.py render` 重渲染四册投影，落在**同一次 master 侧独立提交**；feature 分支 rebase 后不再承载台账投影改动。
- **防回退守卫**：新增 `skills/_shared/tests/test_ledger_doc_header.py`（含镜像），断言 `LEDGER_TEMPLATES` 全部 `doc_header` 不含任何 skill 目录名（现行 `aind-*` 与 retired `and-*` 形态）；再嵌入即在测试层红。
- **注记**：在 `LEDGER_TEMPLATES` 常量注释写明「`doc_header` [禁止] 写 skill 名」及理由（指向本 change），避免后来者按旧习惯加名。

## Capabilities

### New Capabilities

- 无。纯工具 / 台账投影卫生，`.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 代码：`skills/_shared/scripts/ledger/ledger.py`、`.dsh/skills/_shared/scripts/ledger/ledger.py`（仅常量文本 + 注释）；新增测试 `skills/_shared/tests/test_ledger_doc_header.py` 与 `.dsh` 镜像。
- 投影：`dev-notes/issues.md` / `backlog.md` / `milestones.md` / `tasks.md` 的文档头文本一次性变化（两处措辞，行数不变）；随 master 侧提交，不进 feature 分支。
- 行为：`render` 仍确定性输出；台账 schema / 状态闭集 / 列定义 / checker 断言均不变；无事件迁移、无数据改写。
- 兼容性：已 grep `norms/` / `docs/` / `skills/` 与 `dev-notes/README.md`，无外部文件引用这两句原文（`单写者` 主题的规范正文在 `norms/core/ledger-contract.md` §二，与本 change 无关）。
