# 准出报告（and-feature-qualify · feature/fix-recycle-snapshot）

- 档位（profile）：`delivery`
- 验证标准版本：`references/verify-standards.md` 2.7（2026-11-11）
- 代码指纹：`195acd9c156342b4c13950180242bb38772b7f3d1dfb6a494383812d12ddaf5d`（`code_fingerprint`，四层证据同指纹）
- 执行入口：`feature/fix-recycle-snapshot`（worktree `.agents/worktrees/fix-recycle-snapshot`）
- 迭代：`dev-notes/feature/2026.11.12-fix-recycle-snapshot/`（`**change 清单**：close-reclaim-chain`）

## 要点（先看这里）

- 本轮验证：**全链绿**——三层全跑（unit 2 单位 / systest 1 / e2e 1）+ 静态检查 1 项，11 步无阻塞；合并门禁 `allowed=true`。
- 证据：3 层 + 1 检查，全部 `status=pass`、同指纹 `195acd9c`（unit andops 365/365、cli 112/114（2 skipped）、systest 28/28、e2e pass、shell-syntax rc=0）。
- 需要你处理 / 异常：无。存量归零 episode 的四态账见 `dev-notes/governance/20261112-142700/`；新增「契约测试 ns 泄漏」一条待台账登记（去向见下）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | `complete` | `--completeness-only`：total 23 / done 23 / incomplete 0 / verdict complete |
| 迭代解析 / 三件套齐备 | 迭代=ok；R=ok / D=ok / T=ok；互引=ok | `worktree_merge_check.py` 的 `docs_triad` 机械值；AI 语义结论：R-1…R-7 → D1…D5 → 三层 needed 链覆盖成立 |
| 形态声明 / 复核结果 | 未声明（非纯文档） | `pure_doc.declared=null`、`review=not_declared`；本轮触及代码与规范，豁免不适用 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` 末次 `mirrored 8`（P3 后）；P4 后 `mirrored 0`（无新增 skill 变更） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 5 段提交（P1 `a2329bb4` → P2 `830e9362`/`0c45905d`/`fa462b14`/`1abf1f3a` → P3 `af80d27f` → P4 `82af970f`） |
| 2. 同步主干 | 执行 | `git merge master` 干净（master 前进 1：`issues.md` 台账行） |
| 3. 冲突解决 | 不适用 | 无冲突（`ort` 自动合并） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 **0**；明细见 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/fix-recycle-snapshot`；末次推送随证据提交 |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/feature/fix-recycle-snapshot`（HEAD `285100b2`） |
| 7. 单元测试 | 执行 | `test --layer unit`：andops pass（365/365）、cli pass（112/114，2 skipped） |
| 8. 构建 / 部署 | 执行 | `build` rc=0、`up --env test` rc=0；`check --json` = `{"overall":"pass"}` |
| 9. 系统内 / 端到端 | 执行 | systest pass（28/28，async 提交 → wait rc=0 → collect）；e2e pass（build→up→check→smoke→recycle×2→entry-contract） |
| 10. 证据 | 执行 | 落 `dev-notes/feature/2026.11.12-fix-recycle-snapshot/test-reports/latest/{unit,systest,e2e,checks}/`，已回传入库 |
| 11. 提交并推送 | 执行 | 证据与本报告随分支提交并推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 任务 4.4 | 归档 2 个归档就绪 change 未在本轮执行，改为 `Workflow follow-up` | `AGENTS-openspec.md` §六：归档 [必须] 在 master 侧执行，[禁止] feature worktree 归档；范围未缩小，只是执行场地归 admit |
| 任务 2.6 | 对象侧对账落在 `test --collect` 而非 `sweep_orphans` | 既有契约测试 `(9-c)`：async 提交路径 [禁止] `get job` 轮询；已同步 design D3 与任务文本 |
| 任务 2.1/2.3 | 判据解耦按 **B 方案**（用户评审选定）落地，`(5-e)` 由「rc=2 零删除」改写为「判据不可得 rc=0 + `ns` 照删」 | design D2「备选与否决 (b)」；契约测试同步改写，语义收窄已入报告 |
| 内容面 | 声明 `code`，未运行 norm / design 审计 | 本轮材料面为入口与共享引擎；规范 / skill 文本改动由 `check_norms`（errors 0）与 `check_skill_contracts`（0 命中）确定性覆盖，改动为口径与指针重排 |

## 三件套语义对齐结论（AI 判定）

`requirements.md` R-1…R-7 → `design.md` D1…D5 → `test-plan.md` 三层 `needed` 的链覆盖成立：R-1 契约（D1/D5 + unit）、R-2 入口判据（D1/D2/D3 + systest/e2e）、R-3 持有期（D4 + systest）、R-4 tidy（D5 + unit）、R-5 discard（D5 + unit）、R-6 admit（D5 + unit）、R-7 归零（治理报告留证，不另跑层，已在 test-plan「覆盖取舍」写明）。无 R 项缺层、无 needed 层无断言。

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|---|---|
| 契约测试命名空间泄漏：`andops-contract-*` 30 个、最老 3 天（cleanup 只回收本轮 `BRANCH`/`ITER_BRANCH`，历史轮次不回收） | **待登记新 F 项**（admit 轮写入 `dev-notes/issues.md`）；承接 change 待立（`prune-contract-ns`，判据 = 按 `andops-contract-<前缀>` 枚举 + 测试结束即删）；本轮已一次性清零 |
| F-21 / F-15 / F-23 / F-24 / F-29 | admit 轮按本 change 与 `governance/20261112-142700` 四态账关闭；F-23 的归档部分随 admit 的 master 侧动作收口 |
| 治理报告此前只记「2 个 ns 残留」而实测 37 个 | 已在 `reclaim-contract.md` §二 固化「对账即全量枚举」，本轮据其执行 |

## 图例

`remaining`/`missing`/`stale` = 未执行或证据过期；`pass` = 证据齐全且指纹匹配；`approved` = 人判放行；`not_applicable` = 义务不适用（非缺失）；`skipped` = 显式跳过（带理由）。

**最后更新**：2026-11-12
**版本**：1.0
