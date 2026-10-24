# Proposal

## Why

部署契约（`norms/AGENTS-deploy.md` §三）对 `build` / `up` / `warm` 等长动作只定义了退出码与结果读面，执行期输出行为完全空白：入口从头静默到尾是**合规的**，消费方（收口 / 准入 skill）驱动长动作时也就没有任何标准的驱动方式。实际会话中，一次数分钟的构建全无反馈，人以为业务中断；前台盲等还受执行环境前台超时（约 2 分钟）约束，长构建必然被掐断或被迫各处临时后台化。拉通整条部署链看（code → worktree → build → tag → up → ns/host → test → recycle），七个环节中对象态观测六段齐备，过程态观测恰好缺 build / up 两段——本 change 补上这最后一环。

## What Changes

- `norms/AGENTS-deploy.md` §三 新增 **3.1 执行读面（长动作可观测）**：
  - **入口义务**：长动作执行期间向 stderr 持续输出进度或心跳，全静默不得超过阈值（默认值引用 `agents-defaults.yaml`）；存活由入口自身保证（如看门狗心跳），与内层构建工具的输出行为解耦；进度与提示一律走 stderr（对齐 andops-cli 先例）；[禁止] 将进度重定向进文件而终端零输出。
  - **消费方义务**（三分）：全量落盘（[必须] 落于目标机一次性域 §五，文件名 [推荐] 含分支以保证并行产物可区分）；周期采样并向会话**转述摘要**（存活 + 行数增量 + 阶段），[禁止] 前台盲等、[禁止] 将长动作全量输出灌入会话上下文；失败 / 完成时取日志尾部片段诊断。
  - **强度分档**：存活（不得全静默）为硬约束；阶段信息量（step N/M 等）为 `[推荐]`。
  - **非目标**（写明，防膨胀）：不定义结构化进度格式；L2 细节自由；构建日志永久回放不在此节（留存等级已由 §五 一次性域与 AGENTS-test 证据体系划定）；执行中断的信号处理语义不在此节；**跨用户同分支身份碰撞缺口**（ns 派生式无 owner 分量）记为命名缺口，留待独立 change。
- `norms/agents-defaults.yaml` 新增 `deploy:` 段与 `progress_heartbeat_seconds` 默认值（阈值属可迭代默认值，依 AGENTS.md §六.5 分离）。
- `norms/AGENTS-glossary.md` 新增「执行读面」术语行（与既有「观测面（D3）」划清界限）。
- 明确**不改**：`skills/` 全部（规范为单一权威，skill 标准均指针引用，§六.7）；`and-env-ready` 体检项（静态检查无法验证运行时输出行为，依 AGENTS.md §六.8 Q2 裁决）；`openspec/specs/`（规范文档变更，依 AGENTS.md §六.9 走 `skip_specs`）。

## Capabilities

### New Capabilities

- 无——本变更为**规范文档变更**（AGENTS-*.md 与默认值文件），不产生新的系统行为契约，依 `../AGENTS.md` §六.9 走 `skip_specs`（已在 `.openspec.yaml` 声明）。

### Modified Capabilities

- 无——同上；`openspec/specs/` 只保留 skill 行为契约，本 change 不触碰任何 skill 行为。

## Impact

- **直接改动**：`norms/AGENTS-deploy.md`（3.4 → 3.5）、`norms/agents-defaults.yaml`（新增 `deploy:` 段）、`norms/AGENTS-glossary.md`（0.7 → 0.8）。
- **下游适配（不在本 change 内）**：各项目仓的 `deploy/deploy.sh` 按新条款自查适配——若现实现已向 stderr 输出构建日志，则为锁定既成事实；若全量重定向进文件，则为纠偏改造。属各项目仓库的后续工作。
- **消费方 skill**：无需改动；`and-feature-qualify` / `and-feature-admit` 等的验证标准均指针引用 AGENTS-deploy.md，规范生效即自动覆盖。
- ** enforcement**：违反代价中等（AGENTS.md §六.8 Q2），规范文本即执行，`and-norm-audit` 语义审计兜底；无静态检查器。
