# 全量验证留痕（8.1 / 8.2 / 8.3）

- 执行时刻：2026-11-08（feature/converge-dev-notes-action-taxonomy 工作树，迁移完成后）
- 执行环境：本机（无 kubectl；契约测试集群段按文件自身约定显式 SKIP，全量复跑归测试机）

---

# qualify 收尾轮留痕（2026-11-08 第二轮：master 同步 + 证据补齐 + 推送）

## 步骤结局表（三态判定）

| 步骤 | 结局 | 记录 |
|------|------|------|
| 固化 | 不适用 | 工作区唯一未跟踪项 `openspec/changes/converge-dev-notes-strata/` 为**下一期 change 的 propose 产物**，不属于本迭代内容，显式排除不提交（[禁止] 混入本分支）；本迭代代码改动已全部随 49a58a5 提交 |
| 同步主干 | 执行 | `git merge master --no-edit` → `431cc2a`，ort 策略零冲突，仅带入 3 个纯文档文件（analysis 1 / governance 2） |
| 冲突解决 | 不适用 | 零冲突 |
| 一致性核对 | 执行 | `consistency-report.md`（本步重取口径，含 untracked 本期产物「不适用」判定），可复核 CRITICAL 数 0 |
| 推送 | 执行 | `git push -u origin feature/converge-dev-notes-action-taxonomy`（见下） |
| 检出/部署 | not_executed | env=auto，本机无 kubectl，目标机集群链未就绪（上轮同约定）；不阻断闭环 |
| unit | 执行 | 见 9.1 |
| build/up | 不适用 | 零工作负载 + 集群链未就绪 |
| systest | 执行 | 见 9.1 |
| e2e | 表态豁免 | test-stances `not_needed`（理由非空），无证据义务 |

## 9.1 证据补齐（G3 正式形态）

上轮留痕为单文件形态，引擎门禁（`worktree_merge_check.py`）无法寻址（per_layer missing）。本轮按引擎模型 B 补齐正式证据（counts 从实测输出派生，指纹现场计算）：

| 证据 | 命令 | 结果 |
|------|------|------|
| `latest/unit/andops/` | `python -m pytest skills/_shared/tests/ -q` | 288 passed |
| `latest/unit/cli/` | `npm test`（cli/；本轮补装 node_modules 后通过） | tests 100 / pass 100 / fail 0 |
| `latest/systest/andops/` | `bash deploy/tests/entry-contract.test.sh`（Git Bash） | pass=93 fail=0 skip=7 |
| `latest/checks/shell-syntax.json` | `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` | rc=0 |

- 代码指纹（merge 后）：`c581ff16a2e17b6e64fa632149c431eb0fbbf6f0b97aebc9d2b9e0345b01876e`
- carrier 字段按引擎存量兼容通道省略（声明 shared-runner，实际本机直跑；谎报 carrier 会被对账判 stale），执行环境在各 report.md 披露
- 引擎复跑：**allowed: true**，per_layer unit=pass / systest=pass / e2e=skipped，shell-syntax=pass，evidence_source 三份全部寻址本迭代

## 9.2 完整性与三件套门禁留痕

- `--completeness-only`：`{total: 24, done: 24, verdict: complete}`（人判：apply 已完成，准出放行）
- docs_triad：requirements / design / test-plan 全 ok，cross_refs ok；iteration_status ok

## 9.3 镜像同步

- 本轮（自上轮验证后）无 skills/ 改动（merge 增量纯文档）→ `local_copy_sync.py` 不适用（本轮未改 skills/）

---

## 原上轮记录

## 8.1 引擎与入口全量

| 命令 | 结果 | 退出码 |
|------|------|--------|
| `python -m pytest skills/_shared/tests/ -q` | 288 passed | 0 |
| `bash deploy/tests/entry-contract.test.sh`（Git Bash） | pass=93 fail=0 skip=7 | 0 |

注：契约测试 SKIP 7 项 = (1)(2)(3)(5r)(6)(6d)(6i) 目标机链（需 kubectl + 集群真实出证）；离线段 (5)(7)-(11)(6n) 全绿，(6n) 页脚守卫证明 `dev-notes/feature/` 反查已生效。

## 8.2 全仓旧路径检索（norms/ skills/ deploy/ docs/，*.md *.py *.sh *.yaml *.json）

| 模式 | 命中 |
|------|------|
| `dev-notes/\d{4}\.\d{2}\.\d{2}-`（顶层旧迭代路径） | 0 |
| `dev-notes/proposals` | 0 |
| `dev-notes/requirements` | 2（均非残留） |
| `dev-notes/test-plans` | 0 |
| `dev-notes/governance/<时间戳>.md` 平文件式落点 | 0 |

2 处命中说明：
1. `norms/agents-defaults.yaml:136` —— `_shared/templates/dev-notes/requirements.md` 为**模板文件路径**（模板目录名 `dev-notes/`），非旧树目录引用，正则字面误中。
2. `docs/architecture/data.md:38` —— 本迭代新写的「史前三树已归档至 `dev-notes/archive/`」说明行本身，预期保留。

活跃面真残留 0。

## 8.3 新布局端到端复核（`worktree_merge_check.py --dir . --branch <分支>`）

| 分支 | iteration | iteration_status | docs_triad（R/D/T/互引） |
|------|-----------|------------------|--------------------------|
| feature/add-async-test-verbs | 2026.11.07-add-async-test-verbs | ok | ok/ok/ok/ok |
| feature/windows-nginx-frontdoor | 2026.11.07-windows-nginx-frontdoor | ok | ok/ok/ok/ok |
| feature/align-deploy-data-lifecycle | 2026.11.08-align-deploy-data-lifecycle | ok | ok/ok/ok/ok |
| feature/align-machine-dashboard-catalog | 2026.11.08-align-machine-dashboard-catalog | ok | ok/ok/ok/ok |
| feature/allow-verification-mutations | 2026.11.08-allow-verification-mutations | ok | ok/ok/ok/ok |
| feature/restore-executor-quota-and-dash-idle-semantics | 2026.11.08-restore-executor-quota-and-dash-idle-semantics | ok | ok/ok/ok/ok |

负例（不误读 archive/ 与 test-reports/）：

- 不存在分支 `feature/no-such-iteration-xyz` → `iteration_status=missing`，reason「未找到 `dev-notes/feature/<YYYY.MM.DD>-no-such-iteration-xyz/`」，fail-closed。
- archive 内真实 change 名 `feature/add-capability-unit-selection` → `iteration_status=missing`，reason 仅指向 `dev-notes/feature/` 基路径——引擎不误读 `archive/` 与 `test-reports/`。
