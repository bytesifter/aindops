# change↔代码一致性核对报告：add-derivation-migration-duty

- 日期：2026-10-24
- 档位（profile）：**delivery**
- 核对对象：change `add-derivation-migration-duty`（口径 = 前置门禁同一口径于本步重取：`_shared/worktree_branch_changes.py --dir .` → `{add-derivation-migration-duty}`，source: branch；非快照复用）
- 核对方式：openspec 自带核对能力（openspec-verify-change skill 流程，只读）；实现 = 规范文本修订，逐决策对照终文
- **结论字段：可复核 CRITICAL 数：0**

## Summary

| 维度 | 状态 |
|------|------|
| Completeness | 7/7 任务完成；spec 依赖核对 **Not applicable（skip_specs: true，无 delta specs）** |
| Correctness | **Not applicable（无 ADDED/MODIFIED/REMOVED/RENAMED requirements）**；实质正确性证据 = tasks.md 任务 2.2 事故逐环节走查（三环节均有条款锚点，未覆盖项为零） |
| Coherence | Design Adherence 五决策全部遵循；Code Pattern Consistency 通过（check_norms.py 全绿） |

## Design Adherence 逐条

| design.md 决策 | 终文证据 | 判定 |
|----------------|----------|------|
| 1 义务机制中立（不把标注抬进缝） | `norms/AGENTS-deploy.md` §四义务条写「经入口**显式指认形态**」，全文无归属标注键名 | 遵循 |
| 2 能力必须化（§三形态 `[必须]`） | §三 显式指认形态条目带「`[必须]` 提供」 | 遵循 |
| 3 枚举窗口（`[禁止]` 时点核查替代） | §四「[禁止] 以『变更时点无存量』的一次性核查替代」+ §二.2 互证引用 | 遵循 |
| 4 双形态语义一致 | §三「幂等语义与回收范围与派生形态完全一致」 | 遵循 |
| 5 skill 侧零改动 | `git status`：仅 `norms/AGENTS-deploy.md` + change 目录；`check_skill_contracts.py` 0 命中 | 遵循 |

## Findings

- **CRITICAL**：无
- **WARNING**：无
- **SUGGESTION**：无

## 附注（非 finding，实施记录）

- apply 阶段两处任务文本与实际执行的微偏差已在会话与任务勾选留痕：① 任务 1.2 命令实际为 `python skills/_shared/tests/check_norms.py .`（脚本要求 norm_root 入参）；② 任务 3.2 元数据日期按 §六.2 取实际修订日 2026-10-24（任务文本写 10-23，编写日晚于执行日）。
- 环境层：`.opencode/andops.yaml` 声明 `env: "skip"`，部署与环境层测试不适用（已声明），见分层证据。
