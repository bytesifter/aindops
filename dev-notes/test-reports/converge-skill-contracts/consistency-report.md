# change↔代码一致性核对报告 —— converge-skill-contracts

- 档位（profile）：delivery
- 核对对象：`converge-skill-contracts`（前置门禁口径于本步重取：`worktree_branch_changes.py` → `complete`，23/23）
- **可复核 CRITICAL 数：0**
- 最终判定：无带 `<file>:<lines>` 证据的 CRITICAL；2 WARNING / 2 SUGGESTION；可继续闭环。归档后需复跑契约守卫。

## Verification Report: converge-skill-contracts

### Summary

| Dimension | Status |
|-----------|--------|
| Completeness | 23/23 tasks；6 ADDED / 40 REMOVED |
| Correctness | 6/6 ADDED「行为标准权威指针」已落地（spec 指针 + 被指向的 references/脚本存在）；40 REMOVED 确认为 spec 文本迁移，非行为退役 |
| Coherence | 设计决策已遵循（delta + Purpose 直改 / 旧名台账 / 契约守卫）；2 条 warning |

### CRITICAL

无。

### WARNING

1. **REMOVED 语义与「迁移」不一致（无位置证据，属语义判断）**
   - 40 条 `REMOVED Requirements` 的 `Migration` 均指向 skill 内部 `references/` / `lint.py` / `engine.py`；6 份 `SKILL.md` 的行为正文未改（`git diff master...HEAD -- skills/*/SKILL.md` 为空），行为按设计保留。
   - 按 `openspec-verify-change` 的排除条款「code that serves the Migration note or an ADDED requirement」不计为「removed behavior still implemented」的 CRITICAL；作为 warning 留痕，供人判断是否接受用 REMOVED 承载「spec 文本迁移」。
2. **6 份主 spec 的「行为标准权威指针」在归档后才出现（无位置证据，属归档时序）**
   - 当前主 spec 仍含 40 条旧 requirement；归档时 delta 合并后才会移除。契约守卫当前输出旧名 4 行（`and-design-system-audit` 2 / `and-implementation-audit` 1 / `and-norm-audit` 1），即此状态的反映。
   - 归档后 [必须] 复跑 `check_skill_contracts.py`，预期旧名归零、指针式保持 0。

### SUGGESTION

1. 为「spec 文本迁移」提供显式操作或 `skip_specs` 形变路径，避免未来继续用 `REMOVED` 语义触发 removed-behavior 检查。
2. 将 `check_skill_contracts.py` 接入收口 / 验证流水线（当前仅在 `_shared` 测试套件内），使旧名与指针式检查成为常规门禁而非一次性脚本。

### Final Assessment

No CRITICAL with `<file>:<lines>` evidence. 2 warning(s), 2 suggestion(s). Continue per `and-feature-qualify`; post-archive guard rerun required.

## 核对依据

- 任务完整性：`worktree_merge_check.py --completeness-only` → `complete`（23/23）。
- delta：6 份 ADDED + 40 条 REMOVED，名称与主 spec 逐一匹配（已核对）。
- 指针目标存在性：6 份 references / `lint.py` / `check_norms.py` / `engine.py` / `sources.yaml` 均存在。
- 设计遵循：`norms/retired-names.yaml`、`check_skill_contracts.py` + 6 类 fixture、根 `AGENTS.md` §六 登记、`.opencode` 副本同步 0 处不一致。
