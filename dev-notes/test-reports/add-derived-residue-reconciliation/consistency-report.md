# change↔代码一致性核对报告：add-derived-residue-reconciliation

- 时间：2026-10-24
- 档位（profile）：**delivery**（按 verify-standards §三 判定：带 `<file>:<lines>` 证据的 CRITICAL 才停）
- 核对方式：只读（openspec-verify-change 能力；[禁止] 修改代码或 change 产物）
- 入参（口径重取）：`_shared/worktree_branch_changes.py --dir . --base master` → `add-derived-residue-reconciliation`（complete，15/15）

## 结论

**可复核 CRITICAL 数：0** —— 无带 `<file>:<lines>` 证据的 CRITICAL；闭环继续，不触发目标塌。

## 门禁与前置留痕（verify-standards §二）

| 项 | 判定 | 理由 / 结果 |
|----|------|-------------|
| 执行入口 | 通过 | 当前会话 worktree 为游离态（HEAD detached `36e1db7`，非 master）→ 步骤 1 落 `feature/add-derived-residue-reconciliation` |
| 改动存在 | 通过 | 相对 master 35 文件 diff + 未跟踪 change 目录 |
| change 完成度 | **complete** | 口径脚本判定 15/15（`worktree_branch_changes.py` + `worktree_merge_check.py` 同源），无未完成 / 不可判定项，无需人判 |
| 本地镜像同步 | 已同步 | 改动命中 `skills/` → `local_copy_sync.py` 运行（验证前 mirrored 0——apply 阶段已刷，幂等）；测试的 skill = 本轮改的 skill |

## Summary

| 维度 | 状态 |
|------|------|
| Completeness | 15/15 tasks；3 个 MODIFIED requirement 全部落实现 |
| Correctness | 3/3 requirements 覆盖（机器域恒拒 / tidy 对账义务 / discard 二分回收） |
| Coherence | design D1-D5 全部遵循；0 偏离 |

## Completeness

- **Task Completion**：15/15（`openspec status` + 口径脚本双源一致）。无未完成任务。
- **Spec Coverage**：三份 delta 均为 MODIFIED（无 REMOVED / RENAMED）：
  - `and-machine-manage`「孤儿回收口径为『无主』」→ 实现：`skills/and-machine-manage/scripts/lib/floor.lib.sh:139-146`（`fl_owner_ns` 恒拒）+ `skills/and-machine-manage/scripts/act/act.sh:26`（闭集无 delete-ns）+ references 两处。✓
  - `and-env-tidy`「行为标准权威指针」→ 实现：`skills/and-env-tidy/references/governance-standards.md:52`（对账义务）+ `:100`（未观测三态）+ SKILL.md 义务行。✓
  - `and-feature-discard`「行为标准权威指针」→ 实现：`skills/and-feature-discard/references/discard-standards.md` §二（第二候选来源）/ §四 步骤 6（回收序列）/ §五（二分条款）/ §七（无运行时三态）。✓

## Correctness（Requirement / Scenario Mapping）

- 「ns 不在机器域孤儿回收口径内」→ 测试：`skills/and-machine-manage/tests/floor.test.sh`（ns 段 4 例：现存 / 基线 / 确认+orphan / 无锚，恒 DENY|G1）+ `tests/owner-coverage.test.sh`（闭集断言 MECH_OPS[cluster] 不含 delete-ns）。✓
- 「非选择性清空不受限」→ `cluster:reset` 仍在闭集（act.sh:26），`machine-standards.md` §五.1 / §七 判断指令 1b。✓
- 「集群侧对账只读且观测不可达须显性化」→ 标准文本锚点齐备（governance-standards §四 L52 / §八 L100、模板「派生残留（无主）」节 + 填写规则）；事故三环节走查记录于 tasks.md 任务 3.3 / 4.2。✓
- 「派生残留入受控废弃」→ `grep -D|--force` 核验：仅存在于未合并分支删除步（discard-standards.md:61，既有条款），派生残留对象全程仅经入口回收。✓

## Coherence

- **Design Adherence**：D1（annotation 优先矩阵 → §四 ①②③）✓；D2（恒拒优于修谓词，未引入锚点机制）✓；D3（载体/残留二分，原「候选对象（未合并）」零 diff）✓；D4（未观测挂义务非动词，规范 §七 只指针）✓；D5（recycle 失败记账继续，未加阻断）✓。
- **Code Pattern Consistency**：测试遵循既有 `t()` 桩式与「注入面先行」注释惯例（对齐 machine-env-prefix.test.sh / floor.test.sh）。

## Findings

### CRITICAL

（无）

### WARNING

（无）

### SUGGESTION

1. **无位置证据**（结构性残留，非缺陷）：`floor.lib.sh:32` 的 `FL_BASELINE_NS` 与 `fl_live_ns`（`floor-set.sh:70`）在 floor 侧已无消费方（`fl_owner_ns` 收敛恒拒后），当前仅 observe 面使用 `FL_LIVE_NS_CACHE`。建议后续 change 评估收敛定义点，避免双处维护基线清单。
