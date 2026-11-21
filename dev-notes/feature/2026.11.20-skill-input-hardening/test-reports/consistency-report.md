# change↔代码一致性核对报告（2026.11.20-skill-input-hardening）

- 时间：2026-11-21 10:15:00
- 分支：feature/skill-input-hardening
- 档位（profile）：delivery
- 核对口径：本步**重取**携带 change 列表（第 3/4 门口径），逐个喂入，不复用门禁快照。
- 机械能力：`openspec doctor`（关系健康）+ `openspec validate <change>`（六件逐个）；核对只读。

## 结论字段

- **可复核 CRITICAL 数：0**
- 携带 change 数：6（`align-skill-entry-anchors` / `fix-check-json-arg-position` / `harden-declaration-face-uniqueness` / `make-skill-inputs-executable` / `refuse-duplicate-job-handle` / `scope-and-shard-inventory-output`）
- 附注：分支名派生的伪条目 `skill-input-hardening` 不是 change（`openspec/changes/` 下无该目录），判为**非 change 记录**，不计入携带集（该形态即台账 F-78 已登记缺陷，见「偏差记账」）。

## 机械核对结果

| 核对项 | 命令 | 结果 |
|--------|------|------|
| OpenSpec 关系健康 | `openspec doctor` | `OpenSpec root: ok`；References `(none declared)`；rc=0 |
| change 结构有效性（6 件） | `openspec validate <change>` ×6 | 6/6 `is valid`；rc=0 |
| 迭代↔change 双向一致 | `worktree_merge_check.py --dir . --profile delivery` | `iteration_binding.status=ok`；carried 6 = declared 6；orphans / undeclared 空 |

## Findings（按强度分组）

### CRITICAL

- 无（0 条；不存在引用具体 `<file>:<lines>` 证据的 CRITICAL）。

### WARNING

| # | 主题 | 位置 | 依据 | 处置 |
|---|------|------|------|------|
| W1 | 机器名硬编码自查命中 1 条（advisory，非阻断） | `openspec/changes/align-skill-entry-anchors/proposal.md:5` | 引擎 `machine_pinning.items[0]`，`dated=false`；合规判据 `norms/AGENTS-deploy.md` §九 三态口径 | 记入准出报告「门禁判定」行；条目 ≠ 违规，交 `and-feature-assess` 复判（其结果 `recommended_disposition=allow`） |

### SUGGESTION

| # | 主题 | 位置 | 依据 | 处置 |
|---|------|------|------|------|
| S1 | 分支名 = feat_dir 时派生伪 change | `worktree_branch_changes.py` 输出 `skill-input-hardening`（source=branch，total=0） | 台账 F-78（未修） | 本轮人判：排除出携带集（非 change）；根治归 F-78 的 change（另批） |
| S2 | 内容面审计按增量面执行 | 本迭代 `**内容面**：mixed` | `closeout-orchestration.md` §三 路由 | norm 面走 8 检查器 + 语义增量复核（见 `norm-audit.md`）；design 面判「无对象」（本轮未改 `docs/` 设计文档体系） |

## 判定档位说明

- `profile=delivery`：仅「带 `<file>:<lines>` 证据的 CRITICAL」会停下；本报告 CRITICAL=0 ⇒ 不阻断闭环。WARNING / SUGGESTION 全部记账继续（`verify-standards.md` §四）。
- 本报告 [禁止] 作为 `and-feature-admit` 合并门禁输入（门禁只消费 `summary.json`）。
