# 治理规范抽取说明（and-worktree-governance 运行时规范驱动）

本文件说明 skill 如何运行时抽取治理规范，供 AI 引用核对。

## 抽取链

```
项目根 AGENTS.md（规范体系路由表）
  -> §二 触发层 定位 ./norms/AGENTS-worktree-governance.md
     -> 抽取治理标准：
        - 对象状态机（§三）：Change/Branch/Worktree/Session 四对象到最终态
        - change 状态门控（§四）：in-progress 不清理
        - 清理标准（§二）：已合并 master 或游离纯残留 + 工作区干净 + 无活跃会话
        - 固化标准（§三）：游离/feature + 无活跃会话 + 有未提交工作；落分支为核心动作
        - 合并边界（§五）：feature→master 是审核能力，治理只标注待合并
        - 停止纪律（§五）：git 拒绝 / 合并冲突 / 规范未覆盖 / 显式中断
        - 报告要求（§六）：项目总览 + 动作结果
  -> 数据源：openspec `list --json`（change 名称与状态，盘点模块已取）
  -> 默认值：./norms/agents-defaults.yaml §worktree_governance（报告目录 reports_dir、会话闲置 session_idle_days）
```

## 抽取规则

- 治理开始前 SHALL 先抽取治理规范；抽取失败或规范缺失 → 停下报告"治理规范缺失"，不臆断标准。
- 处置判定遵循**双信号模型**：代码对象（分支/worktree）按 git 状态（已合并+干净=终端态）；会话对象按 `session_idle_days` 闲置时间（time_updated 距今 > 阈值 = 过期）。`session_idle_days` 从 agents-defaults.yaml 读取并经 `--idle-days` 传入 classify。
- 固化无条件：有可固化内容（未提交工作/游离未入主干提交）即固化，不等会话过期或 change 状态。
- 孤儿对象（无 change 关联）按代码状态判定（已合并=完成可清理，未合并=待合并保留）；会话仍按闲置单独判定。
- 规范与 skill 行为契约（`openspec/specs/and-worktree-governance`）冲突时，以 spec 为准，冲突点反馈团队修订。

## 版本记录

- 2026-09-28：初版
- 2026-09-28：项目锚点改造（对象状态机、change 门控、合并边界、openspec 数据源）
