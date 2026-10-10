# Proposal

## Why

`skills/and-machine/references/machine-standards.md` §二 自画一张「三段分工」表，有三个问题：**① 复述规范**（分工的单一权威是 `norms/AGENTS-deploy.md` §二，违反 `../AGENTS.md` §六.7）；**② 版本落后**（runtime 行缺 `warm` / `prune`，无「应用制品 vs 机器制品缓存」之分，术语用旧词）；**③ 三文件口径不一**（norm + `safety-redlines` 已是三方含"应用制品"约束，machine-standards 仍是三方纯表）。另：`and-machine` 的 `machine` 参数默认取 `.opencode/andops.yaml` 的 `active`——它治理 `machines/` 下**所有**机器，不应绑定单一"当前机"。再：`REPO_DIR_ON_TARGET` 是项目派生项（`and-doctor` 明确列为机器面**禁填**），却被 `and-machine/scripts/lib/common.sh`、`ssh.sh` 读取，属跨面泄漏。

## What Changes

- **machine-standards §二 指针化**：删「三段分工」表，改为指针「分工与入口动词的单一权威见 `./norms/AGENTS-deploy.md` §二、§三，本文件不复述」；**保留**「协调顺序」（机器就绪 → 目标机 git worktree → 应用 runtime），因其属机器域定位。
- **§4.3 回收表**："应用镜像清理归应用侧" → "归**入口**（应用制品），经人工确认后"。
- **`machine` 参数显式化**：改为**用户输入驱动**（显式指定；缺省时列出 `machines/*.env` 交用户选择），**不再**默认读 `active`。
- **清除 `REPO_DIR_ON_TARGET` 泄漏**：`and-machine/scripts/lib/**` 不再读取 / 依赖该项目派生键。
- **连带**：`and-machine/SKILL.md` 操作对象 / 参数表同步。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——本仓约定：skill 行为变更只维护在 `references/`，`openspec/specs/and-machine` 保留采用声明与指针；`skip_specs: true`。）

## Impact

- **skill**：`skills/and-machine/references/machine-standards.md`（§二 / §4.3）、`skills/and-machine/SKILL.md`（参数表 / 操作对象）、`skills/and-machine/scripts/lib/common.sh`、`skills/and-machine/scripts/lib/ssh.sh`
- **副本**：`.opencode/skills/and-machine/**`
- **依赖**：`slim-deploy-contract-to-seam`（"应用侧"口径先定为"归入口"）
- **关联**：`converge-config-declaration-face`（active 归机器层；本 change 只做"and-machine 不绑定 active"）
