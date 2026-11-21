# Proposal

## Why

两本台账（`dev-notes/issues.md` / `dev-notes/backlog.md`）当前**事实与读面同体**：写入 = 人或 AI 以「读-改-整文件替换」方式直接编辑 markdown，写入通道在机制之外（`ledger.py` 五动词 score / plan / dispatch-plan / dispatch-verify / precommit 全部是只读解析面，引擎无写动词）。同一根源已产生四个在册症状：

- **F-68（57/P1）**：master 侧并发写整文件，实测行粘连、编号重复、整文件 `git add` 裹挟他人未提交行（`3d03c544` 复现；2026-11-20 晚本批次锁定期间再次实时发生——组 A 三处 edit 被并发提交 `16e93005` 裹挟入库，靠 edit 失配保护与人眼对拍才零损失）。
- **F-76 / D-12（51/P1）**：单独调用台账 skill 后写动作不落库，连续两轮驻留工作区；无提交义务与 committer 约定。
- **F-73（55/P1）**：登记 / 重写无阶段锚点，B 动作表无 register / update / dispatch 动作，登记时点靠临场判断。
- **F-119（40/P2）**：checker 无表格连续性断言，断表后双绿放行（`5a8b5c58` 引入 / `ba0b5e98` 修复；现存第二实例 `issues.md:87`）。

D-27（81/P0）裁决（2026-11-20，台账系统化裁决批）：**事实源形态 = 仓内 append-only JSONL 事件源 + 生成投影**。本 change 是该裁决的事件面落地件。

## What Changes

1. **新增事件面**：`dev-notes/ledger/events/` 按月分片的 append-only JSONL（如 `events-2026-11.jsonl`），每行一条台账事件（register / update / grade / close / dispatch / reject 等类型），事件 schema 带 `stage` 阶段锚（F-73）与 `lineage` 字段（首次编号 / 复发计数，为 D-15 预留）。
2. **`ledger.py` 增写动词**：`append`（唯一写入口）——写前对台账事件文件做 mtime / 内容哈希 check-and-set（撞车即停交人，F-68 互斥），追加成功即自动提交（committer = ledger CLI，F-76 / D-12 落地「写入即提交」）。
3. **新增投影生成器**：`ledger.py render`——从事件流生成两本 md 投影（开放行 + 已关闭/已交付索引段），md 从「事实」降级为只读派生面；生成器单行产出，杜绝整文件重写。
4. **checker 升级**：两本 checker 在既有结构断言之上增加「投影 ≡ render(events)」全量对拍；断表类结构损伤在生成器源头消除，`5a8b5c58` / `ba0b5e98` / `issues.md:87` 作为回归用例保留（F-119）。
5. **存量迁移**：一次性迁移脚本把两本 md 现状转成初始事件流（含本次派发后的 9 条已派发 / 已立项行、全部开放行与索引段），迁移守恒校验（行数 / 编号集 / 状态集 / 评分记法逐项对拍）通过后 md 首次由 render 产出。
6. **消费方接线**：`and-workitem-register` / `and-workitem-grade` / `and-workitem-close` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 的台账写入路径改走 `ledger.py append`，[禁止] 直接编辑投影 md。

## Capabilities

### New Capabilities

（无——本仓不设 specs（`AGENTS.md` §六.9），本 change 已声明 `skip_specs: true`。）

### Modified Capabilities

（无——无 spec 级行为变化；行为落点为引擎与 skill 随包标准。）

## Impact

- **代码**：`skills/_shared/scripts/ledger/ledger.py`（+ `append` / `render` 动词与事件 schema）、`skills/_shared/tests/check_issue_ledger.py` / `check_demand_backlog.py`（+ 对拍断言）、新增迁移脚本（`scripts/` 或 `_shared/scripts/ledger/`）。
- **数据**：`dev-notes/ledger/events/`（新目录）；`dev-notes/issues.md` / `backlog.md` 属性变化（事实 → 只读投影）。
- **消费方 skill**：`and-workitem-register` / `and-workitem-grade` / `and-workitem-close` / `and-workitem-dispatch`、收口三件套（admit / tidy / discard）的台账写入义务段——全部改指 CLI 写入口；相关随包标准（`ledger-standards.md` / `ledger-contract.md`）同步修订。
- **不受影响**：评分判据（`AGENTS-priority.md`）、台账行语义与列结构、派发六步流程骨架（取数 / 锁定 / 建树不变，写动作换通道）。
- **依赖 change**：`ledger-query-dispatch`（同批）消费本件的事件面与投影；`repo-volume-budget`（同批）的预算测量把事件面体积纳入分项。
- **风险**：迁移窗口内 md 与事件流可能双头（迁移守恒校验 + 切换后 md 只读闭环）；Windows 文件锁可用性（check-and-set 用 mtime / 哈希而非 OS 锁，规避跨进程锁差异）。
