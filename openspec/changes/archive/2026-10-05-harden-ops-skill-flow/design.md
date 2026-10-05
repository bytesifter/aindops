# Design

## Context

See `proposal.md` - Why。现状（已在 andops 仓库核对）：

- `converge-ops-skill-contracts` 已把权威（`references/`）改好，但 `SKILL.md` / `description` 是**二次复述**，未同步：`verify-standards.md` 有一处 `../_shared/`（从 `references/` 出发应为 `../../_shared/`）断链；`and-verify/SKILL.md` 硬边界仍是「无声明则停下报告」两态；`and-integrate/SKILL.md §Step5`、`and-local-governance/SKILL.md §Step4` 仍复述 ns 正文；两处 `description` 滞后（`脏则提交` / 未体现三态）。
- 「分支携带哪些 change」在 `_shared/worktree_inventory.py` 里只是内部函数 `branch_touched_changes`，未暴露；`and-verify` 前置门禁只能手写 diff。
- `and-verify` S1/S7 的 `git add -A && commit` 无条件；干净树重跑会失败。
- `and-local-governance` 报告落盘在**清理（删会话）之后**，与 `report-template.md`「会话删除前先落盘」矛盾；`项目总览` 在 S2（过程展示）与报告（S1 节）两次出现。
- ns 只有 `and-local-governance` 的 `D4 clean` 一条规则，无触发点；`and-integrate` 合并分支后不回收该分支 ns。
- 三 skill 的「停止纪律」把不少「可记账继续」的失败当成中断（如集成验证失败已是非门禁，但 verify 部署失败仍是硬停）。

## Goals / Non-Goals

**Goals:**
- 补完 `converge-ops-skill-contracts` 的漏改，使权威与复述一致。
- 补上流程的三个完整性接缝（分支携带 changes 的确定性入口、commit 幂等、ns 回收触发点）与一个矛盾（报告落盘时序）。
- 落实「少用阻断」：失败尽量走到出报告，仅在目标塌时停。
- 产出本次迭代需求文档、skill 操作手册，并同步规范引用与愿景。

**Non-Goals:**
- 不根治「`SKILL.md` 二次复述漂移」这一结构病（推理见 D1；留作后续单独议题）。
- 不实现 `and-release`（仍为桩）；不引入 change「废弃」终态。
- 不改 `cli/`、不改项目 `deploy/`（跨仓）。
- 不实现「时间驱动的平台」（愿景目标档）。

## Decisions

### D1: 收敛漏改按「补同步」处理，不改造结构

- **决定**：把漏改逐处补同步（断链 / 硬边界 / ns 正文 / description / 多 change 门禁），**不在本 change** 重构成「`SKILL.md` 只留编排指针、正文一律在 `references/`」。
- **理由**：漏改的根因是 `SKILL.md`/`description` 是**二次复述**、天然漂移；但把 `SKILL.md` 削成纯指针是**跨全部 skill 的结构改造**，应单独立项。本 change 先止血。
- **Alternatives**：一并做结构改造——否决（范围失控，且审计类 skill 的 SKILL 本就是「方法+维度」，不全是复述）。

### D2: 新增 `_shared/worktree_branch_changes.py` 暴露「分支携带的 changes」

- **决定**：新小 CLI，`--dir <worktree> [--base master]`，输出 `[{change, status}]`（命名匹配 ∪ diff 派生，排除 `archive/`）。`and-verify` 前置门禁调它。
- **理由**：现状是「方法声明了、无确定性实现」，verify 手写 diff 会与 `worktree_inventory.py` 漂移；抽成单一权威、可单测。
- **Alternatives**：并进 verify 的入口门禁 `worktree_ops_gate.py`——否决（会让「执行入口门禁」职责膨胀）；verify 手写 diff——否决（漂移）。

### D3: `and-verify` 固化/推送提交幂等

- **决定**：S1 / S7 的提交改为「仅当有改动则 commit」（`git add -A` 后用 `git diff --cached --quiet` 判，或 `git commit` 前判空）。
- **理由**：重跑在干净树上是常态（部分步骤已完成后重试），无条件 commit 会「nothing to commit」报错并触发「git 失败即停」。
- **Alternatives**：维持无条件——否决（幂等缺口）。

### D4: `and-local-governance` 报告两段落盘

- **决定**：报告分两次写同一文件——**先落「总览」节（动手前）** → 固化/清理/回收 → **补落「结果」节**。原 S2「项目总览展示」并入报告第一段；不再单独展示。
- **理由**：三合一——(a) 满足 `report-template.md`「会话删除前先落盘」；(b) 消除总览在过程与报告的重复；(c) 抗中断（半路中断仍有总览）。
- **Alternatives**：维持「末尾一次写 + 动手前口头展示」——否决（违反先落盘、重复、中断即丢）。

### D5: ns 回收边界扩展——`and-integrate` 主导、`and-local-governance` 兜底

- **决定**：`and-integrate` 合并某 feature 分支后，调 `<项目部署入口> clean <env> <分支>` 回收其派生 ns（**主**，卡点=分支生命终点）；`and-local-governance` 的 `D4 clean` 降为**兜底**（**次**，防漏）。`and-integrate` 操作对象新增「环境 ns」。
- **理由**：分支的 ns 生命周期应随分支退役而结束；合并即该分支的终点，卡点最准。治理是旁路、无固定触发点，只能兜底。
- **边界变更**：`and-integrate` 由「只部署 master（Step5）」扩为「**部署入口的两个用途：合并后清 feature ns + 末步部署 master**」；仍不部署 feature（那归 verify）。
- **Alternatives**：只留治理兜底——否决（泄漏）；只 integrate 清——否决（无兜底，漏了就永久漏）。

