# 测试计划 retire-gate-tier-residue

- 时间：2026-11-01
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli；义务按表态折算：unit 2 份 + systest 1 份）
- 分支：feature/retire-gate-tier-residue
- 档位（profile）：delivery

## 决策摘要

本 change 清理 `feature/add-host-clean-skill` 合入 master 后留在门禁引擎里的档位机器残留：按引用可达性闭包删除 11 个孤儿符号（直接孤儿 `TIER_EXCLUDES` / `TIER_BASIS_DELTA` / `TIER_BASIS_TASK_KEYWORDS` / `_git` / `resolve_base` / `changed_files` / `delta_tier`，传递孤儿 `DOC_SUFFIXES` / `DEFAULT_BASE_REFS` / `same_path` / `normalize`）与空转参数 `--base`，整段重写 `judge` docstring 的档位段，并在 `test_worktree_merge_check.py` 新增回潮守卫 `test_tier_machinery_absent`。

改动面集中在**门禁引擎单文件**（`skills/_shared/worktree_merge_check.py`，纯标准库）与其**单元测试**（`skills/_shared/tests/test_worktree_merge_check.py`），外加两处文档口径（`docs/technical/skill-system/governance-loop.md` 一行、`rekey` proposal 取代声明一行）与**镜像再生**（`.opencode/skills/_shared/worktree_merge_check.py`，由 `local_copy_sync.py` 同步，不手改）。判定行为零变化：`allowed` / `reasons` / `per_layer` / `task_completeness` / `evidence_source` / `plan_source` 语义与取值全不变。

表态依据：本 change **直接修改门禁引擎源码**，`unit` = `needed`；删除类改动最大的风险是「删多了导致行为回归」，必须以 `skills/_shared/tests` 全量回归（146 既有 + 1 新增守卫）与镜像一致性作系统内回归，`systest` = `needed`；不触碰入口装配、部署域与证据落点，`e2e` = `not_needed`。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: not_needed
    reason: 不触碰入口装配、部署域与证据落点
```

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | TDD 配对全绿：`test_tier_machinery_absent` 先红（断言 11 符号定义不存在、`judge` 输出无 `tier` / `tier_basis` / `tier_trigger_files` 键、`--help` 无 `--base`），删除后转绿；`python -m pytest skills/_shared/tests -q` 全过、零失败零错误，用例总数 ≥ 147（146 既有 + 1 新增）；`judge.__doc__` 不含 `档位` / `tier_basis` / `has_code_tasks` / `base`；AST 函数名集合不含被删函数名 |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | `pytest skills/_shared/tests` 全量（共享引擎 + 守卫）rc=0；`check_skill_contracts.py` / `check_norms.py .` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` 均 exit=0；`skills/_shared/worktree_merge_check.py` 与 `.opencode/skills/_shared/worktree_merge_check.py` SHA256 全等；主工作树 `and update` 报「0 处变更」（生成物无漂移的自检信号） |
| 端到端 × 项目 | not_needed | 不适用——本 change 不触碰入口装配（`.opencode/commands/`）、部署域（`deploy/`）与证据落点（`dev-notes/test-reports/` 寻址逻辑）；`and update` 的「0 处变更」已覆盖生成物对齐这一唯一的跨面验证点 |

## 覆盖取舍

- **守卫断言落在定义形态与对外契约，不做整份源码子串匹配**：`grep` 式匹配会把注释与文档里正当提及「档位已退休」的表述误判为违规。① 档位符号的 `def` / 顶层赋值存在性（AST 视角）、② `judge` 输出键、③ `--help` 文本——三处都是「机器残留若回流必然现形」的位置。
- **先红后绿的顺序是义务不是仪式**：2.1 的守卫在删除前必须红，否则证明不了它能抓到这类残留；若写完即绿，说明断言写错了对象。
- **行为零变化用既有 146 例锁定**：本 change 不新增行为用例（判定语义没变），既有行为断言全绿即是「删而未伤」的证据。
- **e2e 不设补偿性手动检查**：`not_needed` 的理由是改动面不触及任何 e2e 承载面，而非「来不及测」；若未来该文件重获入口装配语义，须重出计划表态。
- **静态检查不计入测试计数**：`check_norms.py`、`check_skill_contracts.py`、`check_verification_pipeline.py`、`check_skill_copy_sync.py`、`openspec validate` 属静态属性检查，记入 `report.md` 附加检查，不计入 `summary.json` 计数桶。

**最后更新**：2026-11-01 ｜ **版本**：1.0
