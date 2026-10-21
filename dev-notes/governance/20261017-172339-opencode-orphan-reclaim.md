# OpenCode 孤儿记录一次性补救报告 20261017-172339

- 时间：2026-10-17T17:23:40
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 动作：停 OpenCode 服务 → 只删空目录 → 起服务（**记录由 OpenCode 自动回收**）
- 更正（2026-10-17 事后）：本报告系工具**旧版**产出，其中「清 worktree/project 记录」与「备份」两项**均未生效 / 不需要**——当时的 DB 删除因路径分隔符不符而删 0 行；记录实际由 OpenCode 在服务启动后按「目录不存在」自动回收（worktree 行 37 → 10）。DB 备份文件虽已生成但**未被使用**，可自行删除。

## 总览

- 计划可处置（purge）：30
- 实删目录：30；跳过（非空）：0
- 记录回收：**由 OpenCode 自动完成**（worktree 行 37 → 10）；本工具**未写 DB**（旧版的 DB 删除实为 0 行 no-op）
- 保留（keep，被活跃/当前会话落点引用）：2 ['misty-cactus', 'gentle-nebula']

## 结果

- 已删：quiet-squid-2
- 已删：silent-circuit
- 已删：nimble-sailor
- 已删：crisp-lagoon
- 已删：curious-tiger
- 已删：swift-eagle
- 已删：misty-knight
- 已删：curious-cactus
- 已删：playful-island
- 已删：misty-nebula
- 已删：mighty-nebula
- 已删：clever-panda
- 已删：sunny-pixel
- 已删：silent-cabin
- 已删：neon-squid
- 已删：tidy-star
- 已删：curious-island
- 已删：stellar-harbor
- 已删：playful-panda
- 已删：mighty-star
- 已删：proud-panda
- 已删：witty-moon
- 已删：hidden-island
- 已删：witty-engine
- 已删：swift-harbor
- 已删：quiet-wolf
- 已删：calm-forest
- 已删：quiet-squid
- 已删：proud-tiger
- 已删：glowing-circuit

## 复验（服务重启后执行）

- `python scripts/opencode-orphan-reclaim/reclaim.py verify --repo .`（会自动等记录对账稳定）
  → 实测：孤儿(purge) **0**、keep **2**（misty-cactus / gentle-nebula）；`GET /api/worktree` 已不含已删目录。
