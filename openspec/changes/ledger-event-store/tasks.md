# Tasks

## 1. 事件引擎（append + render）

- [ ] 1.1 在 `skills/_shared/scripts/ledger/ledger.py` 落事件 schema（D2：type / stage / lineage 闭集与字段）与 `append` 动词：写前 mtime + 字节哈希 check-and-set、幂等键（ts+id+type）查重、冲突即停报因；验证：单测覆盖「正常追加 / 幂等重放 / CAS 冲突三态」全绿
- [ ] 1.2 `append` 收尾接线写入即提交（D4）：`git add <事件文件> <两本投影md>` 单提交、committer = CLI、失败时按 append 前字节偏移回退末行并报错；验证：临时 fixture 仓库单测「提交成功 / 提交失败回退」两态，`git log` 提交归属与消息格式正确
- [ ] 1.3 落 `render` 全量重放生成器（D5 / D6：单一实现、UTF-8 无 BOM、LF）：事件流 → 两本投影 md（开放行 + 索引段，列结构与现行 checker 的 `OPEN_HEADER` 一致）；验证：fixture 事件集 render 输出快照比对，含中文长单元格与管道符转义用例

## 2. checker 升级（投影 ≡ render 对拍）

- [ ] 2.1 `check_issue_ledger.py` / `check_demand_backlog.py` 增内嵌 render 复算比对（复用 1.3 同一函数，不复制逻辑），不一致报首差异行；验证：篡改投影单字符 → rc≠0 报差异行，还原 → 双绿；F-119 回归用例（`5a8b5c58` 断表引入 / `ba0b5e98` 修复 / `issues.md:87` 现存断表）在 render 产出下无断表

## 3. 存量迁移（md → 事件流）

- [ ] 3.1 迁移脚本（md 逐行 → 初始事件流，评分记法 / 承接三段 / 状态列解析）+ 守恒断言（编号全集、开放行数、状态分布、评分记法合规四项对拍）；验证：以当前两本 md 快照演练，守恒全绿；对 `issues.md:87` 断表现场先修复快照再演练并记因
- [ ] 3.2 本树正式迁移：`dev-notes/ledger/events/` 落首版事件流、两本 md 由 render 产出、单提交入库；验证：`git diff`（除 D5 行尾口径豁免项逐项记因）为空、两本 checker + precommit 三绿

## 4. 消费方接线（写入通道切换）

- [ ] 4.1 `and-workitem-register` / `and-workitem-grade` / `and-workitem-close` / `and-workitem-dispatch` 的写路径与随包标准（`ledger-standards.md` / `ledger-contract.md`）改指 `ledger.py append`，写动作段补「[禁止] 直接编辑投影 md」；验证：四个 SKILL + references 检索无直编残留，`check_skill_contracts.py` rc=0
- [ ] 4.2 `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 台账写入义务段改指 CLI 写入口（仅指针改写，不动收口编排）；验证：三处 SKILL / references 检索确认指针到位，契约守卫 rc=0

## 5. 集成验证

- [ ] 5.1 并发演练：双进程对同一事件文件同时 `append`，断言一成一停（CAS 生效）且停侧报冲突原因；验证：演练输出与台账行写入留痕
- [ ] 5.2 全链回归：`ledger.py` 全动词单测 + 两本 checker + `check_skill_contracts.py` + precommit 全绿；验证：一条命令序列输出全 rc=0 留痕

## Workflow follow-up

- 迭代页脚（`dev-notes/feature/2026.11.20-ledger-systemization/README.md`）change 清单声明本批三 change，由批次会话统一维护。
- 准出按 `and-feature-qualify` 走（本树内分层测试 + 证据回传）；`ledger-query-dispatch` 与 `repo-volume-budget` 同树并行实施，合并前逐 change 对齐 tasks。
- 归档（and-feature-admit）后按承接关闭复核 D-27 / D-12 / F-68 / F-73 / F-76 / F-119 六行台账（届时经 `ledger.py append close` 执行——本 change 的第一个真实消费场景）。
