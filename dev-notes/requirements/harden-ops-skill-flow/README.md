# 迭代需求：harden-ops-skill-flow

> 本迭代把 `converge-ops-skill-contracts` 的**漏改**补完，并补齐三件套（`and-verify` / `and-integrate` / `and-local-governance`）流程的**完整性 / 效率**接缝；同时把三件套的**迭代需求、操作手册、规范引用**对齐。
> 本文件是**迭代层需求文档（权威）**；openspec change `harden-ops-skill-flow` 的 proposal / design 引用本文档（见 `norms/AGENTS-docs.md` §1.8「落地层引用迭代层文档而非替代」）。
> 最后更新：2026-10-05

## 一、概念对齐

- **收敛漏改 vs 流程增强**：前者是上一迭代（`converge-ops-skill-contracts`）**已交付但没做干净**的残留（权威改了、`SKILL.md`/`description` 没同步）；后者是本迭代**新增**的流程能力。
- **主回收 vs 兜底回收（ns）**：分支派生 namespace 的回收，**主**在 `and-integrate` 合并该分支时（分支生命终点），**兜底**在 `and-local-governance` 清理时。
- **少用阻断**：失败尽量「记账 + 继续到出报告」；仅在「目标塌」时停。

## 二、需求清单

| 编号 | 需求 | 归属 | 优先级 | 判据摘要 |
|------|------|------|--------|----------|
| R1 | 收敛漏改修补 | 三件套 | P0 | references 与 SKILL/description 一致；无断链、无旧口径、无复述 |
| R2 | 分支携带 changes 入口 | `_shared` / and-verify | P0 | `worktree_branch_changes.py` 确定性输出「命名匹配 ∪ diff 派生」 |
| R3 | 固化/推送 commit 幂等 | and-verify | P1 | 仅当有改动才 commit；干净树重跑不失败 |
| R4 | 治理报告两段落盘 | and-local-governance | P1 | 总览节动手前先落盘 → 动作 → 结果节补落 |
| R5 | ns 回收边界扩展 | and-integrate / and-local-governance | P1 | 合并后回收（主）+ 治理兜底（次） |
| R6 | 集成验证三层全跑 | and-integrate | P0 | 每轮 unit + 系统内 + e2e，不因单分支轮次收窄 |
| R7 | 停止纪律少用阻断 | 三件套 | P1 | 仅「目标塌」停；其余记账继续到报告 |
| R8 | 文档对齐 | 全部 | P1 | 迭代需求 + 操作手册 + 规范引用一致 |

## 三、需求详情

### R1 收敛漏改修补

**需求**：把 `converge-ops-skill-contracts` 未同步的点补齐——`verify-standards.md` 断链、`and-verify/SKILL.md` 旧两态部署硬边界、`and-integrate`/`and-local-governance` `SKILL.md` 的 ns 正文残留、`and-integrate`/`and-verify` `description` 滞后、`and-integrate` Step1 多 change 门禁。

**判据**：grep 无 `../_shared/`（references 起点）、无「无声明则停下报告」、无 ns 正文复述（仅 `deploy-contract.md`）、无「脏则提交」；references 断链全部可解析。

### R2 分支携带 changes 入口

**需求**：`_shared` 提供确定性判定「某 worktree/分支携带哪些 change」（命名匹配 `feature/<change>` ∪ 分支相对 base 的 diff 命中 `openspec/changes/<name>/`，排除 `archive/`）；`and-verify` 前置门禁消费它。

**判据**：`worktree_branch_changes.py` 单测覆盖多 change / archive 排除 / 非 feature 分支；`and-verify` Step0 引用它（不再手写 diff）。

### R3 固化/推送 commit 幂等

**需求**：`and-verify` S1 / S7 提交「仅当有改动则 commit」。

**判据**：干净树重跑不因「nothing to commit」失败。

### R4 治理报告两段落盘

**需求**：`and-local-governance` 报告分两次写同一文件——总览节动手前先落盘 → 固化/清理 → 结果节补落。

**判据**：SKILL 无独立「项目总览」展示步骤；报告流程含「总览先落 / 结果补落」；「会话删除前先落盘」与新序一致。

### R5 ns 回收边界扩展

**需求**：`and-integrate` 合并某分支后 `clean` 其派生 ns（主）；`and-local-governance` 的 `D4 clean` 降为兜底（次）。

**判据**：`integration-standards` 操作对象含「环境 ns」+ 合并后回收规则；`governance-standards §四` 明写「兜底」与主回收归属；`deploy-contract` 补 ns 回收条。

### R6 集成验证三层全跑

**需求**：`and-integrate` Step5 完整测试 = unit + 系统内 + e2e，每轮全跑，不因单分支轮次收窄；失败非门禁（出报告，驱动新迭代）。

**判据**：`integration-standards §九` + `and-integrate/SKILL.md Step5` 均含「三层全跑 / 不收窄」表述。

### R7 停止纪律少用阻断

**需求**：三 skill 仅在「目标塌」时停；其余失败记账后尽量走到报告。

**判据**（仍须停）：verify = 门禁不过 / 语义冲突 / 推送失败；integrate = 合并冲突 / git 失败；governance = 门禁不过 / 单对象 git 拒绝 / 标准未覆盖。（记账继续）：部署失败、测试失败、门禁未过、归档报错、集成验证失败、环境回收失败等。

### R8 文档对齐

**需求**：新增本迭代需求文档；旧需求回链；`docs/process-vision.md §五` 更新；规范引用扫描（登记 `and-release`）；新增 skill 操作手册 `docs/ops-skills-manual.md`。

**判据**：上述文件存在 / 更新，grep 无失效指针，`and-release` 已登记。

## 四、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `openspec/changes/harden-ops-skill-flow/` 的 `proposal.md`、`design.md` 引用本文档，不复述需求正文。
- 前置迭代需求：`dev-notes/requirements/restructure-ops-skills/README.md`（R7 等被本迭代修订）。
