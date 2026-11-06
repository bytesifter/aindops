---
description: 本地 agent 开发环境治理（仅本仓 · agent 独跑 · 机制闭集 · 自进化建议）：对当前 Windows 主机按「当前 OS catalog ∪ 机器声明」的边界做两件事——清理（`clean`：年龄门 + 删前复验 + 应用状态回收）与迁移（`migrate`：预检 → 搬运 / 改道 → 对账，失败回滚，必须显式指定）；清理既管文件路径也管 agent 应用的持久状态（项目档案 / worktree 注册表 / 孤儿会话 / 数据库备份，经 `app-reclaim` 适配器执行并产出回滚脚本）；两动作共用 deny-list 地板与风险档 / 提权门；一次运行只执行一个动作，落 result.json / Markdown 报告 / 单行账本 / 建议箱四类产物，建议箱由账本历史派生六类信号（含孤儿候选 `orphan-app`）但永不参与执行。当用户要求清理本机磁盘垃圾、释放 C 盘空间、清理临时目录 / 包管理器缓存 / 系统更新缓存 / 回收站、清理 agent 应用历史状态（如 opencode 项目档案 / worktree 注册表）、把缓存或工作目录迁到其他卷、复核主机治理建议时使用。反触发：远程测试机治理（走 and-machine-manage）、项目环境 / worktree / 分支 / 会话收敛（走 and-env-tidy）、feature 准出与合并（走 and-feature-qualify / and-feature-admit）、分区调整 / 卷管理 / 磁盘扩容、硬件故障或性能调优、普通 git 操作。
---

按 and-localenv-govern skill 执行任务。

先加载 and-localenv-govern skill（用 skill 工具，ID 为 and-localenv-govern），严格按该 skill 定义的工作流执行；若 skill 缺位，说明原因并停止，不臆断执行。

