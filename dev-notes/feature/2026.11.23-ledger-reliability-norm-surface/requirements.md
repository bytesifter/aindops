# 迭代需求：ledger-reliability-norm-surface

- 批次：2026.11.23

## 需求清单

- R-1 规范面回写投影口径（F-134）：`AGENTS-docs.md` §1.8 常驻台账页条改写——写动作经 `ledger.py append` 唯一写入口（[禁止] 直接编辑投影）、committer = ledger CLI、列语义 / 状态闭集 / 生命周期 = 投影头呈现且权威在事件流引擎与 `ledger-contract.md`。
- R-2 布局权威承认机器维护固定面（F-134）：`AGENTS-docs.md` §1.8 顶层动作分类学新增「机器维护固定面」类别，`ledger/` 与 `raw/` 两落点同步补进 `agents-defaults.yaml` `layout.dev_notes`。
- R-3 瘦身红线单一权威（F-135）：`governance-standards.md:68` 删除逐句复述的 `AGENTS-deploy.md` §八红线正文，降为指针；测量器调用与报告小节执行面保留。
- R-4 模态闭集恢复（F-136）：`AGENTS-priority.md:61` `[可]` → `[推荐]`，norms 全仓回到 `[必须]` / `[禁止]` / `[推荐]` 三分。
- R-5 close 归口口径一致（F-114）：§1.8 执行主体枚举收敛——动作归口 = 台账四 skill + 归档关闭归口 `and-feature-admit` + 单件手工通道 `and-workitem-close`，与 `ledger-contract.md` §三 / `integration-standards.md` §八一致。
- R-6 台账参与口径单一权威（F-116）：`integration-standards.md:148`、`verify-standards.md:185`、`ledger-contract.md:37-39` 三处规范口径句降为 `AGENTS-docs.md` §1.8 / `ledger-standards.md` 指针，skill 私有执行面保留。
- R-7 append 渲染链验证闭环（F-140）：对照登记三项要求（commit 前渲染 / 纳入同一次 add / 存量失配对齐）出具验证结论，引用 2026-11-23 五笔 dispatch 提交与现场复核，落迭代 `test-reports/`。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 规范与契约口径相反，读者按规范操作必被 checker 判红；台账体系化收口的主体 |
| R-2 | P1 | 固定落点在布局权威不存在，每轮设计审计标「未定义落点」，下游 update 拿不到合法布局 |
| R-3 | P2 | 双副本随改漂移，规范自称唯一权威而副本仍在 |
| R-4 | P2 | 模态闭集被打破，读者无法按三档判读强度；一行修 |
| R-5 | P2 | 关闭 owner 两说，执行方按任一侧都改不动 |
| R-6 | P2 | 四处副本已实际产出 F-114 漂移，降指针消除漂移源 |
| R-7 | P1 | 单写者链路可靠性验证，零实施但需显式闭环供归档关闭 |

## 判据摘要

- R-1：§1.8 中不再出现「直接更新」「committer = skill」「生命周期写在文件自身」投影化前措辞；新措辞三维度（写入口 / committer / 权威）逐条可读，`check_norms.py` rc=0。
- R-2：:141 分类学含「机器维护固定面」且与白名单条款无矛盾；`layout.dev_notes` 树形图含 `ledger/events/` 与 `raw/manifest.jsonl`；`check_docs.py` rc=0。
- R-3：`governance-standards.md` 内「历史重写 / 审计面 / 只作用于增长面」仅以指针形态出现；§四测量器调用义务保留可读。
- R-4：norms 全仓 `grep '\[可\]'` 零命中；`AGENTS-priority.md:61` 为 `[推荐]` 且语义通读成立。
- R-5：§1.8 枚举含 admit 归口与 close 单件通道，与 `ledger-contract.md:40` 对照无矛盾。
- R-6：三处降指针后通读各节，规范口径句均指针化且执行义务无缺失；`check_skill_contracts.py` rc=0。
- R-7：验证报告含逐项对照表（三项要求 × 现状 × 证据指针），五笔 dispatch 提交 `git show --stat` 均含投影 md，三 checker 现场复跑 rc=0。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（布局声明与随包标准经 `and update` 机械继承） | 否 | 无 |
