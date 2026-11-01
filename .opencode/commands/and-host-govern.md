---
description: "本地执行主机磁盘空间与布局治理（agent 独跑 · 机制闭集 · 自进化建议）：对当前 Windows 主机按「当前 OS catalog ∪ 机器声明」的边界做两件事——清理（`clean`：年龄门 + 删前复验 + deny-list 地板 + 风险档 / 提权门）与迁移（`migrate`：预检 → 搬运 / 改道 → 对账，失败回滚，必须显式指定）；一次运行只执行一个动作，落 result.json / Markdown 报告 / 单行账本 / 建议箱四类产物，建议箱由账本历史派生五类信号但永不参与执行。当用户要求清理本机磁盘垃圾、释放 C 盘空间、清理临时目录 / 包管理器缓存 / 系统更新缓存 / 回收站、把缓存或工作目录迁到其他卷、复核主机治理建议时使用。反触发：远程测试机治理（走 and-machine-manage）、项目环境 / worktree / 分支 / 会话收敛（走 and-env-tidy）、feature 准出与合并（走 and-feature-qualify / and-feature-admit）、分区调整 / 卷管理 / 磁盘扩容、硬件故障或性能调优、普通 git 操作。"
---

按 and-host-govern skill 执行任务。

先加载 and-host-govern skill（用 skill 工具，ID 为 and-host-govern），严格按该 skill 定义的工作流执行；只处理当前本地主机，不跨机器操作。若 skill 缺位，说明原因并停止，不臆断执行。

`action` 默认 `clean`；要迁移 [必须] 显式指定 `migrate`，且目标卷由 catalog 条目的 `destination` 声明，[禁止] 自行假设默认盘。

首轮 [推荐] 以 `report-only` 跑一次并人工复核画像与建议，确认后再用 `apply`。
