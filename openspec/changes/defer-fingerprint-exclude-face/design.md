# Design：撤出指纹排除面改动，回归准入基线

## Context

本 change 的决策依据全部来自本轮实测（命令与输出已落迭代验证报告）：

- 合并提交 `7405cca3`（`origin/master` 77 个提交并入）后，工作区干净、无未提交改动。
- 同一棵树、两套引擎：master 引擎（5 段排除面）期望 `e4daaf0`；分支引擎（7 段排除面）期望 `a2cdfab`；证据 `901f4ce` 两边都不匹配。
- 门禁两面实测均 `allowed=false`：`unit/andops` 记「证据缺失」、`checks/shell-syntax` 记 `stale`。
- 准入标准硬约束：门禁未过 [禁止] 合并；`unit-only` 档只放宽 T2 集成覆盖，T1 证据义务无 profile waiver；纯文档豁免不适用（本批触及 `skills/` 与 `norms/`）。
- 工程约束：本仓不设 specs（`AGENTS.md` §六.9）；台账单写者（master 侧）；`.dsh/skills` 为入库镜像，须与 `skills/` 同步；change 无「撤回」状态（D-22 记录的能力缺口）。

## Goals / Non-Goals

**Goals**

- 让本批回到**可准入**状态：两套引擎同口径 + 证据对应最终树。
- 把 F-93 / F-79 与其缺陷线索**交回台账**，不因撤出而失去追溯。
- 保住本批已完成两项的可交付性：会话删除通道（F-94）与回收演练（F-38）。

**Non-Goals**

- 不在本批实现「scheme 字段 + 不可比态 + bootstrap 通道」的修复（另立 change）。
- 不改 F-67 / F-57 的既有裁决，不改准入标准正文。
- 不重写会话通道或演练的任何内容。

## Decisions

### D1 回退实现面，而非在本批修补门禁

- 理由：scheme 修复要同时改证据 schema、门禁比较语义与 bootstrap 通道，本身是一次「改门禁」的 change——仍会撞同一个自指问题，需要独立的人工例外与独立验证轮。
- 备选（否决）：当场实现 scheme 方案。范围爆炸，且会把两个已完成、与门禁无关的 change 一起拖住。

### D2 撤出方式 = 删除 change 目录 + 页脚重声明 + 三件套「已撤出」段

- 理由：openspec 无 withdrawn 状态；目录留存会被 `iteration_binding` 当作未声明 / 孤儿参与核对，`--completeness-only` 也会把它继续算作完成项。删除后内容仍在 `06387278` / `69fa0702` 的 git 历史中，可还原。
- 备选（否决）：保留目录并标注「暂停」。门禁语义不清，且下一轮重提时会产生同名目录冲突。

### D3 台账回写归 master 侧 `and-workitem-register`

- 理由：单写者纪律，feature 分支 [禁止] 写 `dev-notes/issues.md`；本 change 只产出「待回写」清单与判据。
- 承接：F-93 / F-79 回 `待修`（清空 `承接` 三段）；新增缺陷项（建议并入 F-67 的裁决，理由是「判定器身份不可观测」同族）。

### D4 取证只在回退提交之后，且取证后冻结树

- 理由：`lifecycle.json` 在迭代根目录——在 master 口径（5 段排除面）下它计入指纹。本批正是「取证后又改 C 表」（`a964446d`）导致 `901f4ce` 失效。故取证后除 `test-reports/`（被排除面覆盖）外不再改动任何文件。
- 落地：`lifecycle.json` 的最终值在取证前写好；取证后只用 `test-reports/` 承载报告与证据。

### D5 缺陷必须落台账

- 理由：`dev-notes/issues.md` 查重确认本缺陷**尚无条目**；只写在验证报告里等于把线索埋在产物里（F-57 / F-67 同族已有先例需要合并裁决）。
- 形式：新增一条 F 项（若并入 F-67 则在该行追加证据），[禁止] 不登记即关闭本 change。

## Risks / Trade-offs

- **回退后 F-93 / F-79 回池** → 下一轮重新立项前必须先解决 scheme 缺陷；缓解 = 缺陷项登记 + 在关闭依据里写明「前置 = scheme 方案落地」。
- **删目录若未提交即删** → 内容只存在工作区，丢件风险（D-22 的教训）。落地要求：删除与回退**同一个提交**收尾，且删除对象必须已在 git 历史中。
- **三件套语义再对齐**：R-1 / R-2 移入「已撤出」段后，R-3..R-8 仍须「R 项 → 决策 → needed 层通过标准」链闭合，否则 `docs_triad` 的语义判据（AI 层）会判不对齐。
- **镜像副本**：`.dsh/skills/_shared/worktree_merge_check.py` 与测试文件由 `local_copy_sync` 同步，遗漏会让 `check_skill_copy_sync` 红。

## Migration Plan（执行顺序）

1. 回退三处实现（engine / tests / norm），并跑 `local_copy_sync`。
2. 跑守卫 + 全量 `pytest`（回退后测试必须回到 master 基线状态）。
3. 撤出工件：删 change 目录 → 改页脚 → 三件套移段。
4. master 侧台账回写（F-93 / F-79 + 新缺陷项）——由登记能力执行，独立提交。
5. 重取证：入口 `test --layer unit --app andops` / `--app cli` / `--layer static`，回传证据。
6. 更新验证报告（撤出记录 + 新指纹）→ 提交 → 推送 → 回 `and-feature-admit`。
