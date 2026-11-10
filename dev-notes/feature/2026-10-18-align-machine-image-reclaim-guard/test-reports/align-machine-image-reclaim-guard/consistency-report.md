# change↔代码一致性核对报告 align-machine-image-reclaim-guard

- 时间：2026-10-18 11:40:15
- 应用：andops
- 分支：feature/align-machine-image-reclaim-guard（提交 2c90867）
- 档位（profile）：delivery
- 标准版本：1.6
- 核对能力：openspec 自带 change 一致性核对（`openspec-verify-change`；只读，未改任何代码或 change 产物）
- **[禁止] 作为 `and-feature-admit` 合并门禁（G3）输入**；G3 只消费三份分层报告

## 结论

**可复核 CRITICAL 数：0**

（判定口径：仅**引用了具体 `<file>:<lines>` 证据的 CRITICAL** 判为停下；本核对无此类 finding。）

## 核对对象（本步重取，不复用前置门禁快照）

`worktree_branch_changes.py --dir <worktree> --base master` → 携带 2 个 change，均 `complete`：

| change | status | 来源 |
|--------|--------|------|
| `align-machine-image-reclaim-guard` | complete（18/18） | branch |
| `fix-qualify-completeness-gate-determinacy` | complete（13/13） | worktree（随 master 并入） |

## 逐 change 结果

### 1. `align-machine-image-reclaim-guard`（本 change）

| 检查 | 结果 | 依据 |
|------|------|------|
| Task Completion | **通过** | 18/18（`openspec instructions apply` progress） |
| Spec Coverage / Requirement Implementation Mapping / Scenario Coverage | **不适用** | `.openspec.yaml` 声明 `skip_specs: true`（行为标准 + 实现类变更，不动采用声明范围枚举）；`openspec validate --strict` 接受 |
| Design Adherence | **通过** | D1 `fl_owner_classify`（`skills/and-machine-manage/scripts/lib/floor.lib.sh`）；D2 非路径对象三分支 `fl_owner_image` / `fl_owner_ns` / `fl_owner_declared`（同文件）；D3 观测面改调共用判定（`skills/and-machine-manage/scripts/observe/observe.sh`）；D4 覆盖守卫（`skills/and-machine-manage/tests/owner-coverage.test.sh`）；D5 仅无 tag 判机器域（`floor.lib.sh` 的 `sha256:` 分支）；D54 声明面键（`.opencode/machines/101.env` 的 `MACHINE_SCOPE_UNITS`）——**逐条有落点** |
| Code Pattern Consistency | **通过** | 新测试沿用仓内体例（自包含 `*.test.sh`、`PASS/FAIL` + `pass=/fail=` 汇总、失败=0 方通过）；`@component` 标签与目录同名 |

### 2. `fix-qualify-completeness-gate-determinacy`（随 master 并入，非本轮改动）

| 检查 | 结果 | 依据 |
|------|------|------|
| Task Completion | **通过** | 13/13 |
| Spec Coverage（MODIFIED「执行上下文门禁」） | **通过** | 实现落点见下 |
| Requirement Implementation Mapping | **通过** | 同上 |
| Scenario Coverage（4 个场景） | **通过** | master 拒绝 `skills/and-feature-qualify/references/verify-standards.md:17`；feature 放行 同上（实测 `allowed=true`）；游离态落分支 `verify-standards.md:32`（§三 步骤 1）；**未跟踪不得静默放行** `verify-standards.md:19,23`（undecidable → 交人判、[禁止] 以空集放行） |
| 支撑实现 | **通过** | 三态 + 未跟踪来源 `skills/_shared/worktree_branch_changes.py:10,19,22,25`；`total == 0 → undecidable` `skills/_shared/worktree_merge_check.py:11,12,138,142,151` |
| Design Adherence / Code Pattern | **通过** | 增量字段（verdict/reason）+ 既有字段向后兼容，符合其 design 的「不动既有契约」取向 |

## Findings

### CRITICAL

- 无。

### WARNING

1. **change 2 的 delta spec 仍用改名前的技能名**。判定依据（位置）：`openspec/changes/fix-qualify-completeness-gate-determinacy/specs/and-qualify/spec.md:7` 正文称 `and-qualify`，而同仓该 skill 与 spec 目录已由主干改名规范改为 `and-feature-qualify`（`skills/and-feature-qualify/`、`openspec/specs/and-feature-qualify/`）。**行为本身已按 delta 落地**，故非 CRITICAL；属该 change 归档前的命名对齐事项。
   - 建议：该 change 归档时把 delta 的能力名与正文对齐为 `and-feature-qualify`（归其自身迭代，不并入本分支）。

### SUGGESTION

2. **change 2 的 tasks 正文引用旧名路径**。判定依据（位置）：`openspec/changes/fix-qualify-completeness-gate-determinacy/tasks.md:18`、`:19` 写 `skills/and-qualify/references/verify-standards.md` / `skills/and-qualify/SKILL.md`，实际落点已改名。同上，归其自身迭代。
3. **覆盖度观察（无位置证据）**：本 change 的「机器作用域清单」判定在真机无 `service:*` / `package:purge` 的放行样本（101 的单元 / 包均未纳入清单），该分支仅由单元层覆盖。此项**无位置证据**，属覆盖度说明，不可直接复核，不构成 finding 级阻断。

## 判定与留痕

- 按 §三 口径：仅「带 `<file>:<lines>` 证据的 CRITICAL」触发停下；本次 **0 条** → **继续闭环**（记账：上述 1 条 WARNING + 2 条 SUGGESTION 已落本报告）。
- 核对全程只读：未修改代码、未修改任何 change 产物。

**最后更新**：2026-10-18 ｜ **版本**：1.0
