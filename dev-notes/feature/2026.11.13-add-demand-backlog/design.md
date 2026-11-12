# 迭代技术方案：add-demand-backlog

受众面声明（`norms/AGENTS-writing.md` §11.1）：机器读面 = 骨架各节（门禁机械读取）；人读面 = 正文；交接面 = 无。

- 分支：feature/add-demand-backlog
- 批次：2026.11.13

## 背景与约束

- 问题台账 `dev-notes/issues.md` 已有「单文件两段式 + 最小 checker + master 侧单写者」结构先例（`check_issue_ledger.py`）；迭代 `R-x` 编号被三件套门禁判据占用（每迭代重起）。
- `docs/roadmap.md` 被约 250 处引用（活跃面约 10 处，其余为归档与历史快照）；改名必须保 git 历史且不留悬挂引用中间态。
- openspec 本仓不设 specs（`AGENTS.md` §六.9）：change 走 skip_specs。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 台账落点 `dev-notes/backlog.md`，两段式（开放表 + 索引段） | 与 issues.md 同构，常驻页例外条款从一处扩两处；`requirements.md` 同名必混 | 放 `docs/` 下（参照系不承载过程状态）与 `openspec/changes/`（无常驻语义）均弃 |
| D2 | 编号 `D-xx`：与 `R-x`（迭代内）、`F-xx`（问题）三套分域 | 复用 `R-xx` 会撞三件套门禁判据语义 | `REQ-xx` 冗长，弃 |
| D3 | 单写者为位置约束（[禁止] feature worktree 修改 backlog.md） | 需求登记时机随时、无常态化执行 skill，写者约束落「场地」而非「特定 skill」 | issues.md 的「master 侧特定 skill 单写者」不适用（登记时机不同） |
| D4 | 改名 `git mv` + 全部活跃引用面同一提交改指 | 任意提交前缀回滚不留悬挂引用；rename 相似度保历史 | 分开提交会产生中间态悬挂 |
| D5 | checker 独立脚本 + pytest 配套（先例 `check_issue_ledger.py`，TDD 先红后绿） | 与 issues 台账守卫同强度；独立脚本可被门禁按绝对路径复用 | 并入 check_norms.py 会混淆「规范一致性」与「台账结构」两类判据 |

## 关键取舍

- 状态闭集取五态（开放表三态 + 索引段已交付 / 已拒绝），比问题台账多「已拒绝」：需求可被否决且拒绝是履历的一部分（探索确认）；代价是 checker 多一类行校验。
- `D-01..D-05` 初始行证据锚定 charter §六「半建 / 未建」（不锚 §七——迁出后 §七是指针，锚 §六 持久稳定）。
- systest / e2e 显式豁免：本轮零入口、零部署脚本、零运行时改动，契约矩阵与部署域全动词链的对象未变（表态留痕于 test-plan）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
