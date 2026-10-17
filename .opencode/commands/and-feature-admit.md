---
description: master 侧准入收口（执行入口=master worktree，唯一合并 / 归档 / 收口主干结构的 skill）：对已准出、已推送的 feature 分支执行准入闭环——合并门禁判定（消费 and-feature-qualify 产出的 test-reports 与 test-plans，档位分治 + G3）、feature→master 合并（--no-ff）、变更归档、master 收口提交与发布（仅本次产物）、master 集成验证（部署 master + 完整测试）。当需要把已准出分支并入主干并归档 change 时使用。反触发：feature 侧准出（走 and-feature-qualify）、环境看管与游离态固化 + 会话回收（走 and-env-tidy）、普通 git 操作。
---

按 and-feature-admit skill 执行任务。

先加载 and-feature-admit skill（用 skill 工具，ID 为 and-feature-admit），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

