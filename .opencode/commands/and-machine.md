---
description: 公共层机器域治理（仅 andops · 用户输入驱动）：对测试机执行【机器供给 / 修复 / 回收】——装机器（runtime+registry → k8s 集群 → 集群验证 → 监控 → buildkit）、把被拆/半装/制品缺失的机器恢复到就绪（含重启自恢复）、以及显式回收（集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收）。回收须用户输入驱动、不自动触发。应用制品（构建镜像预热 / 应用镜像）的生产与清理归应用侧，不在本 skill。反触发：项目侧部署（走项目 deploy/deploy.sh）、目标机 git/worktree（走收口 / 看管三件套）、生产部署（不在范围）。
---

按 and-machine skill 执行任务。

先加载 and-machine skill（用 skill 工具，ID 为 and-machine），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

