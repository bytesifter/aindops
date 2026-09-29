# Design

## Context

本 change 将 AndOps 仓库根目录散落的 15 个 `AGENTS-*.md` + `agents-defaults.yaml` 收拢到 `norms/` 子目录。动机见 proposal.md - Why。核心事实（已核实）：opencode V2 只发现项目根的 `AGENTS.md`（不发现 AGENTS-*.md）；所有 skill（and-norm-audit 等 5 个）都以项目根 `AGENTS.md` 为唯一入口、不写死规范文件名/路径——因此规范文件移入子目录不影响 skill 行为契约。

## Goals / Non-Goals

**Goals:**
- 根目录只保留 `AGENTS.md`（路由表 + 唯一入口），结构清晰
- 规范正文（AGENTS-*.md）与默认值（agents-defaults.yaml）收拢到 `norms/`
- skill 行为契约零改动

**Non-Goals:**
- 不改 AGENTS.md 本身的位置（opencode 硬约束，必须留根）
- 不改 skill 逻辑、cli、docs、openspec spec
- 不改历史 change 中的路径引用

## Decisions

### D1 目录名：norms/

**决策**：新目录名为 `norms/`，承载 `AGENTS-*.md` 与 `agents-defaults.yaml`。

**理由**：规范正文是"团队规范（norms）"，语义清晰；与 `skills/`（实现）、`openspec/`（治理）、`docs/`（文档）区分。

**备选**：`rules/`（偏代码规则）、`specs/`（与 openspec/specs 混淆）、`agents/`（与 opencode 概念混淆）——均否决。

### D2 移动方式：git mv + 批量替换引用

**决策**：`git mv` 移动 15 个 AGENTS-*.md + agents-defaults.yaml → norms/；随后批量更新：
- 根 `AGENTS.md` 路由表：`./AGENTS-x.md` → `./norms/AGENTS-x.md`、`./agents-defaults.yaml` → `./norms/agents-defaults.yaml`
- 各规范文件内部交叉引用：`./AGENTS-y.md` → `./norms/AGENTS-y.md`（§六.4 格式）

**理由**：git mv 保留历史；批量替换（脚本或逐个）确保引用一致；规范文件内容除引用外不变。

### D3 skill 与 cli 零改动

**决策**：不修改 skill 逻辑与 cli 模板。

**理由**：已核实 skill 全部经项目根 AGENTS.md 定位规范（"不假设任何具体规范文件名"），AGENTS.md 路由表更新后自动跟随；cli 模板 AGENTS.md.template 指向根 AGENTS.md（不变）。

## Risks / Trade-offs

- [交叉引用遗漏导致规范内断链] → tasks 含全文扫描验证：grep `./AGENTS-` 确认全部为 `./norms/AGENTS-`
- [外部项目直接引用 AGENTS-*.md 路径失效] → 正常用法应经 AGENTS.md 入口；README 迁移说明提示
- [opencode 不加载 norms/ 下文件，agent 需靠路由表指引] → 这是设计预期：AGENTS-*.md 本就不应被自动加载，按需读取

## Migration Plan

1. apply：git mv 文件 → norms/，更新路由表与交叉引用，README 迁移说明
2. 验证：根目录只剩 AGENTS.md + README + cli/ skills/ docs/ openspec/；grep 无 `./AGENTS-` 裸引用；skill 实测跑通（经 AGENTS.md 定位）
3. 归档本 change（skip_specs 不建 spec）
4. 回滚：git mv 可逆

## Open Questions

无——目录名（norms/）、移动范围、skill/cli 不动均已确认。

## 归档时现状记录（2026-09-29）

本 change 的物理工作已于 `3512f6b` 在 master 完成（15 个 `AGENTS-*.md` + `agents-defaults.yaml` 移入 `norms/`、路由表与交叉引用更新、根目录仅留 `AGENTS.md`）。tasks.md 勾选在归档时补记。

归档时 norms/ 实际为 11 个文件（10 个 `AGENTS-*.md` + 1 个 `agents-defaults.yaml`），与 proposal「15 个」存在偏差，成因是后续两个 change 的独立演进（非本 change 动作）：

- `consolidate-language-norms`（6c80e0d）：合并 7 个语言专项规范（comments/go/java/java-spring-cloud/python/ts/ts-vue）进 `AGENTS-code.md`，15 → 8 个 `AGENTS-*.md`
- norms 迭代（717523a）：新增 `AGENTS-test.md`，8 → 10 个 `AGENTS-*.md`

本 change 的目录收拢动作本身不受影响：`norms/` 存在、根目录仅留 `AGENTS.md`、引用全部带 `norms/` 前缀（已 grep 验证）。
