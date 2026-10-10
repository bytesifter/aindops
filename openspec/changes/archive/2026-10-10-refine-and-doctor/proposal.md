# Proposal

## Why

未归档的 `add-and-doctor` 把"环境就绪"一股脑塞进 and-doctor：诊断阶梯 L0–L6 混了**三种对象**——配置（`.opencode`）/ 环境（部署环境）/ 机器（底座）。其中 L4 直接去**审 `deploy/*` 实现**、L5/L6 属环境/机器。后果：**对象边界不清**（同一表面多处判）、**诊断偏机械**（阶梯全是存在性 / 键 / 词）、**修复缺实体**（"引导配置完成"只写在标准里，`check.sh` 是只读的）。而且"环境是否适用"靠 `has_runtime` **存在性推断**，缺一个**不可推断的项目声明**（缺入口既可能是漏配、也可能是本就不需要环境，无法区分）。

## What Changes

- **and-doctor 收敛到配置层（`.opencode` 声明面）**：只诊断**配置**（工具面 / 指针 / 声明面 / 机器声明面），只**智能修复配置**。取消 `deploy/*` 审计（原 L4）；执行前置 / 运行时（原 L5/L6）归**环境 / 机器**，不再属本 skill。
- **智能修复**（替代"代跑 `and update`"）：AI 生成 / 修正 `.opencode` 声明（经确认 · 幂等 · **复检为绿**）。机械安装仍归 `and` CLI、机器写仍归 `and-machine`。
- **新增环境适用性声明 `env`**（`.opencode/andops.yaml`）：`auto`（默认，按标准入口推断）/ `skip`（本项目无环境层）。and-doctor 诊 / 修它。
- **ops 三件套读取 `env`**：据此决定环境层是否适用（替代存在性推断）；`skip` → 记「不适用（已声明）」。
- **非目标**：ops 的"环境诊断能力化"（另起 change）、`and-machine`、`deploy/*` 实现、**规范正文（按用户指示本轮搁置，另计）**。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无 —— 本 change 为 skill 行为（`references/`）与项目声明约定变更；各 skill spec 均为"采用声明 + 指针"，其自身规则为"行为正文变更不产生 spec delta"，故设 `skip_specs: true`。`and-doctor` 目前尚无主 spec——见 design「与 add-and-doctor 的关系」。）

## Impact

- `skills/and-doctor/`（`SKILL.md` + `references/doctor-standards.md` + `scripts/checks/check.sh`）：收敛诊断面、加智能修复、加 `env` 诊 / 修。
- `.opencode/andops.yaml` 与 `cli/templates/andops.yaml.template`：新增 `env` 声明。
- `skills/and-qualify|and-admit|and-tidy/references/*`：读取 `env`。
- **未归档的 `add-and-doctor`** 的 spec delta 枚举了 L0–L6，与本次收敛冲突 → 归档前需对账（见 design）。
- 规范正文（`norms/AGENTS-*.md`）本轮不动（滞后，另计）。
