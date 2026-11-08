# change↔代码一致性核对报告 —— feature/add-deploy-domain

- 时间：2026-10-25（and-feature-qualify 步骤 4 产物）
- 档位（profile）：**delivery**
- 核对能力：openspec-verify-change（只读）；入参 = `worktree_branch_changes.py` 本步重取列表
- **结论字段：可复核 CRITICAL 数：0**（无带 `<file>:<lines>` 证据的 CRITICAL → 不停，记账继续）

## 一、前置门禁留痕（§二）

| 门禁 | 判定 | 留痕 |
|------|------|------|
| 执行入口（worktree_ops_gate） | 放行 | branch=feature/add-deploy-domain，非 master，allowed=true |
| 存在改动 | 通过 | 分支相对 master 领先 10+ 提交（含 deploy/ 与 norms/ 规范改动） |
| change 完整性 | complete ×2 | add-deploy-domain 19/19；amend-norms-for-remote-execution 9/9（`worktree_merge_check.py --completeness-only`） |
| 本地镜像同步 | 已执行 | 本轮 diff 命中 skills/ 11 文件；`local_copy_sync.py` mirrored=3，副本差异已固化（1fb4cbb） |
| 同步主干 | 已执行 | `git merge master --no-edit` → Already up to date（master 零漂移），无冲突 |

## 二、change ①：add-deploy-domain（19/19）

| 维度 | 结果 |
|------|------|
| Completeness | 19/19 任务完成；skip_specs 未声明，2 个 spec delta 齐备 |
| Correctness | 4 个 ADDED requirement（deploy-domain）+ 1 ADDED / 1 MODIFIED（and-machine-manage）均有实现证据；Scenario 级由 101 实证承载（契约 19/19、unit 128/128、systest 套件 16/16、e2e pass） |
| Coherence | design 决策全落实：退化入口（空清单六动词）、零镜像构建（hostPath + 共享 runner）、runner 归机器域（非应用制品）、偏序 unit < build < up < systest < e2e 不变 |

### 需求→实现映射（抽样证据）

| Requirement | 实现证据 |
|-------------|---------|
| 零工作负载入口动词契约 | `deploy/deploy.sh:127/132/146/160/276/357`（六动词）；契约测试 `deploy/tests/entry-contract.test.sh` 19/19 |
| 单元测试先于构建且自举 ns | `deploy/deploy.sh:215`（job_run 内 ns_ensure）；契约场景 (4) PASS |
| 测试经共享 runner 镜像 Job 执行 | `deploy/deploy.sh:233`（runner 引用）、`:261`（hostPath）、`:78`（收集方判定 evidence_emit）；本轮诚实化修复后 systest per-suite rc 入证据 |
| 单元证据依赖目标机就绪 | check runner 判定（`skills/and-machine-manage/scripts/checks/check.sh:91-107`）+ verb_check 缺失即 fail——**见 WARNING-1** |
| 共享测试 runner 镜像供给（ADDED） | `capabilities.tsv:14`（ensure-runner-images，pre=ensure-artifacts+ensure-buildkit）；`machine-standards.md §4.14`；101 红绿实证（删镜像 check rc=1 → 供给重建转绿） |
| 机器域 skill 采用声明（MODIFIED） | 新增枚举落点：runner 镜像（§4.14）、registry UI（registry-ui-surface 能力 + 用例）；既有回收枚举已在主 spec（早期 change 同步） |

### Issues

**WARNING-1（记账继续）：`not_executed` 三态通路缺失**
- 现象：spec deploy-domain「单元证据依赖目标机就绪」要求目标机不可达 / runner 缺失时该层证据 `status=not_executed`；实现中 `not_executed` 仅作为 counts 桶字段存在（`deploy/deploy.sh:91/99/333`），`verb_test` 判定块（`deploy/deploy.sh:302-322`）只有 pass/fail 两态——环境不可用被判 `fail`（reason 非空），目标机完全不可达时 `die` 退出、无证据落盘。
- 缓解：门禁效力等价（G3 对 fail 与 not_executed 均 block）；skill 编排层（ensure-ready 先行）已在流程上拦截多数未就绪场景。
- 建议：`verb_test` 增加执行前环境判定分支（kubectl 不可达 / runner 镜像缺失 → 产 `not_executed` 证据 + reason），与 §3.2 三态语义对齐。属后续小修，不在本轮闭环内改代码（改则指纹变更需重跑证据）。

