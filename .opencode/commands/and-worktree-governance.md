---
description: 项目级 worktree 治理（单 skill，AI 自主执行，双信号模型）：以项目（projectID）为治理锚点，一次盘点关联 openspec change / worktree / 功能分支 / 会话（含 time_updated），先出项目总览（看清：做到哪/做完没/合并没/会话闲没闲）再快速处理——固化无条件（有可固化内容每次治理就固化，含游离态落分支）→ 合并门禁自动执行（pending_merge 门禁过即 feature→master 合并，未过记未合并原因；检查在 feature worktree 侧执行）→ 代码终端态清理（已合并+干净+change 完成态，git 状态足够不等会话）→ 会话闲置回收（>15 天删会话，含 master 非当前会话与游离会话的纯会话回收——仅删会话、豁免先固化、当前会话 id 级保护；对话内容 git 不可见故以闲置时间为代理）；change 状态门控分支（in-progress 不清理）；git 拒绝即停，治理报告落盘；标准随 skill 内部权威文件（references/governance-standards.md）。当用户要求治理/看清项目 worktree 状态、收尾固化、自动合并已完备 change、回收残留与过期会话、快速对齐并行迭代时使用。反触发：worktree 创建（opencode 内置）、合并冲突解法（人工介入）、普通 git 操作。
---

按 and-worktree-governance skill 执行任务。

先加载 and-worktree-governance skill（用 skill 工具，ID 为 and-worktree-governance），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

