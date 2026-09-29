# Design

## Context

`openspec archive` 的副作用：change 移至 `archive/` + **spec delta 合并进主 spec**（`openspec/specs/`）。feature worktree 上归档使主 spec 变更只存在于 feature 短命分支——未合入 master 时其他人（从 master 拉）的 spec 是旧版（分叉），feature 被回收（§5.3 + and-worktree-governance）时 spec 变更丢失。归档是内置 openspec skill，`openspec/specs/` 无其行为契约。动机与范围见 proposal.md。

## Goals / Non-Goals

**Goals:**

- 规则成文：归档（含 spec 合并）仅在 master 分支执行
- 钩子接入：`AGENTS-openspec.md` §二 archive 阶段检查表新增一项
- 落点收敛：openspec 工作流规则留在 openspec 规范，不混入 `AGENTS-project.md`

**Non-Goals:**

- 不改 `AGENTS-project.md`（避免通用开发规范臃肿）
- 不涉及自定义 skill 行为契约（归档为内置 skill，无 spec delta）
- 不处理已在 feature 上归档的 4 个历史 change（合入 master 时 spec 变更随之进入，无返工）

## Decisions

### D1 落点：规则正文 + 钩子全部在 AGENTS-openspec.md

- **§五「归档时机」**（新节，规则正文）：[必须] 归档在 master 分支执行；[禁止] feature worktree 归档，合入 master 后再归档
- **§二 archive 钩子表加一行**：`| 归档前 | 当前 worktree 处于 master 分支 | ./norms/AGENTS-openspec.md §五 |`

**理由**：归档时机本质是 openspec 工作流约束（spec 单一真相的时点），非分支管理主题；`AGENTS-project.md` 已是全体系最大规范（~325 行），openspec 规则混入会加重臃肿。§二 钩子表已有自引用先例（propose 阶段「config.yaml context」依据列指向本文件 §3.1），「钩子指向本文件正文」符合既有模式。

**备选**：正文落 `AGENTS-project.md` §5.3——否决（openspec 工作流规则混入通用开发规范，主题错位）。

### D2 硬检查而非软约束

归档钩子与现有 4 行检查同级（均为「归档前必须完成」），违反（在 feature 上执行归档）即未通过检查 → 暂停归档，转 master worktree 执行。

**理由**：feature 上归档的后果（spec 分叉/丢失）是确定性的，不是偏好问题；硬检查与 §二「执行 openspec skill 时必须在对应阶段完成检查」的既有语义一致。

### D3 与分支管理规范的关系（不重复）

§5.3 分支管理已有「feature 合并 master 后即回收」的生命周期；本规则是「归档时点」的 openspec 操作约束，两者互补不重复（§六.7 主题单一权威不冲突——归档时机在 openspec.md 单一定义，§5.3 不涉及）。

## Risks / Trade-offs

- **[风险] 用户在 feature worktree 上已归档的 change 无法补救** → 缓解：非本 change 范围；4 个历史 change 合入 master 时 spec 变更随之进入，不丢
- **[风险] 归档必须切到 master worktree 增加操作成本** → 缓解：master worktree 常驻（D:/code/andops），归档前 `git switch` 成本低；硬检查的收益（spec 单一真相）大于成本
- **[风险] 钩子表「依据」指向本文件 §五，自引用是否自洽** → 缓解：已有 §3.1 自引用先例，模式成立

## Migration Plan

apply 落地：`AGENTS-openspec.md` 新增 §五（含版本 2.5 更新）→ §二 archive 表加一行 → 验证。归档（本 change 也须遵守新规则——在 master 执行）。无部署 / 回滚。

## Open Questions

无。历史已归档 change 的处理已记录为「合入 master 时随之进入，无返工」。
