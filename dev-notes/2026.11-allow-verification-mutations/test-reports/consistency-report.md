# change↔代码一致性核对报告：allow-verification-mutations

- 时间：2026-11-08
- 分支：feature/allow-verification-mutations（HEAD c5fcf00）
- 档位（profile）：delivery
- 核对方式：`openspec-verify-change` 三维核对（工件全读 + diff 对照 + 守卫重跑）
- **结论字段：可复核 CRITICAL 数：0**

## 一、核对范围与判定面

- change 列表（本步重取，`worktree_branch_changes.py` source=branch）：`allow-verification-mutations`（complete 5/5）。
- `specs` 工件状态 = `skipped`（`skip_specs: true`，本仓不设 specs）→ **Spec Coverage / Requirement Implementation Mapping / Scenario Coverage 记 Not applicable**（有意省略，非跳过）。
- 判定面 = 任务完成度（tasks.md 5/5）+ 设计遵从（design.md D1–D6 对照 diff）+ 模式一致性。

## 二、Summary

| 维度 | 状态 |
|------|------|
| Completeness | 5/5 tasks；specs skipped（skip_specs: true） |
| Correctness | Not applicable（无可读 delta specs） |
| Coherence | 遵从（D1–D6 全对照通过）；模式一致 |

## 三、Design Adherence（D1–D6 对照）

| 决策 | 声明 | 实证（位置） | 判定 |
|------|------|--------------|------|
| D1 | 豁免条款落 `safety-redlines.md` §二 L19 后、五门槛内联 | `git diff master` 仅在 §二 L19（只读豁免）之后新增豁免条目块，无其他改动 | 一致 |
| D2 | 五门槛：依据在先 / 目标锚定 / 自愈可逆 / 探针取证 / 执行留痕 | `skills/_shared/references/safety-redlines.md:20-25` 五条齐备，「自愈可逆」含两道硬禁（数据载体本体 / release 级对象） | 一致 |
| D3 | 控制器重建语义，不写死动作白名单 | 条文写「被作用对象由控制器自动重建（如 StatefulSet / Deployment 的 pod）」，无工具动词白名单 | 一致 |
| D4 | 人工代执行落 `verify-standards.md`（qualify 随包） | `skills/and-feature-qualify/references/verify-standards.md:73`（三态表之后）新增通道条：指针红线 §二豁免门槛 + 标注要求（执行人 + 时间 + 依据指针）+ 两条 [禁止]；页脚 2.4→2.5 | 一致 |
| D5 | 不新增机械检查器 | diff 文件清单 12 个，无新增检查器 / 测试文件；守卫输出与改动前形态一致 | 一致 |
| D6 | 方案 B（验证即用例）记长期方向不实施 | `openspec/changes/allow-verification-mutations/design.md` D6 记备忘；无 RBAC / Job 用例代码 | 一致 |

**Non-Goals 兑现**：`norms/AGENTS-deploy.md` 零改动（diff 无此文件）；admit / tidy / discard 的标准文件零改动；红线 L16 / L17 / L18 / L20 原文零改动（diff 上下文行逐行核对）。

## 四、Code Pattern Consistency

- 页脚元数据：两文件均单行「最后更新」（2026-11-08）+ 单行「版本」（2.0 / 2.5），无重复行，递增合规。
- 模态标记：新增条文统一 `[必须]` / `[禁止]` 方括号标记，无加粗充当模态、无 SHALL/MUST。
- 文件落点：单一权威落 `skills/_shared/references/`、随包标准落 `skills/and-feature-qualify/references/`，装配面镜像 `.opencode/skills/` 同步（`local_copy_sync.py` mirrored=0；`check_skill_copy_sync.py` 0 处不一致）。
- 无显著模式偏差。

## 五、守卫重跑（本核对时点实测）

| 守卫 | 结果 |
|------|------|
| `check_norms.py . --format text` | errors=0 warnings=0 |
| `check_skill_contracts.py` | 0 处命中（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / frontmatter 0） |
| `check_skill_copy_sync.py` | 0 处不一致 |
| `check_verification_pipeline.py` | 0 处违规 |
| `check_no_action_verbs.py` | 0 处命中 |
| `check_skill_residue.py` | 0 处命中 |
| `pytest test_check_norms / test_check_skill_contracts / test_check_verification_pipeline` | 30 passed |

## 六、Findings

- CRITICAL：无（可复核 CRITICAL 数：0）。
- WARNING：无。
- SUGGESTION：无。

## 七、最终判定

No critical issues, warnings, or suggestions in the checks that ran. 规范型条目的语义正确性（五门槛可判定性、通道协议完备性）由本报告第三节逐条留痕；归档门禁由 admit 侧按其标准复判。
