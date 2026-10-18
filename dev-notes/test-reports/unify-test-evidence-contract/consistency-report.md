# change↔代码一致性核对 unify-test-evidence-contract

- 时间：2026-10-18 23:41:00
- 分支：feature/unify-test-evidence-contract
- 档位（profile）：delivery
- 核对对象：1 个 change（前置门禁口径，于本步重取 `_shared/worktree_branch_changes.py` → `complete`）
- 核对能力：openspec 自带 change 一致性核对（`openspec-verify-change`），只读

## 结论字段

可复核 CRITICAL 数：0

## 判定

| change | 任务完整性 | 需求兑现 | 判定 |
|--------|-----------|---------|------|
| unify-test-evidence-contract | 18/18（`worktree_merge_check.py --completeness-only` → complete） | 2 条 MODIFIED 需求逐条对照代码与规范，见下 | 通过 |

### 需求 → 证据对照

| 需求（delta spec） | 判定依据 | 状态 |
|-------------------|---------|------|
| `and-feature-qualify`「验证闭环产物」：证据按「层 × 应用」组织、双面（`summary.json` + `report.md`）、绑代码指纹 | `norms/AGENTS-test.md:87-110`（§3.2 证据体例与指纹规则）；`skills/_shared/templates/test-report.md`（体例 2.0）；`skills/and-feature-qualify/references/verify-standards.md` §六（落点表） | 兑现 |
| 同上「未执行的层仍产出证据」 | `norms/AGENTS-test.md:107`（[禁止] 以文件缺省表达未执行）；门禁对缺失与 `not_executed` 分列 `missing` / `not_executed`（`skills/_shared/worktree_merge_check.py:192`） | 兑现 |
| 同上「端到端证据不按应用拆分」 | `skills/_shared/worktree_merge_check.py:140`（e2e 固定取 `latest/e2e/summary.json`）；用例 `test_worktree_merge_check.py:214` 覆盖指纹剔除而非拆分 | 兑现 |
| `and-feature-admit`「合并门禁消费验证证据」：只读 `summary.json` 的 `status` / 指纹，[禁止] 解析正文 | `skills/_shared/worktree_merge_check.py:146`（`_evidence_result` 只读 JSON 字段）；旧散文解析路径（`parse_failures` / `NOT_EXECUTED_MARKERS`）已删除；`skills/and-feature-admit/references/integration-standards.md:38` | 兑现 |
| 同上「指纹不符视同未执行」 | `skills/_shared/worktree_merge_check.py:182-188`（`stale`）；用例 `test_worktree_merge_check.py:122` | 兑现 |
| 同上「跳过须理由，空理由判失败」 | `skills/_shared/worktree_merge_check.py:168-169`（`invalid_skips > 0` → `fail`）；用例 `test_worktree_merge_check.py:132` | 兑现 |

## CRITICAL

无（本核对未产出任何带 `<file>:<lines>` 证据的 CRITICAL）。

## WARNING

| 编号 | 内容 | 判定依据 |
|------|------|---------|
| W-1 | 门禁不校验「应用齐全性」：只判**存在的**证据，某应用漏交不会阻断 | `skills/_shared/worktree_merge_check.py:192`（`layer_status` 遍历 `latest/<层>/` 下已存在的 `summary.json`）；已在 `openspec/changes/unify-test-evidence-contract/design.md` 风险节登记，由准出侧按部署清单自检（`skills/and-feature-admit/references/integration-standards.md:40`） |
| W-2 | 计划的「不需要该层」无法用规范措辞表达：关键词命中即算「声明需要」，写「端到端 不适用」反而会被要求该层证据 | `skills/_shared/worktree_merge_check.py:50-53`（`LAYER_KEYWORDS`）、`:123-133`（`extract_declared_layers` 命中即声明）。本次计划因此改用「环境层」措辞规避（`dev-notes/test-plans/unify-test-evidence-contract/README.md:17`），建议后续把「不需要」改为显式标记 |

## SUGGESTION

| 编号 | 内容 | 判定依据 |
|------|------|---------|
| S-1 | 本仓无标准部署入口，`test --layer` 动词在本仓无宿主（契约已定义、实现属项目侧） | 无位置证据（契约见 `norms/AGENTS-deploy.md:83`；本仓无 `deploy/deploy.sh`，下游项目另开 change 落地） |

## 不作为门禁输入

本报告不参与 `and-feature-admit` 合并门禁（G3 只消费分层证据的 `summary.json`），仅为核对留痕。

**最后更新**：2026-10-18 ｜ **版本**：1.0
