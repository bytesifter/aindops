# change↔代码一致性核对报告（feature/remove-specs）

- 时间：2026-10-25（qualify 闭环步骤 4 产物）
- 核对能力：openspec-verify-change（只读，宿主逐个喂入三 change）
- 档位（profile）：**delivery**（判定规则：仅带 `<file>:<lines>` 证据的 CRITICAL 停下，其余记账继续）
- 门禁口径（步骤 2 重取）：`worktree_branch_changes.py` → 3 change：`remove-specs`（27/27）、`converge-openspec-workbench-norms`（9/9）、`fix-entry-test-contract`（9/10）

## 结论

**可复核 CRITICAL 数：0**（另有 1 项「未完成任务」finding（fix change 4.2）经人判消解——判为 qualify 阶段任务放行，留痕见下，不计入未消解计数）

三 change 均声明 `skip_specs: true`（`.openspec.yaml`），Spec Coverage / Requirement Implementation Mapping / Scenario Coverage 三检查按核对规则记 **Not applicable**（不占跳过计数、不影响归档评估）；核对实际运行维度为 Task Completion + Design Adherence + Code Pattern Consistency。

## 逐 change 核对

### 1. remove-specs（27/27 all_done）

| 维度 | 结果 | 依据 |
|------|------|------|
| Completeness | ✓ 27/27（`openspec instructions apply` state=all_done） | 门禁 completeness-only verdict=complete |
| Correctness | Not applicable（skip_specs） | — |
| Coherence | ✓ 设计决策已落地 | 见下 |

实现证据：`openspec/specs/` 目录已不存在（0 文件，13 份 spec 全删）；守卫四面化落地——`skills/_shared/tests/check_skill_contracts.py:12`（I3 指针式 spec 声明**已退役**）及 I1 四面不变式（原第五面 spec 目录随机制删除）；宪法重写落地——`AGENTS.md:122`（§六.9 openspec/ 仅作变更工作台，不设 specs；内容归 norms/skills/cli/config context）；内容归属承接——`openspec/config.yaml:4`（context:）承载项目放置规则。Code Pattern：守卫脚本与 `_shared/tests` 既有体例一致（不变式编号 + 用例同目录），无偏差 finding。

### 2. converge-openspec-workbench-norms（9/9 all_done）

| 维度 | 结果 | 依据 |
|------|------|------|
| Completeness | ✓ 9/9（state=all_done） | completeness-only verdict=complete |
| Correctness | Not applicable（skip_specs） | — |
| Coherence | ✓ | 见下 |

实现证据：路由行更名——`AGENTS.md:52`（「OpenSpec 变更工作台规范」）；台账词条——`norms/retired-names.yaml:85`（new: OpenSpec 变更工作台规范，since 2026-10-25，全台账 24 词条）；守卫面（附加检查，不计数）：旧名 0 命中、活跃面仅台账自身 allow 豁免。Code Pattern：词条体例与既有 `- old:/new:/since:` 一致，无偏差 finding。

### 3. fix-entry-test-contract（9/10，state=ready）

| 维度 | 结果 | 依据 |
|------|------|------|
| Completeness | 9/10（1 项未勾，见 finding C1） | completeness-only verdict=incomplete |
| Correctness | Not applicable（skip_specs） | — |
| Coherence | ✓ 六项设计决策与实现逐条对齐 | 见下 |

设计决策 ↔ 实现证据（design 决策 N ↔ 落点）：
1. 修 producer 不修 gate：`deploy/deploy.sh:87`（e2e 落点特判 `latest/e2e/`，无 app 段）↔ G3 门禁零改动
2. unit 双 Job 单应用单证据：`deploy/deploy.sh:222/:245`（UNIT_PY_SCRIPT 双目标 pytest / UNIT_CLI_SCRIPT）、`:260`（job_image_for → RUNNER_NODE_IMAGE 实际消费）、`:346`（verb_test for spec_app 循环）
3. CLI junit 通路：`deploy/deploy.sh:245-257`（npm ci → build → node --test junit reporter，package.json 零改动）
4. rc=2 前置失败语义：`deploy/deploy.sh:358`（not_executed + reason，记账不阻断）
5. 契约测试挂 e2e 宿主侧 + 瘦身（实施修正已回写 design）：`deploy/deploy.sh:407-410`（AM_CONTRACT_GUARD 空时宿主侧调用）；`deploy/tests/entry-contract.test.sh:72`（GUARD=1 防递归）、`:74`（(6) 断言归位 `latest/e2e/summary.json`）、`:34`（cleanup 证据沙箱 case 守卫）；systest glob 未扩
6. skip_specs：`.openspec.yaml` 声明生效（validate 3/3 过）

Code Pattern：deploy.sh 沿既有体例（单引号容器脚本常量、case 动词分派、evidence_emit 收集方派生 status）；契约测试沿用 `t()` 断言助手与场景编号注释，无偏差 finding。

## Findings 分组

### CRITICAL（1 项，经人判消解）
- **C1** fix change 任务 4.2「全链验证」未勾（`openspec/changes/fix-entry-test-contract/tasks.md`）。判定依据：completeness-only verdict=incomplete（1/10）。**人判留痕**：该任务语义即「经本轮 qualify 目标机链路执行三层验证」——执行载体是 qualify 闭环自身（步骤 7-10），不存在「先完成再验证」的时序；经人确认按「G3 试跑过后勾 4.2 再随证据提交」顺序执行，判为 qualify 阶段任务放行，非 apply 未完成。消解动作 = 本轮闭环步骤 7-13 完成后勾选并随证据提交。

### WARNING（2 项，记账继续）
- **W1** master 侧 `latest/e2e/andops/` 错位证据残留（收口侧遗留，属 master 已知缺陷，本分支不修）。判定依据：**无位置证据**（残留位于目标机 master worktree 证据面，非本仓 file:lines）；本 change 落地后新证据即为契约路径，残留由 master 侧后继清理。
- **W2** unit 双 Job 的预期计数（andops ≈148 / cli ≈100）为静态推断，尚未经运行时证据核实。判定依据：**无位置证据**（待本轮步骤 7 产出 junit 后核对）；偏差不阻断，如实记账进证据 report.md。

### SUGGESTION（0 项）

## 前置留痕（qualify 闭环步骤 0-4）

- 入口门禁：`worktree_ops_gate.py` allowed（branch=feature/remove-specs，非 master）
- 完成性判定：remove-specs complete（27/27）、converge complete（9/9）、fix incomplete（9/10 → 人判放行，见 C1）
- 本地镜像同步：diff vs master 命中 `skills/`（14 文件）→ 运行 `local_copy_sync.py`，结果 `{"mirrored": 0, "removed": 0}`（运行期副本已一致，本会话早期轮次已同步）
- 同步主干：merge master = Already up to date（master 5c757bf = merge-base，HEAD b9d5a5b）
- 固化提交：b9d5a5b「fix(deploy): 入口三层契约修复并固化三 change 收口产物」（16 files）

**最后更新**：2026-10-25 ｜ **版本**：2.0（覆盖 2026-10-25 早期双 change 口径的 1.x 版）
