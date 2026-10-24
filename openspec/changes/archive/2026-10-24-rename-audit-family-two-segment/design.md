# Design

## Context

12 个现存 skill 中仅 2 个四段名违反 `AGENTS-skill.md` §二 两段字面规则（见 proposal Why）。改名纪律、旧名台账（`norms/retired-names.yaml`）、五面守卫（`check_skill_contracts.py` I1/I2）、residue 守卫均已就位；无在飞 change，§二「在飞 change 旧名引用处置」条款本轮空转。受影响两份 spec 均为指针式采用声明（各 1 条 requirement），内容含 skill 名自引用。

## Goals / Non-Goals

**Goals:**

- 两个 skill 名恢复两段单词形态，审计家族四对象铺满细化链各层（norm / design / upstream / implementation）
- 命名规则恢复全量机械可判（段数 / 段序无需人工判读），为后续「命名守卫」留出前置条件（本 change 不做守卫）
- 五面 + 活跃面旧名一次清零，台账如实反映现行名

**Non-Goals:**

- 不建命名机械守卫、不做动作词闭集（T3/T4，另一条线）
- 不改两个 skill 的行为正文（`references/audit-standards.md`、`lint.py`）、`version`、执行入口语义
- 不处理 `and-env-ready` / `and-env-tidy` 的状态词命名哲学（T2，本轮 scope 外）

## Decisions

- **D1 新名取 `and-design-audit` / `and-upstream-audit`**：对象词沿用两 skill 自述域词（设计文档体系→design；上游引用→upstream）。`design` 与 `implementation` 成设计侧 / 实现侧对偶；`upstream` 沿细化链指向 change 的上游。弃 `and-docs-audit` / `and-change-audit`（对象过宽，与 `and-implementation-audit` 边界混淆）；弃「保持现名 + 规范放宽复合对象段」（段2/段3 语言自相矛盾且使机械检查需动词词表，违 f2b54e3 立规先例）。名字不承载的精确性由 description 承载（现状即如此）。
- **D2 台账更新语义**：`retired-names.yaml` 的 `new` 字段语义是「现行名」而非历史链——既有 `audit-design-system` / `audit-openspec` 两条的 `new` 目标更新为最终名，同时新增 `and-design-system-audit → and-design-audit`、`and-openspec-upstream-audit → and-upstream-audit` 两条（`since` 记本 change 生效日）。历史链由 git 承载，台账只答「这个旧名现在叫什么」。
- **D3 skip_specs 不建 delta**：OpenSpec 的 RENAMED delta 面向 requirement，不表达 capability 目录改名；伪表达不如直接迁移。spec 目录改名属五面标识对齐，行为契约内容不变（指针式），由 I1（五面）+ I2（旧名）确定性验证。规范句按 `../AGENTS.md` §六.9 走 skip_specs。
- **D4 规范句落点与措辞**：`AGENTS-skill.md` §二 命名块内补一行「**对象段 [必须] 为单个词**：[禁止] 对象段内连字符复合；对象概念多层时取最贴切上位词，细节由 description 承载。」模态用方括号（§六.3）；只锁对象段——动作段现状全为单词且规则已有「动作词」定义，不过度立法。
- **D5 次序与终检时机**：feature worktree 内完成目录改名 → 五面对齐 → 交叉引用替换 → 台账更新 → 规范句 → 守卫全绿；按 §二 改名纪律，旧名终检（五面 + I2 + residue）在 merge 及 change 归档**之后**于长期 worktree 复跑——空壳目录与归档写回只在长期 worktree 结构性可见。
- **D6 version 不动**：改名非行为变更；I5 仅对携带对齐行的 spec 校验一致性，指针式 spec（1 requirement）本就无强制对齐行，版本保持现值。

## Risks / Trade-offs

- [目标项目已分发的旧名副本] `.opencode/skills/` 副本在目标项目持旧名，本仓扫描面不含镜像 → 合并后 `and update` 再生；治理报告 / 提交信息写明改名，提醒各项目更新。
- [feature worktree 运行期读旧 skill] 会话运行期读 `.opencode/skills/` 副本 → 验证前 `local_copy_sync` 同步（§五义务），任务列为部署验证前置。
- [旧名肌肉记忆] 人与 AI 会话惯性引用旧名 → I2 全活跃面扫描 + `allow` 清单兜底；两 skill 互为反触发的 description 引用同步替换后由 CLI 重挂。
- [归档写回复活旧名] 归档按 delta 写回 spec，若在飞 change 携带旧名 delta 会复活旧名 → 本轮无在飞 change；merge 后终检兜底（D5）。
- [upstream 语境内依] `and-upstream-audit` 单看不知「谁的上游」 → description 与 spec Purpose 锚定「openspec change 上游引用审计」，家族语境（audit 对象矩阵）辅助消歧。

## Migration Plan

feature worktree 一次提交完成迁移（目录改名 + 引用替换 + 台账 + 规范句）→ 守卫绿 → 准出部署验证 → merge + 归档 → master 侧旧名终检 + `and update` 再生副本。回滚 = revert 单提交 + 台账反向条目（改名未外溢前成本低；合并后目标项目副本再生前旧新并存不冲突）。

## Open Questions

无阻塞项。
