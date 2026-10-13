# Proposal

## Why

`norms/AGENTS-deploy.md` §二/§三 已规定入口在**被部署分支的目标机 git worktree** 内**本地执行**（myagent 侧由 `migrate-myagent-deploy-entry` 落地，提交 `1b50fd9`），但 `and-readiness` 的就绪面仍停在旧模型：在**技能所在机器**驱动入口，并把入口 `check --json` 的**整条退出码**当成「目标机就绪」。由此三处失配：

- **取数位置**：入口本地化后，驱动它需要**目标机**的工具链与凭据。开发机上入口常在**加载配置期**即失败（例：myagent 因本机缺 `age` 而 `die`），连 JSON 都产出不了。`norms/AGENTS-deploy.md` §七 本已定义此态（③ 无运行时），但其触发条件写作「缺 ssh」（旧 ssh 驱动模型的遗留），且 skill 未实现之。
- **判据口径**：`readiness-standards.md` §二 与 `check.sh` 以「入口 `check` 退出码为 0」为绿。而入口 `check` 是**环境级**读数（含应用层与镜像），未部署时会被误判为「机器未就绪」；同时 spec 中「机器（**目标机就绪**）」的措辞承诺了一个 skill 无法从跨仓缝上取得的语义。
- **措辞误导**：`check.sh` 把「**本机**缺凭据 / 工具链」（位置态）也写成「机器未就绪」（真红），把位置问题与就绪问题混为一谈。

**Why now**：入口本地化已落地，规范 §七③ 已存在但触发条件 stale；不修则下游项目 `and update` 后，`and-readiness` 的就绪面会持续误报（开发机上恒红、目标机上未部署时误红）。

## What Changes

- **口径归正（决策 A：就绪面 = 环境就绪）**：明确并统一 and-readiness 就绪面的判据 = 入口 `check --json` **退出码**（**环境级**，含应用层与镜像），**不再**承诺「机器底座就绪」；spec 与 `readiness-standards.md` 措辞随之对齐。机器底座就绪的权威仍在 `and-machine`（机器域），本 skill 只读、不判。
- **位置态归位（落实规范 §七③）**：skill 补齐「无运行时 / 位置态」——执行机非目标机（缺目标机工具链 / 凭据）时，就绪面判 **SKIP + 原因 + 引导**（「须在目标机 worktree 内执行」），而非 FAIL「机器未就绪」。
- **规范 §七 更新**：③ 的触发条件由「缺 ssh」改为与新执行模型一致的口径（执行机非目标机、缺目标机工具链 / 凭据）；② 的「含凭据缺失」区分**目标机**缺凭据（真② 未就绪）与**本机**缺凭据（③ 位置态）。
- **文档与脚本同步**：`skills/and-readiness/references/readiness-standards.md` §二/§五、`skills/and-readiness/SKILL.md`、`skills/and-readiness/scripts/checks/check.sh`。
- **非目标（本次明确不做）**：`check.sh` 未消费 `exec-env.local.env` 的 `POSIX_SHELL`、多环境 `--env` 的选择口径、入口 `check` 的「镜像清单全集」读数缺口——均留待单独立项（change 单主题规则见 `norms/AGENTS-openspec.md` §一）。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

- `and-readiness`：「作用对象（宽诊断）」中「机器」面的判据，由「目标机就绪」改为「**环境就绪**（经入口就绪读面 `check --json`）」，并明确「执行机非目标机 → 跳过（位置态）」的口径。

## Impact

- **规范**：`norms/AGENTS-deploy.md` §七（就绪三态）
- **skill**：`skills/and-readiness/SKILL.md`、`skills/and-readiness/references/readiness-standards.md`、`skills/and-readiness/scripts/checks/check.sh`
- **spec**：`openspec/specs/and-readiness/spec.md`（delta：MODIFIED 作用对象 requirement）
- **不涉及**：任何项目仓；入口实现（`deploy/*`）；`and-machine` 机器域
- **下游**：`and init` / `and update` 分发后，下游项目 `and-readiness` 的就绪面语义随之修正

## 校验

- `openspec validate align-readiness-with-entry-local-model`
- `python skills/_shared/tests/check_norms.py`（规范改动一致性）
