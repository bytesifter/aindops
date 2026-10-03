# Design

## Context

当前 and-worktree-governance 的治理标准三处重复（`norms/AGENTS-worktree-governance.md` / `SKILL.md` / `openspec/specs/.../spec.md`），两套权威（规范抽取 vs 以 spec 为准），违反 §六.7 主题单一权威与 §六.3 模态规则；且 skill 运行时依赖项目 norms 与 agents-defaults.yaml，复制到其他项目即因规范缺失卡死。动机见 proposal.md — Why。本设计解决「标准收进 skill 内部后，如何组织文件、默认值怎么内置、引用怎么改向」。

## Goals / Non-Goals

**Goals:**
- 治理标准唯一权威落在 skill 内部 `references/governance-standards.md`，复制即用、自包含闭环
- 默认值（`session_idle_days`、报告目录）内置 skill，执行时可手动输入覆盖，不依赖项目配置
- spec.md 瘦身为采用声明 + 指针，保留 openspec 工作流完整性但不重复正文
- 修复 SHALL 残留与三处重复（§六.3 / §六.7 合规）

**Non-Goals:**
- 不修改 `skills/_shared/` 判定模块逻辑（inventory/gate/classify 只读判定不变，仅标准引用来源变化）
- 不追溯修改 archive/ 历史 change 产物
- 不改变 openspec 体系整体（spec 仍是验收凭证，仅 and-worktree-governance 指针化）

## Decisions

### D1: 标准文件形态 —— `references/governance-standards.md`

将 `norms/AGENTS-worktree-governance.md` 全文迁移至 `skills/and-worktree-governance/references/governance-standards.md`，统一模态为 `[必须]/[禁止]/[推荐]`（清除 SHALL 残留），保留「最后更新 / 版本」元数据。

- **备选**：并入 SKILL.md 正文 → 否决（SKILL.md 变 300+ 行，执行步骤与标准混杂）
- **备选**：收进 spec.md → 否决（spec 不随 skill 分发，且 openspec 体系要求 spec 是验收契约）

### D2: 默认值内置 —— skill 内常量 + 执行时输入覆盖

`session_idle_days`（默认 15）与报告目录（默认 `dev-notes/governance`）作为 skill 内常量写入 `references/governance-standards.md`；SKILL.md 保留现有 `--idle-days` 参数传递能力，执行时用户可手动输入覆盖，不再读取 `agents-defaults.yaml`。

- **备选**：保留 agents-defaults.yaml 作为外部配置 → 否决（复制到其他项目时该文件不存在，仍卡死；违背自包含目标）
- 影响：`norms/agents-defaults.yaml` 的 `worktree_governance` 段移除（skill 不再依赖），或保留但标注「本项目覆盖用」。**采用移除**，彻底解除外部依赖。

### D3: spec 指针化（方案乙）

`openspec/specs/and-worktree-governance/spec.md` 删除 17 条需求正文，替换为「行为标准权威指针」需求：声明本项目采用该 skill，行为标准唯一权威见 skill 内部 `references/governance-standards.md`，spec 不复述行为正文。

- **备选甲**：spec 保留全文 → 否决（与 skill 内部 standards 双份正文，回到多头权威）
- **备选丙**：spec 废弃删除 → 否决（违反 §六.9「specs 只保留 skill 行为契约」，且破坏 openspec 归档工作流）
- 效果：skill 行为变更只维护 skill 内部文件，不产生 spec delta；spec 成为稳定采用声明

### D4: 引用改向

- `AGENTS.md` §二 触发层：移除 `AGENTS-worktree-governance.md` 行，治理标准指向 skill 内部（不列入规范路由表）
- `norms/AGENTS-docs.md` §1.8：`dev-notes/governance/` 子域规则引用改指 skill 内 standards
- `skills/and-worktree-governance/SKILL.md`：权威源声明改指 `references/governance-standards.md`
- `references/norm-extraction.md`：由「运行时抽取外部规范」重写为「skill 内部标准引用说明」

### D5: 副本同步

`.opencode/skills/` 中 `and-worktree-governance/` 与 `_shared/` 同步仓库 `skills/` 源（含新增 standards 文件）。同步是复制动作，不纳入本 change 的规范/契约变更范围。

## Risks / Trade-offs

- **[风险] 规范体检盲区**：治理标准移出 norms/ 后，`and-norm-audit` 不再体检它 → 缓解：standards 保留元数据与模态规范，可作为 skill 内部参考被审计 skill 显式纳入或接受盲区（治理标准属 skill 私有，非横切规范）
- **[风险] spec 指针化后 verify 粒度下降**：`openspec verify-change` 对照 spec 验证时，指针声明可验证性弱于 17 条需求 → 缓解：行为验证职责转移到 skill 内部 standards（AI 运行时对照执行），spec 仅作采用凭证
- **[风险] 双源同步遗漏**：`.opencode/skills/` 副本与仓库源可能再次漂移（本次已手动同步）→ 缓解：本 change 将同步列为明确任务；后续建议引入同步检查机制（非本 change 范围，记 Open Questions）
- **[权衡] agents-defaults.yaml 移除 worktree_governance 段**：该段是「默认值权威源」的既有约定（§六.5），治理默认值撤出后该文件不再承载治理配置 → 可接受，因 skill 自包含后项目级治理配置无存在必要

## Migration Plan

1. 新建 `references/governance-standards.md`（迁移规范全文 + 清 SHALL + 内置默认值常量）
2. 重写 SKILL.md 权威源声明与默认值来源
3. 重写 norm-extraction.md
4. 删除 `norms/AGENTS-worktree-governance.md`；更新 AGENTS.md §二、AGENTS-docs.md §1.8
5. 移除 agents-defaults.yaml §worktree_governance 段
6. 指针化 openspec/specs/.../spec.md（应用本 change delta）
7. 同步 .opencode/skills/ 副本
8. 验证：openspec validate --all 全绿；grep 无 AGENTS-worktree-governance 残留引用（历史报告与 archive 除外）；skill 在无 norms/agents-defaults.yaml 的空项目目录可执行（dry-run 验证）

## Open Questions

- **副本同步机制**：`.opencode/skills/` 与 `skills/` 的同步目前靠手动，是否引入自动化/检查（如 skill 加载时版本校验）？可在后续单独 change 处理，不影响本 change 落地。
