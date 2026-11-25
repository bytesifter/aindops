# Proposal

## Why

F-161 登记的缺口在本轮再次复现：`dev-notes/feature/<迭代>/lifecycle.json`（C 运行实例表）是生命周期契约 §四 声明的**唯一运行时清单**，契约写明「`qualify` 创建；`admit` 更新」，但准出链上没有任何环节产出它——本迭代与上一迭代（`2026.11.23-session-lifecycle-boundary`）都没有该文件。

后果不是"少一个文件"，而是四条既有机制同时悬空：

- 报告只能从散文重推 C 表，对象账无法机械对账（`integration` / `governance` 报告本应只渲染 C）；
- `blocked` 行的终态推进（§4.3：`blocked → reclaimed` / `deleted`）没有行可推进，等于「blocked 即永久悬空」；
- 不变量 2「admit 后 ephemeral 必须终态」只能靠人读报告；
- `check_lifecycle_object_list.py` 对「无实例文件」判**通过**，缺口因此是**隐形**的——门禁绿但义务未履行。

本 change 把创建义务落进准出链，并给门禁加一条可判定断言，使缺口不再隐形。

## What Changes

- `skills/and-feature-qualify/SKILL.md` 义务段补「创建 / 更新本轮 C 实例表」一项（对象行随动作更新，[禁止] 造未发生动作的行）。
- `skills/and-feature-qualify/references/verify-standards.md` 前置门禁新增一条「C 实例存在」，红即停（[禁止] 以「admit 会补」放行）。
- `skills/_shared/worktree_merge_check.py` 新增 `lifecycle_instance` 判定：按 `iteration_binding` 解析出的**本轮迭代**目录判定文件存在性与最小结构（`iteration` / `branch` / `objects[]`），缺失即 `fail` 并给出 F-161 的修复路径；历史迭代不参与判定。
- **交付本迭代实例**：按本轮实际发生的动作产出 `dev-notes/feature/2026.11.24-reclaim-chain-closure/lifecycle.json`（commit / 目标机工作树 / ns / Job / 证据等对象行），并同步更新迭代 `README.md` 的 `**change 清单**`（本 change 计入本批第 6 条）。
- 不改 `check_lifecycle_object_list.py` 的全量审计语义（「无实例 = 合法通过」保留给审计面），门禁侧由新判定承担——两者分工写进标准，避免把审计面误收窄成门禁。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/and-feature-qualify/SKILL.md`（义务段）
- `skills/and-feature-qualify/references/verify-standards.md`（前置门禁条目）
- `skills/_shared/worktree_merge_check.py` + `skills/_shared/tests/test_worktree_merge_check.py`（新判定与用例）
- `dev-notes/feature/2026.11.24-reclaim-chain-closure/lifecycle.json`（本轮实例，新增）与 `README.md`（`**change 清单**` 增列本 change）
- 台账承接：F-161（本 change 为其实施载体）

## 上游引用

- 契约：`skills/_shared/references/lifecycle-object-contract.md` §二 A 表 / §三 B 表 / §四 C 运行实例表（§4.1 schema、§4.2 状态闭集、§4.3 blocked 推进）
- 规范：`norms/AGENTS-docs.md` §1.8（迭代层与三件套）、`norms/AGENTS-openspec.md` §二（tasks 组织）
- 先例：F-161（本 change）、F-151（子会话模型）、F-79（`lifecycle.json` 入指纹排除面）、F-159（存量实例数据债务）
- 编排：`skills/_shared/references/closeout-orchestration.md` §一（门禁三件套）
