---
description: 公共层机器域治理（仅 andops · 用户输入驱动 · AI-native）：对测试机执行【机器供给 / 修复 / 观测 / 执行】。供给 = 一组带前置条件（pre）与幂等的能力单元，由 AI 拓扑排序收敛到基线；观测（只读）以写地点全集为锚采关系图证据，判定域/owner/机制；执行以【机制闭集 + 不变量地板护栏】的结构化动作（fs/service/package/runtime/cluster/git）落地。判断交 AI（依 base-definition + safety-redlines）。应用制品（构建镜像预热 / 应用镜像）的生产与清理归入口（应用 runtime），不在本 skill。反触发：项目侧部署（走项目 deploy/deploy.sh）、目标机 git/worktree（走收口 / 看管三件套）、生产部署（不在范围）。
---

按 and-machine-manage skill 执行任务。

先加载 and-machine-manage skill（用 skill 工具，ID 为 and-machine-manage），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

