# change↔代码一致性核对报告：converge-dev-notes-action-taxonomy（本轮 qualify 步骤 4 重取）

- **结论字段**：可复核 CRITICAL 数：**0**
- **档位（profile）**：delivery
- **核对时刻**：2026-11-08（merge master 431cc2a 之后、推送之前）
- **核对对象口径**：`_shared/worktree_branch_changes.py` 本步重取——branch 来源 `converge-dev-notes-action-taxonomy`（complete 24/24）入核对；untracked 来源 `converge-dev-notes-strata`（in-progress）**核对不适用**：propose 阶段产物（proposal / design / tasks，无实现物声明），任务待办为其预期态而非不一致，留痕不判 finding。

## 一、核对方法

openspec CLI 无独立 verify 动词（仅 validate，产物格式校验已过），按 verify-standards §三 以只读 AI 核对执行：change 产物声明（tasks 24 项、design 决策、proposal What Changes）逐面对照代码与仓内现状证据；本轮相对上轮全量验证（verify-legacy-paths.md）的增量仅 master 3 个纯文档提交（analysis / governance 报告），逐一判定其不触及实现面。

## 二、声明面 vs 代码证据（分组核对）

| 声明面 | 代码/仓内证据 | 判定 |
|--------|--------------|------|
| 引擎新行为（迭代基路径 `dev-notes/feature/`、docs_triad、FINGERPRINT_EXCLUDES、G3 not_applicable） | 引擎实测（本轮）：`allowed: true`、`iteration_status: ok`、`docs_triad` 全 ok、e2e=skipped（豁免通道一等结局）；七分支 iteration_status 抽查上轮全 ok + archive 误读负例拒绝 | 一致 |
| 入口新行为（迭代目录反查、证据落点） | 契约测试本轮 93 pass（(6n) 页脚守卫证明 `dev-notes/feature/` 反查生效）；SKIP 7 项均为集群段约定 | 一致 |
| 规范落点（AGENTS-docs §1.8 七条目、AGENTS-test §3.2、agents-defaults layout） | 上轮全仓旧路径检索真残留 0（8.2 节，含 2 处误中排除说明） | 一致 |
| 存量迁移（六迭代目录入 feature/、三树归档、平文件子目录化） | 上轮 8.3 端到端复测表 + `git show 08f83a9` / `d7de9e2` 提交内容 | 一致 |
| 引擎排除面常量 | `skills/_shared/worktree_merge_check.py:147` `FINGERPRINT_EXCLUDES = ("test-reports", "governance", "archive")`（本轮复核命中） | 一致 |
| 本轮 master 增量（3 提交：analysis 1 + governance 2） | `git diff --name-only HEAD...master` 全部为 dev-notes 文档报告，不触及 norms / skills / deploy 实现面 | 无新不一致面 |

## 三、finding 分组

- **CRITICAL**：无。
- **WARNING**：无。
- **SUGGESTION**：
  1. （无位置证据）admit 准入时 master 集成验证将在集群环境三层全跑，本机直跑形态的 SKIP 7 项届时以真实出证补齐——非本轮义务，留作 admit 阶段预期动作。

## 四、判定依据说明

全部判定引用可直接复核的位置（引擎实测输出、契约测试输出、文件行号、提交哈希），无「关键词未命中」类无位置证据的 CRITICAL。本轮 merge 增量（`431cc2a`）经文件清单逐一核对不触及 change 实现物，上轮全量验证结论继续有效且本轮重跑（pytest 288 / 契约 93-0-7 / bash -n rc=0 / npm test 100）实证未回归。