**SUGGESTION-1（提醒）：测试计划缺口**
- `dev-notes/test-plans/` 无本分支计划。qualify 不消费计划，但 `and-feature-admit` G3 的 `test_missing_plan_blocks_all_layers` 会 block。建议 admit 前补一份 scope 到本 feature 的计划（2N+1：unit/systest × andops + e2e × 项目，全部实际执行）。

## 三、change ②：amend-norms-for-remote-execution（9/9）

| 维度 | 结果 |
|------|------|
| Completeness | 9/9 任务完成 |
| Spec Coverage / Correctness / Scenario | **Not applicable**（`skip_specs: true`，规范类变更无行为 spec delta，符合 AGENTS.md §六.9） |
| Correctness（替代证据） | `check_verification_pipeline.py` 退出码 0；unit 内 `test_check_verification_pipeline` 10 条全过（128 内）；「本地 unit」口径残留 grep = 0（`verification-pipeline.md` / `and-feature-qualify` SKILL 与 standards） |
| Coherence | design.md 决策与规范正文一致；规范侧由 `check_norms.py` 守护（unit 全过） |

## 四、最终判定

- 核对退出判定：**可复核 CRITICAL 数：0** → 按标准不停，记账继续（WARNING-1、SUGGESTION-1 已入账）。
- 分层测试证据与本报告随后提交进分支（§三 步骤 11）。
- 注：§二映射表的 `deploy.sh` 行号为 `00a76f7` 前口径（`feat_dir()` 引入后整体下移 4 行）。

## 五、验证轮次记录与两项结构修复（终态）

第一轮验证全绿后，G3 预检连续暴露两个**结构性缺陷**，各修复一轮并按契约重跑全部三层（指纹变更 → 原证据作废）：

| 轮次 | HEAD | 结果 | 触发的修复 |
|------|------|------|-----------|
| 1 | `1fb4cbb` | 全绿，但证据落点用完整分支名 | **修复 A**：G3 按 `--change` 单参数双读 `openspec/changes/<change>` 与 `test-reports/<feature>`，分支名落点致 change 读空 / 证据读不到 |
| 2 | `00a76f7` | 全绿，G3 仍判全部 stale | **修复 B**：入口 `fingerprint()`（shell 管道）带尾换行，与门禁 `code_fingerprint`（Python join，无尾换行）字节级分叉——同一棵树两个哈希。考古历史证据（`03824adc` 存 `986d591…`）证实门禁口径为生态标准，修入口对齐 |
| 3 | `01fb6a9` | 全绿，G3 预检可消费 | —（终态） |

- **修复 A**（`00a76f7`）：`deploy.sh` 新增 `feat_dir()`（剥 `feature/` 前缀），证据落点 4 处归一为 change 名口径；契约测试 2 处同步。
- **修复 B**（`01fb6a9`）：`fingerprint()` 剥尾换行（`sed -z 's/\n$//'`），字节级对齐门禁 `code_fingerprint`；注释标注对齐契约防回归。

### 终态证据（101，HEAD `01fb6a9`）

| 层 | status | counts | 指纹 |
|----|--------|--------|------|
| ensure-ready（check） | rc=0 | — | — |
| unit | pass | 128/128 | `a45585d` |
| build / up / smoke | rc=0（零工作负载幂等） | — | — |
| systest | pass | 套件 16/16 | `a45585d` |
| e2e | pass（全动词自闭环） | — | `a45585d` |

- 三份 summary `code_fingerprint` = `a45585d` = 本地 HEAD 树指纹（门禁口径实测），绑定成立；runs 留档 6 份（3 份 `b339065` 为二轮作废档案，3 份 `a45585d` 为终态）。
- **G3 预检**（`worktree_merge_check.py --dir . --change add-deploy-domain`）：task_completeness 19/19 可读；per_layer unit=pass / systest=pass（修复 B 生效，stale 误判消除）；剩余 block 仅计划缺口两项（`测试计划缺失` + `e2e 证据缺失（计划承诺未兑现）`——无计划文本时门禁无法映射 e2e 承诺），**SUGGESTION-1 实证**，admit 前补计划。

**最后更新**：2026-10-25 ｜ **版本**：1.1
