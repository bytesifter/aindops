# 一致性核对报告：fix-declaration-residue / enforce-admit-merge-form

- **核对日期**：2026-11-11
- **核对对象**：两个 change 的工件声明 ↔ 实现侧
- **工作树**：`feature/fix-residue-and-merge-form`；判定时 HEAD = `ab3b79e4`
- **档位留痕**：`delivery`；判定按证据强度——仅带 `<file>:<lines>` 的 CRITICAL 才阻断闭环
- **结论字段**：**可复核 CRITICAL 数：0**

## Verification Report

### Summary

| 维度 | 结论 |
|---|---|
| Completeness | `fix-declaration-residue` 14/14、`enforce-admit-merge-form` 12/12 —— 均为 `verdict=complete`（两条目标机验证任务以本轮系统内测试证据为准） |
| Correctness | Spec Coverage **不适用**（两 change 均 `skip_specs: true`，`openspec validate` 通过并留 INFO） |
| Coherence | Design Adherence **通过**（逐条对照见下） |

### Design Adherence（逐 change 对照证据）

**fix-declaration-residue**

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| 依赖真实仓的机器声明面解析点改按声明面 | `skills/and-machine-manage/tests/registry-ui-surface.test.sh:33-35`（`ad_declaration_root` → `${ROOT}/${HOST_DIR}/machines`）；`skills/and-machine-manage/tests/owner-gate.test.sh:91,143-145`（`am_host_dir` 贯穿真实仓与 `OFFROOT`） | 一致 |
| `AM_RUI_MACHINES` 覆盖口保留 | `skills/and-machine-manage/tests/registry-ui-surface.test.sh:28-29` | 一致 |
| 过期文案面中立化 | `deploy/project.yaml:5`；`.dsh/machines/101.env:2`；`.dsh/machines/115.env:2`；`skills/and-machine-manage/tests/observe-readonly.test.sh:119` | 一致 |
| 自包含夹具保留（非缺陷） | `skills/and-env-ready/tests/read-face-contract.test.sh:27`；`skills/and-machine-manage/tests/check-host-baseline.test.sh:36`；`check-ingress-probe.test.sh:37`（未改动） | 一致 |
| 台账 F-19 行 | `docs/roadmap.md:164`（`已派发(fix-declaration-residue)`） | 一致 |

**enforce-admit-merge-form**

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| 独立判定器、两模式、六状态 | `skills/_shared/worktree_merge_form.py:33-36`（退出码表）、`:95`（precheck）、`:127`（postmerge）、`:163`（`exit_code`） | 一致 |
| 合并前 precheck / 合并后 postmerge 接进标准 | `skills/and-feature-admit/references/integration-standards.md:62,64` | 一致 |
| 归档前历史形态判定 | `skills/and-feature-admit/references/integration-standards.md:79` | 一致 |
| 报告合并结果列记形态事实 | `skills/_shared/templates/integration-report.md:31,37` | 一致 |
| 停止清单补一条（第 52 行未改） | `skills/and-feature-admit/SKILL.md:63`（`git diff` 仅此一处） | 一致 |
| D6 八例 + CLI 退出码 | `skills/_shared/tests/test_worktree_merge_form.py:64-190`（9 个测试函数） | 一致 |
| 台账 F-05 行 | `docs/roadmap.md:150`（`已派发(enforce-admit-merge-form)`） | 一致 |

### Findings

- **CRITICAL（带位置证据）**：无。
- **CRITICAL（无位置证据）**：无。
- **WARNING**：无。
- **SUGGESTION**：无。

### 说明

- 两 change 的 `specs` 均 `skipped`（`skip_specs: true`），Spec Coverage 记「不适用」而非缺失。
- `enforce-admit-merge-form` 的判定器为**只读** git 事实查询，不写仓库状态；其落地触发在下一轮真实 admit，本报告不预先宣称。
