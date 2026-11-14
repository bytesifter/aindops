# 验证留痕：machine_pinning myagent 真实文本夹具双向验证（Task 3.1）

日期：2026-11-13 · 实现：`skills/_shared/worktree_merge_check.py` `machine_pinning_findings`

## 夹具（myagent `feature/dissolve-toolplatform` 分支真实文本行）

- 负例组（现存合规文本）：`close-qualify-gaps/tasks.md:16`（实测 + 日期）、`add-test-async-handles/design.md:83`（实测 + 日期）、`add-test-async-handles/tasks.md:4` 与 `:41`（「101 轮」轮次指称）
- 正例组（提案时代旧措辞）：`目标机 = 101`（指令式）；`在 101 上探内容源可达性`（同行无机器关键词——提案原话的机械漏报例）

## 输出（`machine_pinning_findings` 直调，judge 集成路径由单测覆盖）

- 负例组 4 处全部产条目：2 条 `dated=true`（历史事实形态，assess §四 `machine_pinning_judgment` 从宽）、2 条 `dated=false`（轮次指称——机械如实出信号，语义层判「条目 ≠ 违规」）
- 正例组：「目标机 = 101」产条目 `dated=false`（将提示改写）；「在 101 上探内容源可达性」**不产条目**（同行无机器关键词——机械不越权，语义面兜底）
- `exempted_changes` 为空（夹具 change 名均不含 machine / rebind / repoint）

## 结论

与 design D5 双向验收一致：现存「历史事实 + 日期」表述不被判违规（dated 从宽 / 轮次指称交语义层）；旧指令式措辞被信号捕获。单测面：merge_check 全量 109 passed + assess 映射 3 passed。

> 归位说明：活跃迭代目录尚未建立（迭代三件套由 and-feature-qualify 编排），本留痕暂存 change 工作台，qualify 收口时引用 / 归位至迭代 `test-reports/`。