### D6: 集成验证三层全跑、不收窄

- **决定**：`and-integrate` Step5 的完整测试 = unit + 系统内 + e2e，**每轮全跑**，不因「单分支轮次」收窄。失败**非门禁**（仅出报告，驱动新迭代）。
- **理由**：集成测试是发现「多变更集成问题」的唯一手段，不收窄是正确性底线；代价（与 verify 重复部署/测试）接受。
- **Alternatives**：单分支轮次降为抽样——否决（用户定：必须全测）。

### D7: 停止纪律「少用阻断」

- **决定**：三 skill 的停止纪律改为——**失败尽量记账并继续到出报告**；仅在**目标塌**时停。重裁如下：

| skill | 仍须停（目标塌） | 改为「记账 + 继续」 |
|-------|------------------|---------------------|
| and-verify | 语义冲突（交人工）；推送失败（分支不可用，integrate 无输入）；关联 change 未完成（前置） | 部署失败（→ 环境层记「未执行」）；测试失败（→ 报告记录）；commit 无改动 |
| and-integrate | 合并冲突（语义）；git 命令失败 | 合并门禁未过（不合并该对象，记原因）；归档报错（记异常，继续收口）；集成验证失败（出报告） |
| and-local-governance | 单对象 git 拒绝（该对象停、继续其他对象）；标准缺失 | 环境回收失败（记原因，继续） |

- **理由**：与 verify 已确立的三态、integrate Step5 非门禁一致；「失败即证据」，中断会掐死报告。
- **Alternatives**：维持原纪律——否决（过度阻断，与三态/非门禁自相矛盾）。
- **边界**：只有「目标塌」（拿不到可交付、或需人工裁决语义）才停；「记账」必须落到报告的对应区。

### D8: 文档——需求 / 手册 / 引用

- **决定**：
  - 新增 `dev-notes/requirements/harden-ops-skill-flow/README.md`（本次迭代权威需求）。
  - `restructure-ops-skills/README.md` 回链标注「R7 等被本迭代修订」（R7 是 skill 引用的固化归属真）。
  - 更新 `docs/process-vision.md §五`。
  - 规范引用扫描：`AGENTS.md` / `AGENTS-glossary.md` / `AGENTS-docs.md §1.8` / `AGENTS-openspec.md §三` 登记 `and-release` 与指针一致。
  - 新增 `docs/ops-skills-manual.md`（skill 操作手册，教程/参考类；**不放 `articles/`**）。
- **理由**：`AGENTS-docs.md §1.8` 要求迭代有需求文档；团队文档与引用须随三件套一致。

## Risks / Trade-offs

- **[漏改是治标，复述漂移会复发]** → 本 change 补同步；根治（SKILL.md 纯指针）另立。
- **[`branch_changes` 的 diff 派生边界]** → 三点 diff（merge-base..分支）、排除 `archive/`；命名匹配优先。
- **[ns 回收扩展让 integrate 碰部署入口]** → 失败**不阻断**（D7 记账继续）；主兜底双保险。
- **[两段落盘若中途中断]** → 报告只剩总览、无结果节；可接受（总览是最需要的「看清」）。
- **[停止纪律放宽可能掩盖真问题]** → 「记账」必须落报告对应区，由报告承载可见性。
- **[本 change 与未归档的 converge 改同一批文件]** → 二者不冲突（converge `skip_specs`，归档仅移目录）；顺序无关。

## Migration Plan

1. 修漏改：`verify-standards.md` 断链、`and-verify/SKILL.md` 硬边界、`and-integrate`/`and-local-governance/SKILL.md` ns 残留、两处 `description`、`and-integrate` Step1 多 change。
2. 新增 `_shared/worktree_branch_changes.py` + 单测 + 契约；`and-verify` Step0 改调它。
3. `and-verify` S1/S7 幂等。
4. `and-local-governance` 报告两段落盘（SKILL + report-template + governance-standards §八）。
5. ns 回收扩展：`and-integrate` Step2 后加 clean；`and-local-governance` D4 改兜底；`deploy-contract.md` 补条；`integration-standards` 操作对象加「环境 ns」。
6. 集成验证写死「三层全跑不收窄」（integration-standards §九 + SKILL）。
7. 停止纪律重裁（三 skill 的 SKILL + references）。
8. 文档：新增需求文档；旧需求回链；process-vision §五；引用扫描；新增 `docs/ops-skills-manual.md`。
9. `and update` 重生 `.opencode/`；`python -m pytest skills/_shared/tests/` 全绿；grep 无残留；`openspec validate harden-ops-skill-flow` 通过。

**Rollback**：还原上述文件即可，无数据迁移。

## Open Questions

- `and-integrate` 回收 ns 用的「环境」参数（`<env>`）从何而来：沿用 Step5 的环境声明？——实施时定，不影响结构。
- 操作手册的详略（面向「运行者」的教程 vs 面向「维护者」的参考）——实施时结合篇幅定，不影响任务拆分。
