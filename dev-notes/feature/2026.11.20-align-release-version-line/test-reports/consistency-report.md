# change ↔ 代码一致性核对（2026.11.20-align-release-version-line）

- 范围：`align-release-version-line` 的 proposal / design / tasks 对树与实现的声称（单 change，`skip_specs: true`，spec 面不适用）
- 方法：逐条抽取「声称」，对树核对（文件内容 / 命令输出 / git ref / grep）
- 判定：仅**带 `<file>:<lines>` 证据的 CRITICAL** 停下；其余记账继续（verify-standards §三）
- 档位：`delivery`

## 核对表

| 声称 | 核对证据 | 结论 |
|---|---|---|
| R-1 产品版本语义（主 = 代际 / 次 = 发布 / 补 = 修复；兼容性由契约版本承载） | `norms/AGENTS-project.md` §5.3 含「产品代际」「契约版本」「annotated」；`check_norms.py .` rc=0 | pass |
| R-2 docs 页脚 = 产品版本，按「最后变更所属发布」落位 | 32 份页脚分布 = 1.3.0 ×27 / 1.2.0 ×4 / 1.0.0 ×1；无 3.0 / 3.1 / 2.0 / 2.1 / 1.0 / 0.1 取值 | pass |
| R-3 docs 代际标签归 1.3 | `docs/**` 内 `3.x` 零命中；`check_docs.py .` rc=0 | pass |
| R-4 版本线总表 + 新旧映射 + config 事实 | `compatibility.md` §7 含四条版本线、三条映射；`openspec/config.yaml` 解析通过且 context 命中「1.3.0」 | pass |
| R-5 tag 重打与旧名清除 | `git rev-parse` 三个新 tag peeled commit 与旧名原提交一致（`6ae4932d` / `fae222f3` / `111f0122`）；本地与远端 tag 列表仅三个新名；目标机 bare 仓 `git tag -l` 同名集合同步 | pass（非 active 历史机器未观测，见备注） |
| R-6 版本字段分派与术语 | `AGENTS.md` §六.2 含两条分派与 §1.4 指针；`AGENTS-docs.md` §1.4 含「最后一次内容变更所属的发布」「打 tag 前」；`AGENTS-glossary.md` 条目带 §1.4 / §5.3 锚；`check_norms.py .` rc=0 | pass |
| 非目标：不改 `skills/`、检查器、归档、历史迭代、6 份活契约头 | `git diff origin/master...HEAD --name-only` 无 `skills/`、`openspec/changes/archive/`、历史迭代与已归档页脚；`check_skill_contracts.py` rc=0 | pass |

## Findings

### CRITICAL（带 `<file>:<lines>` 证据）

- 无

### WARNING

- 迭代 README 需 `**分支**` 页脚才能被 `worktree_merge_check.resolve_iteration` 解析（缺则 `mismatch`，`docs_triad` 与计划表态均不可达），而 `AGENTS-docs.md` §1.8 A1 声明该页脚已删除、不再是身份锚。本轮按引擎要求保留该行（与全部存量迭代一致，值 = `feature/align-release-version-line`），语义无冲突。**去向**：`sync-iteration-branch-anchor-with-engine`（拟立；由 admit 汇总登记，本文件不定档）。
- 5 份 docs 内容停留在 1.2 / 1.0 代（`technical/norm-ownership`、`technical/report-renderer`、`technical/shared-engine`、`user-guide/windows-nginx-frontdoor`、`getting-started/installation`），页脚已按事实落位；内容是否过期**未验证**。**去向**：暂缓（复议触发点 = 下次 `docs/` 内容变更或 `and-design-audit` 报出该 5 份时）。

### SUGGESTION

- 6 份活契约头与 `and-worktree-audit` SKILL 小标题仍写「AndOps 2.x」；按用户口径「历史的标准」本轮不动。**去向**：`sweep-live-2x-labels`（拟立，含检查器 `check_docs.py` / `check_contracts.py` 注释里的 2.x 字样）。
- `docs/technical/*` 三篇未在 1.3 代重述过；与第 2 条 WARNING 同源，随其复议一并处理。

## 结论

- **可复核 CRITICAL 数：0**
- WARNING 2（均带去向）、SUGGESTION 2；按档位 `delivery` 判继续闭环。
- 备注：目标机按 `machines/active` 核对；非 active 历史机器探测不可达，记「未观测（ssh 连接超时）」，不作为 `reclaimed`/`not_applicable`。

**最后更新**：2026-11-20
**版本**：0.1
