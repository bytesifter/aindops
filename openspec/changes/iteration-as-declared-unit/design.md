# Design：iteration-as-declared-unit

## Context

仅列塑造本设计的现状事实（动机见 `proposal.md`）：

- 迭代目录与身份锚的现行口径在 `norms/AGENTS-docs.md` §1.8：迭代 `README.md` 页脚 [必须] 含 `**分支**：<全 ref>` + `**批次**：YYYY.MM.DD`；
- 引擎据此反查：`feat_dir_of(branch)`（`worktree_merge_check.py:213`）→ 候选目录 → `read_iter_footer`（:226）→ `resolve_iteration`（:338）核对页脚全 ref；
- change 关联由 `worktree_branch_changes.collect()`（:212）从命名 ∪ diff ∪ 工作树路径得出；`branch_binding`（:1050）判基数 > 1 违规；
- git 层面 worktree ↔ branch 天然 1:1（一个分支同时只能检出一处），但**迭代与 worktree/分支并无内在 1:1**。

## Goals / Non-Goals

**Goals**

- 迭代身份可被**声明**独立确定，不依赖分支名，也不要求"一个 worktree/分支只做一个迭代"。
- 门禁校验的是**内容关系**：迭代声明 ↔ 分支实际携带的 change ↔ change 完成度 ↔ 四关系证据。
- 删除推断链与基数判据；不新增文件类型（迭代 README 本就存在）。
- 档位能表达"交付 / 弱证据交付 / 受控移除"三种语义。

**Non-Goals**

- 不改 change 产物结构（proposal/design/tasks 形态不变）。
- 不强制迁移历史迭代页脚（兼容读取，不回改）。
- 不新增"一次只能合一个 change"的约束（有意放弃）。
- 不改 deploy 入口与验证流水线本身。

## Decisions

### D1 迭代身份 = 声明（A1）

页脚 schema 改为：

```
**批次**：YYYY.MM.DD
**change 清单**：add-dsh-target, add-dsh-state-reader   # 逗号分隔，kebab-case
```

`**分支**：<全 ref>` **删除**。理由：既然迭代与 worktree/分支不绑定，保留分支行就是残留耦合；定位"哪个分支做过"用 `git log -- dev-notes/feature/<iter>/` 即可，不必写进文件。

**否决** 双锚（声明 + 分支并校）：两套锚要同步，正是当前五环链的来源；过渡期用"兼容读取"消化存量，不保留第二锚。

### D2 门禁算法：集合 + 双向核对

```
paths = diff(master...branch) ∪ 工作树未提交/未跟踪
touched_iterations = { iter | paths 命中 dev-notes/feature/<iter>/ }
carried_changes    = { c    | paths 命中 openspec/changes/<c>/ }

check A1 每个 carried change 必须被某个 touched_iteration 的清单声明（否则「孤儿 change」，fail-closed）
check A2 每个 touched_iteration 清单中的 change 必须 ∈ carried（否则「声明了没做」，fail-closed）
check B  逐 change：tasks 完成度（complete/incomplete/undecidable，incomplete/undecidable 列出交人）
check C  逐迭代：三件套齐备（requirements/design/test-plan 存在 + 结构 ⊇ 模板骨架 + 互引）
```

不满足时的语义：`A1/A2` 属**结构违规**（fail-closed）；`B` 属**完成度**（按档位与人工裁定）；`C` 属**文档义务**（按档位，`removal` 档豁免）。

**否决** "只查 carried、不查清单"：那就退化成"分支里出现什么就认什么"，失去"本次交付承诺了哪些 change"的可核对性。

### D3 档位：delivery / smoke / removal

| 档 | 适用 | 保留判据 | 豁免 |
|---|---|---|---|
| `delivery` | 常规交付 | 全部（A1/A2/B/C + 四关系 + 层证据同指纹） | 无 |
| `smoke` | 证据强度不足的交付 | 同 delivery，证据强度放宽（单次实测可代多轮） | 仅证据强度 |
| `removal` | 受控废弃（`and-feature-discard`） | 移除清单完整 + 可还原（git 可还原 / 无未跟踪）+ 显式授权 + 删除前实时复验 | 四关系、层证据、三件套 |

`removal` 的语义边界写进标准正文：**只能用于"这次交付就是删除"，用于新增功能即违规**。**否决** 把 removal 并进 smoke（smoke 是"弱证据交付"，与"无交付物"不是一回事）。

### D4 兼容存量

- 旧页脚含 `**分支**`：读入忽略，不校验、不报错（存量迭代零迁移）。
- 旧页脚缺 `**change 清单**`：按降级推断——清单 := 该迭代目录内 `dev-notes`/关联记录可得者；报告记「清单缺失（旧格式）」，`delivery` 档按记账处理（不阻断），并在下次触碰该迭代时提示补声明。

### D5 引擎改动切面

| 函数 | 现状 | 改为 |
|---|---|---|
| `feat_dir_of` | 分支名 → 目录后缀 | 保留（仅作"按目录名找候选"的便利），不再作为唯一入口 |
| `resolve_iteration` | 按分支名找候选 + 页脚全 ref 核对 | 按 `touched_iterations`（路径）确定；页脚只读 `批次` + `change 清单` |
| `branch_binding` | 基数 > 1 违规 | **删除**，替换为 `iteration_binding`（A1/A2 双向核对） |
| `docs_triad` | 按分支解析单一迭代 | 按 `touched_iterations` 逐个判；`removal` 档返回 `exempt` |
| `judge()` | 汇总 reasons | reasons 增 `孤儿 change` / `声明了没做` / `清单缺失（旧格式）` 三类 |

### D6 与既有 change 的关系

本 change **收窄并部分推翻** `2026-11-09-enforce-branch-change-binding` 的决策 A：1:1 假设被移除，但保留其动机（防"交付了却没声明"），实现方式从"基数"改为"声明核对"。

## Risks / Trade-offs

- [合并回滚粒度变大] → 有意取舍；以 A1/A2 + 逐 change 完成度保证"交付清单可核对"，不保证"一次一个"。
- [声明可被写漏] → 清单缺失走降级推断 + 记账，`delivery` 档不静默通过；新迭代 `[必须]` 写清单。
- [旧迭代零迁移导致口径不一] → 兼容读取 + 报告标注"旧格式"，逐个补声明，不批量回改。
- [`removal` 被滥用] → 档位语义边界写进标准；`removal` 不改四关系之外的任何安全红线。

## Migration Plan

1. 先落引擎与规范（本 change）；
2. 本迭代 `dev-notes/feature/2026.11.10-add-dsh-target/README.md` 页脚按新 schema 声明本迭代的 change 清单（本分支已含 4 个 change 产物：add-dsh-target、add-dsh-state-reader、iteration-as-declared-unit，另视准出时实际携带而定）；
3. 用新引擎重跑 `worktree_merge_check.py --dir . --change add-dsh-target`，确认 A1/A2/C 通过；
4. 存量迭代按需补清单，不强制成批。

## Open Questions

- `removal` 档下的"显式授权"以什么形式留痕（会话内确认 / 报告内授权行 / 两者）——留待 `and-feature-discard` 标准细化时定。
- 一次交付多个 change 时，`test-reports` 是否要按 change 分目录——本 change 不引入，先共享迭代证据，待出现"分账"需求再议。
