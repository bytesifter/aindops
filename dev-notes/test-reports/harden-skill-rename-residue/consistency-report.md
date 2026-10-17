# change 与代码一致性核对报告：harden-skill-rename-residue

- **profile**：`delivery`
- **核对能力**：openspec 自带 `openspec-verify-change`（只读；未修改代码或 change 产物）
- **核对对象**：本步重取的 change 列表 = `harden-skill-rename-residue`（`worktree_branch_changes.py` 三态 `complete`，16/16）
- **结论字段**：**可复核 CRITICAL 数：0**

## 一、Verification Report

### Summary

| Dimension | Status |
|-----------|--------|
| Completeness | 16/16 tasks；delta 含 MODIFIED 要求 1 条（ADDED 0 / REMOVED 0 / RENAMED 0） |
| Correctness | 1/1 要求已映射；4/4 scenario 有实现与行为观测证据（0 条自动化测试） |
| Coherence | 设计决策 6/6 遵循；代码模式一致 |

## 二、Issues by Priority

**CRITICAL（须在归档前修）**：无（可复核 CRITICAL 数 = 0）。

**WARNING（应修）**：无。

**SUGGESTION（可修）**：

1. **CLI 行为 scenario 缺自动化回归测试**
   - 判定依据：`cli/` 无测试框架（`cli/package.json` 仅有 `build` 脚本）；四条 scenario 的覆盖依赖一次性行为观测（`dev-notes/test-reports/harden-skill-rename-residue/cli-verify.log`），非回归测试。
   - 建议：后续若为 `cli/` 引入测试框架，把「and- 目录缺 SKILL.md 不视为 skill」「缺 SKILL.md 的 and- 目录由 update 反向清理」两条固化为回归用例。

## 三、Dimension 明细

**Completeness**

- Task Completion：`taskTrackingConfigured=true`；`progress` 16/16，`remaining=0`；无 `unavailableTrackingFiles`。
- Spec Coverage：delta `specs/andops-cli/spec.md` 含 `## MODIFIED Requirements` 一条 —— `CLI skill 注册清单与现行 skill 集合一致`。该 header 与主 spec（`openspec/specs/andops-cli/spec.md:208`）逐字一致（`openspec validate` 通过）。

**Correctness**

- Requirement Implementation Mapping：MODIFIED 要求（skill 集合 = 含 `SKILL.md` 的 `and-*` 子目录集合）→ 实现见 `cli/src/opencode.ts:153`（`isSkillDir`：判 `skills/<name>/SKILL.md` 存在）与 `cli/src/opencode.ts:166`（`listSourceSkills` 据此过滤）；产物见 `cli/dist/opencode.js:133`、`cli/dist/opencode.js:145`。实现与要求意图一致，无发散。
- Scenario Coverage（4/4）：

  | scenario | 实现 | 测试与证据 |
  |----------|------|-----------|
  | registry 生成现行 skill 命令 | `deployCommands` 经 `listExpectedSkills` | 行为观测：`cli-verify.log` 运行 1（`and-env-tidy.md` 生成） |
  | registry 不生成已退役 skill 命令 | 同一集合不含退役名 | 行为观测：运行 1 无 `and-worktree-*.md` |
  | and- 目录缺 SKILL.md 不视为 skill | `listSourceSkills` 的 `isSkillDir` 过滤 | 行为观测：运行 1（无 `and-foo` 部署、无拷贝、清单不含） |
  | 缺 SKILL.md 的 and- 目录由 update 反向清理 | `pruneStale` 经 `sourceSet` 判 `inExpected=false` | 行为观测：运行 2（prune 清理 command 与 skill 副本） |

**Coherence**

- Design Adherence（6/6）：
  - D1 存在谓词收敛到 `listSourceSkills` 单点 → 已实现（`cli/src/opencode.ts:153`）。
  - D2 判据取「存在 `SKILL.md` 文件」→ 已实现（`isSkillDir` 判文件存在）。
  - D3 两个 fail-open 由 D1 结构性关闭 → 未改动 `readSkillDistributable` / `readSkillDescription`，符合决策。
  - D4 门禁探针用结构不变式（不写死旧名清单）→ `skills/_shared/tests/check_skill_residue.py` 实现 I1（空壳 skill）与 I2（悬空 and-* 能力 spec），无旧名清单。
  - D5 幽灵 spec 走清场、不用 REMOVED delta → delta 仅含 MODIFIED，spec 目录已删。
  - D6 流程条款落 `norms/AGENTS-skill.md` → 已补「改名 / 移动纪律」（版本 2.5）。
- Code Pattern Consistency：新增检查器沿用同目录兄弟脚本模式（模块级 `ROOT`、`main()`、标签前缀、返回码）；pytest 沿用兄弟用例的薄封装模式并增夹具；CLI 改动沿用既有函数风格与注释风格。无显著偏离。
