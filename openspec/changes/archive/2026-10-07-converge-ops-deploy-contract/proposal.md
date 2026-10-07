# Proposal

## Why

收口与看管三件套（`and-qualify` / `and-admit` / `and-tidy`）的部署驱动依赖一个"项目声明面"（`.opencode/andops.yaml`）。但该声明面**声明了 11 个字段、技能实际只读 2 个**（`deploy.entry` 与 `skills.and-tidy.idle_days`），其余 9 个是无人消费的死声明；且它是"AI 当文本读"的软约定，无解析、无强制，成本远大于收益。

现实印证了这层脱节：在 myagent 里跑 skill 时，项目没有 `andops.yaml`，部署被直接跳过（报告记「未声明部署入口」）；目标机 `/root/myagent` 甚至不是 git 仓库、只是一份旧快照。**skill 承诺"部署当前分支去验证"，却既不认识项目的部署能力（能力躺在 `deploy/` 目录里，无人识别），也无法判断目标环境是否就绪**——只能含糊地记「部署失败」或「未执行」。

本次把声明面收敛到**唯一不可推断的项目事实**（活跃环境），其余能力改由 skill **识别标准部署入口**获得；并补上"未就绪"的主动判定与提示，同时把分支生命终点的**清理与审计职责摆正**。

## What Changes

- **声明面瘦身（BREAKING）**：`.opencode/andops.yaml` 从 11 个字段（`deploy.{entry,clean}`、`env.{seed_source,default_env}`、`test.*`、`skills.*`）收敛为**单一 `active`**（活跃测试节点）。去掉的字段中，无消费方的直接删除；有效信息改由标准入口与规范承接。
- **标准部署入口**：约定项目部署能力位于固定路径 `deploy/deploy.sh`；skill 经入口的 `--help` / `usage` 识别动词集，并 `[必须]` 支持一个**机器可读的就绪读面**（`check`，`--json`，非零即未就绪）。README 不作能力契约。
- **git 级接口**：skill 部署时只传 `--env <active> --seed <当前分支>`（git 级身份）；`[禁止]` skill 自行 clone / 初始化 / 搬运源码 / 诊断环境——"以该 ref 构建并部署"归入口。
- **主动就绪判定（ensure-ready）**：驱动部署前先探入口就绪读面；未就绪 → 驱动入口 `init`（幂等安全动作）；入口不会自举 → 提示（记原因），环境层测试记「未执行」。
- **未就绪三态归位**：① 未声明（无 `deploy/` 或缺 `active`）→ 提示；② 未就绪 → 主动判定 + 驱动 + 提示；③ 无运行时（缺 bash/ssh）→ 记账 + 提示换机。三者复用既有三态出口（执行 / 不适用 / 阻塞），不新增流程。
- **清理职责摆正**：`and-admit` 合并后 `[必须]` 回收派生 ns **并删除该 feature 的 worktree 与分支**（分支生命终点）并核查结果；`and-tidy` 从"清理者"转为**审计 + 兜底**（核查 `and-admit` 应删对象是否真删、ns 是否回收；发现残留则兜底清理）。
- **非目标（项目侧兑现，另仓）**：入口实现"目标机自举 clone / per-seed 构建隔离 / 按 revision 打镜像 tag"属项目（myagent）的部署能力，不在本 change。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——本仓库约定：skill 行为正文在 `references/`，行为变更不产生 spec delta。本 change 为 skill 行为 + 项目声明面收敛，`skip_specs: true`；与 `restructure-closeout-skills` / `converge-ops-skill-contracts` 先例一致。）

## Impact

- **声明面**：`.opencode/andops.yaml`（收敛为 `active` 单字段）
- **共享契约**：`skills/_shared/references/deploy-contract.md`（标准入口 / git 级接口 / 就绪读面 / 未就绪三态 / ns 与 worktree 清理归属）
- **skill**：`skills/and-qualify/`（`SKILL.md` + `references/verify-standards.md`）、`skills/and-admit/`（`SKILL.md` + `references/integration-standards.md`）、`skills/and-tidy/`（`SKILL.md` + `references/governance-standards.md`）
- **副本同步**：`.opencode/skills/**`（与 `skills/**` 逐行一致）
- **文档**：`docs/ops-skills-manual.md`（部署三态 / 就绪与清理口径对齐）
- **跨仓依赖（非本 change）**：myagent 的入口自举与构建隔离能力
- **不动**：`openspec/changes/archive/**`、`articles/**`、`dev-notes/**` 历史
