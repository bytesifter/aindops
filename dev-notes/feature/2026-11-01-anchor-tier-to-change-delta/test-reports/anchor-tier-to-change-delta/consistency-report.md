# change↔代码一致性核对报告

- **变更**：`anchor-tier-to-change-delta`
- **档位（profile）**：`delivery`
- **核对时间**：2026-11-01
- **核对方式**：只读（`openspec validate --strict` + 产物与代码逐条对照；无代码或 change 产物修改）
- **结论：可复核 CRITICAL 数：0**

## 一、核对范围

| 维度 | 结果 | 说明 |
|------|------|------|
| 完整性 | 10/10 任务 | `openspec instructions apply` → `state: all_done`；`--completeness-only` → `complete` |
| 正确性 | 不适用 | change 声明 `skip_specs: true`，无 delta 需求；需求映射与场景覆盖不适用 |
| 一致性 | 逐条对齐 | design D1 / D3 / D4 / D5 与实现、标准文本对照 |

## 二、设计决策 ↔ 实现对照

| 决策 | 设计要求 | 实现证据 | 判定 |
|------|----------|----------|------|
| D1 判据换锚 | 增量扣除 `dev-notes/test-reports/`、`openspec/changes/` 后全为 `.md`（或为空）→ 档位 1 | `skills/_shared/worktree_merge_check.py:96`（`DOC_SUFFIXES`）、`:103`（`TIER_EXCLUDES`）、`:219`（`delta_tier`） | 一致 |
| D3 基准与降级 | `merge-base <base> HEAD`；`base` 默认 `master`，缺失退 `origin/master`；不可得回退关键词并留痕 | `skills/_shared/worktree_merge_check.py:93`（`DEFAULT_BASE_REFS`）、`:171`（`resolve_base`）、`:204`（`changed_files`）、`:621`（`judge` 回退分支） | 一致 |
| D4 输出只增不改 | 新增 `tier_basis` / `tier_trigger_files`，既有字段不变 | `skills/_shared/worktree_merge_check.py:621`（档位 1 返回）、`:696` 前后（档位 2 返回） | 一致 |
| D5 先分类再计数 | 先出增量清单再判类型；`reasons` 保持阻断语义 | `delta_tier` 分离 `products` / `excluded` / `trigger`；`reasons` 仅收 G3 阻断项 | 一致 |
| D2 口径分工 | 标准内记明任务分类（关键词）与门禁档位（增量）的分工 | `skills/and-feature-admit/references/integration-standards.md` §三「两个消费者」段 | 一致 |

## 三、测试先行证据

| 用例 | 位置 | 覆盖 |
|------|------|------|
| 纯 `.md` 增量（含台账 / 证据）→ 档位 1 | `skills/_shared/tests/test_worktree_merge_check.py:646` | D1 正例 + 排除规则 |
| 含非 `.md` 产物 → 档位 2，触发清单只列 `.py` | `skills/_shared/tests/test_worktree_merge_check.py:672` | D1 反例 + D5 可复核性 |
| 增量不可得 → 回退关键词 | `skills/_shared/tests/test_worktree_merge_check.py:695` | D3 降级 |

## 四、CRITICAL

无。

## 五、WARNING

无。

## 六、SUGGESTION

1. **增量按提交计，未提交改动不进档位判定**
   位置：`skills/_shared/worktree_merge_check.py:204`
   现状：`changed_files` 用 `git diff <merge-base> HEAD`，工作树中未提交的文件不参与档位判定。
   影响：若在有未提交代码时跑门禁，可能误判档位 1。本流程中门禁在准出提交后执行，故当前无实际风险。
   建议：保持现状；后续如需更严，可把 `git status --porcelain` 的未提交路径并入触发清单。

2. **运行期副本使触发文件成对出现**
   位置：`skills/_shared/worktree_merge_check.py:103`
   现状：`skills/**` 与 `.opencode/skills/**` 同源同改，`tier_trigger_files` 会成对列出。
   影响：只是可读性噪声，不影响档位结论。
   建议：不处理（副本必须与源一致），在收口报告中按「源文件」计数即可。

## 七、附：附加检查（不计入测试计数）

按 `./norms/AGENTS-test.md` §一 的测试对象边界，下列静态属性检查不计入 `summary.json` 计数桶，仅作附加记录：

| 检查 | 命令 | 结果 |
|------|------|------|
| 规范一致性 | `python skills/_shared/tests/check_norms.py .` | errors=0 warnings=0 |
| skill 契约 | `python skills/_shared/tests/check_skill_contracts.py` | 0 处命中 |
| 副本同步 | `python skills/_shared/tests/check_skill_copy_sync.py` | 0 处不一致 |
| change 校验 | `openspec validate anchor-tier-to-change-delta --strict` | valid |
| 镜像刷新 | `python skills/_shared/local_copy_sync.py` | mirrored 0（进入验证前已同步） |
