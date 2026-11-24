# Proposal

## Why

审计 4 项共用去向的第 1 / 2 / 3 项（F-134 / F-135 / F-136）：台账实现已演进为「事件流事实面 + 只读投影（committer = ledger CLI）」，但 `norms/AGENTS-docs.md` §1.8 仍写「committer = skill」，规范面落后实现一轮；`skills/and-env-tidy/references/governance-standards.md:68` 逐句复述 `norms/AGENTS-deploy.md` §八 自称唯一权威的瘦身红线；`norms/AGENTS-priority.md:61` 引入闭集外模态 `[可]` 打破根 `AGENTS.md` §六.3 三档约定。三处均为「规范-实现/随包副本漂移」，同批一次性收敛成本最低。

## What Changes

- §1.8 常驻台账页条回写投影口径：事实面 = `dev-notes/ledger/events/` 事件流；两本 md 为 `ledger.py render` 只读投影，写动作经 `ledger.py append` 落事件即提交（**committer = ledger CLI**），[禁止] 直接编辑投影文件。本条只改 committer / 投影语义点；「台账四 skill 枚举是否加 admit」的关闭归口裁决归 `converge-ledger-close-owner-wording`（同文件同一行的另一语义点，本 change 不触碰，避免同行冲突）。
- `norms/agents-defaults.yaml` `layout.dev_notes` 树图补 `ledger/`（事件流分片，按月 JSONL）与 `raw/`（外置证据原件 + `manifest` 指针面）两个既有物理节点——raw 外置机制已由 D-26 交付，此处只补图。
- `governance-standards.md:68` 的瘦身红线复述句降为 `norms/AGENTS-deploy.md` §八 指针（一行指针 + 判据锚），该段只留治理轮执行面（测量器调用 / 报告小节）。
- `norms/AGENTS-priority.md:61` 模态 `[可]` 改 `[推荐]`（保留「建议做法」强度语义），改后复跑 `check_norms.py`。

## Capabilities

### New Capabilities

（无——纯规范面 / 文档面与随包标准收敛，无系统行为变化，`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9）

## Impact

- 规范面：`norms/AGENTS-docs.md`（§1.8 常驻台账页条）、`norms/agents-defaults.yaml`（`layout.dev_notes`）、`norms/AGENTS-priority.md`（:61 模态）
- 随包标准：`skills/and-env-tidy/references/governance-standards.md`（:68 段降指针）
- 守卫面：`check_norms.py`、`check_issue_ledger.py` / `check_demand_backlog.py` 全量复跑须双绿
- 台账承接：F-134 / F-135 / F-136（同一 change 承接）

## change 清单（本批迭代 2026.11.23-ledger-reliability-norm-surface）

- `align-norm-surface-with-ledger-projection`（本 change，承接 F-134 / F-135 / F-136）
- `converge-ledger-close-owner-wording`（承接 F-114）
- `dedupe-ledger-participation-restatement`（承接 F-116）
- `fix-ledger-append-render`（承接 F-140）
- 承接三段：`2026.11.23-ledger-reliability-norm-surface/ledger-reliability-norm-surface/feature/ledger-reliability-norm-surface`
