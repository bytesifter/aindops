# Design

## Context

见 `proposal.md - Why`。现状事实：`machine-standards.md` §二 有独立三段分工表（git / 应用 runtime / 机器供给）且 runtime 行只到 `build / up / ns / 镜像 tag / check / smoke / recycle`；`norms/AGENTS-deploy.md` §二 已含「应用制品」约束子句；`and-doctor/scripts/checks/check.sh` 把 `REPO_DIR_ON_TARGET` 列为机器面**禁填(der)**；`and-machine/scripts/lib/common.sh`、`ssh.sh` 却引用 `REPO_DIR_ON_TARGET`。

## Goals / Non-Goals

**Goals：**
- machine-standards 不复述规范，只留机器域特有内容。
- and-machine 与 `active` 解耦（机器为显式参数）。
- 清除 `REPO_DIR_ON_TARGET` 跨面泄漏。

**Non-Goals：**
- 不改机器供给 / 回收能力面语义。
- 不搬 `active` 的位置（归 `converge-config-declaration-face`）。

## Decisions

### D1 machine-standards §二 指针化（P1）

**决策**：删表，改指针 + 保留协调顺序。
**理由**：分工唯一权威是规范 §二；skill 内部文件只收本域特有。另两个 skill（qualify/admit/tidy）已改用指针，machine 未跟上。
**备选**：保留"机器域视角摘要表"并标注权威（P3）→ 否决（仍会随规范漂移，且 §六.7 要求不复述）。

### D2 `machine` 参数显式（解耦 active）

**决策**：`machine` 由调用者显式传入（用户输入驱动）；缺省列 `machines/*.env` 供选；**不读 `active`**。
**理由**：and-machine 治理**所有**机器，绑定单一"当前机"与职责相悖；且 `active` 的归属在本次治理中要移出 `andops.yaml`（归机器层），与其解耦避免二次改动。
**备选**：保留 `default=active` → 否决。

### D3 清除 `REPO_DIR_ON_TARGET` 泄漏

**决策**：`scripts/lib/**` 去掉对该键的读取 / 依赖。
**理由**：它是项目派生项（and-doctor 明列禁填机器面），且 F0=A1 后作废；机器域读它属跨面泄漏 + 与 and-doctor 自相矛盾。

## Risks / Trade-offs

- [删表后丢失"机器域视角"的可读性] → 保留协调顺序句 + 指针到规范；可读性由规范承担。
- [显式 `machine` 增加调用摩擦] → 缺省列出可选机器，交互上等价。
- [改 `scripts/lib` 影响面] → 仅去掉 REPO_DIR 读取；改后跑 and-machine 自检 / 语法检查。

## Migration Plan

纯文本 + 脚本小改，`git revert`；无数据迁移。
