# change↔代码一致性核对报告 —— feature/retire-gate-tier-residue

- 时间：2026-11-01
- 分支：feature/retire-gate-tier-residue @ 8b4a939（已合入 master = 86df9e0）
- 档位（profile）：**delivery**
- 核对能力：openspec 自带 `openspec-verify-change` 工作流（宿主逐个喂入；只读）
- 入参 change 列表（`_shared/worktree_branch_changes.py` 本步重取）：`rekey-test-evidence-and-retire-tier`（diff）、`retire-gate-tier-residue`（branch）
- 本报告**不作为** `and-feature-admit` 合并门禁（G3）的输入——G3 只消费分层证据 `summary.json`

## 结论

**可复核 CRITICAL 数：0**（无带 `<file>:<lines>` 证据的 CRITICAL，不触发停止纪律）

两 change 均在 `.openspec.yaml` 声明 `skip_specs: true`（各自 `.openspec.yaml`），spec 覆盖 / 需求映射 / 场景覆盖三类检查 **Not applicable**；任务完成度：rekey 20/20、retire 10/10，均 `complete`（`worktree_branch_changes.py` / `worktree_merge_check.py --completeness-only` 实测）。核对焦点为设计遵循与代码形态一致性。

## 逐 change 核对明细

### change 1：retire-gate-tier-residue

| 检查 | 结果 | 依据 |
|------|------|------|
| 任务完成度 | 通过（10/10） | `openspec instructions apply` state=all_done |
| D1 引用可达性闭包 | 通过 | 11 符号在活代码（skills/ cli/ deploy/ 非 archive）零命中；`normalize` 其余命中为 worktree_classify / gate / inventory / ops_gate 各模块自有同名本地函数（各自被本模块消费，非孤儿，不在删除边界）；测试文件 L61 命中为守卫自身封禁名单 |
| D2 守卫形态 | 通过 | `test_worktree_merge_check.py` `test_tier_machinery_absent`（L745 起）：断言①AST 定义形态②judge 输出键③`--help` 契约，无源码子串匹配；实测先红后绿 |
| D3 docstring 整段重写 | 通过 | `judge.__doc__` 对 `档位/tier_basis/has_code_tasks/base` 四键检查输出 `[]` |
| D4 取代声明 | 通过 | rekey proposal 单行新增（git diff 1 insertion），archive 目录零改动 |
| D5 双路径 | 通过 | 镜像 SHA256 一致（FF71…88D0）；主工作树 `and update` 复跑 unchanged（86df9e0） |
| D6 执行时机 | 通过 | apply 晚于 C1 合并落地（master 先含 1490c3d） |

### change 2：rekey-test-evidence-and-retire-tier

| 检查 | 结果 | 依据 |
|------|------|------|
| 任务完成度 | 通过（20/20） | `worktree_branch_changes.py` verdict=complete |
| D1 指纹寻址 | 通过 | `worktree_merge_check.py` `resolve_evidence`（L353 起）：只扫 `*/latest/**`、逐层×单位解析、按完整路径排序取第一、diag 报 scanned/candidates；`evidence_source` 记录采信来源（L609 等） |
| D3 删档位 | 通过 | `has_code_tasks` 全仓（skills/ norms/ docs/）零命中；judge 输出无 `tier`（守卫断言②常绿） |
| D5 只扫 latest | 通过 | docstring 与实现一致（`不扫 runs/`），另有测试 `test_evidence_runs_dir_ignored` |
| D6 输出契约 | 通过 | 模块头 L53 与实现一致：`{ allowed, reasons[], per_layer, task_completeness, evidence_source, plan_source }` |
| D2 计划键=change 名 | 通过 | `plan_text_of` 按 `feature` 参数定位 `dev-notes/test-plans/<feature>/`；`--change` help「定位测试计划与 change 目录；不参与证据寻址」 |
| 行为面 | 通过 | 147 用例全绿（含 evidence 寻址 / 三态表态 / fail-closed 全组行为断言） |

## Findings

### CRITICAL

（无）

### WARNING

（无）

### SUGGESTION

1. **rekey 设计风险条要求在证据报告记录单次判定耗时**——`openspec/changes/rekey-test-evidence-and-retire-tier/design.md:101`（「实现时测量单次判定耗时并记入证据报告，若超过 1 秒则加缓存层」）。**已消解**：本轮实测单次 judge 耗时目标机 0.053s / 本地 0.091s（同树 `7cabd4d`），远低于 1 秒阈值，缓存层义务未触发。判定依据：引用位置可复核；不阻断闭环。

### 备注（非 finding，记账备查）

- retire D3 落地时，docstring 抬头由 rekey 基准的「（无档位，计划是唯一通道）」微调为「（计划是唯一通道）」——task 2.3 的机器验收（`档位` 不出现）与 rekey 原文冲突，取更晚更具体的任务契约为准，语义未丢（`skills/_shared/worktree_merge_check.py` judge docstring）。
- 删除边界外延一个孤儿 `import os`（唯一消费者 `same_path` 在闭包内）——D1 可达性原则的一致延伸（`skills/_shared/worktree_merge_check.py` L57-62）。

**最后更新**：2026-11-01 ｜ **版本**：1.0
