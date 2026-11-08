# 验证报告 align-machine-dashboard-catalog

- 时间：2026-11-08 00:24:51
- 分支：`feature/align-machine-dashboard-catalog`
- 档位（profile）：delivery
- 验证标准版本：`references/verify-standards.md` 2.4
- 代码指纹：`708ee06974c3661240c20ce2e6631efcf8cca375c52a0fc5683579495060d2a1`

## 要点（先看这里）

- 本轮验证：四份证据义务（unit×andops / unit×cli / systest×andops / e2e）+ 静态检查 `shell-syntax` 全部产出且通过，代码指纹 `708ee06` 与提交树一致；101 / 115 双机看板集合、folder、uid、tags、revision 与「无旧 uid 孤儿」实测一致。
- 证据：4 层产出 + 1 项静态检查（unit 281/281、cli 98 通过 2 跳过、systest 27/27 套件、e2e 全动词演练、`bash -n` rc=0），另附真机只读取证 `host-verify/` 与一致性核对报告。
- 需要你处理 / 异常：无。两台目标机 `provision` 均 rc=1，仅由**存量债务**（101：buildkitd 配额 / GC 收敛 / 执行器指标；115：GC 收敛）造成，非本变更引入，按 §七 记账继续（见「偏差记账」）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `_shared/worktree_merge_check.py --change align-machine-dashboard-catalog --completeness-only` → `total=14 / done=14 / incomplete=0`；`openspec instructions apply` 报 `14/14 complete`；`openspec validate --strict` → `Change 'align-machine-dashboard-catalog' is valid`（`skip_specs: true`，spec 工件按声明跳过） |
| 三方案齐备 | R=ok / P=ok / T=ok / 互引=ok | 按 `AGENTS-docs.md` §1.8 核对：`dev-notes/requirements|proposals|test-plans/align-machine-dashboard-catalog/README.md` 三份均存在且非空壳；requirements 指向 proposals 与 test-plans、proposals 指向 requirements 与 design、test-plans 指向 requirements 与 proposals，`docs_triad` 判 `requirements=ok / proposals=ok / test-plans=ok / cross_refs=ok`。三份为**本轮补课落盘**（此前缺失，门禁 fail-closed 拦下后按 §二 补课路径补齐，见「偏差记账」），且在固化提交 `77ab7f6` 内，故证据指纹覆盖含计划的树 |
| 本地镜像同步 | 已同步 | 改动命中 `skills/`（`and-machine-manage` 的 lib / provision 脚本 / 测试）；`python skills/_shared/local_copy_sync.py` → `{"mirrored":0,"removed":0}`（副本在固化前已同步，本轮复跑无差异） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `git switch -c feature/align-machine-dashboard-catalog` → commit `77ab7f6`（代码 + openspec change + 三方案） |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → `2905bda`，无冲突（带入本地 master 未推送提交 `198b0b3`） |
| 3. 冲突解决 | 不适用 | merge 零冲突，无解法需要 |
| 4. 一致性核对 | 执行 | `openspec-verify-change` 工作流（只读），入参于固化后**重取**（`worktree_branch_changes.py` → 1 个 change，source=branch）。`可复核 CRITICAL 数：0`；WARNING 1（design D4 未回写「集合一致跳过迁移窗口」分支，非行为冲突）+ SUGGESTION 1（`dashboard_domain()` 与清单表分置），均记账继续。明细见 `consistency-report.md` |
| 5. 推送 | 执行 | `git push -u origin feature/align-machine-dashboard-catalog` → `2905bda` 到达 Gitee（`origin/feature/...` 建立跟踪） |
| 6. 检出 | 执行 | 目标机 `fetch` + `git worktree add`：115 `~/.andops/worktrees/andops/feature/align-machine-dashboard-catalog`；101 同路径（任务 6.2 要求双机复核）。两处 HEAD 均 `2905bda` |
| 7. 单元测试 | 执行 | 115 经入口 `test --layer unit`：andops `281/281 pass`、cli `98 pass / 2 skipped / 0 fail`（carrier `shared-runner`）。先于构建执行，`check --json` 预探 `{"overall":"pass"}`。注：`check --env test --json` 在本仓静默无输出，按现行为改探 `check --json`（见「偏差记账」） |
| 8. 构建/部署 | 执行 | `build` rc=0（零工作负载，零镜像产出）、`up` rc=0（ns `andops-feature-align-machine-dashboard-catalog`）；入口未暴露 `warm` → 预热「不适用」 |
| 9. 系统内 / 端到端 | 执行 | `test --layer systest --app andops` → 27/27 套件 rc=0（含本变更新增 `dashboard-catalog.test.sh`、改写的 `machine-env-prefix.test.sh` / `prepare-configure-contract.test.sh`）；`test --layer e2e` → 全动词演练（build → up → check → smoke → recycle ×2 + 宿主侧入口契约）rc=0 |
| 10. 证据 | 执行 | `latest/unit/andops`、`latest/unit/cli`、`latest/systest/andops`、`latest/e2e`、`latest/checks/shell-syntax.json`（rc=0）；附 `consistency-report.md` 与 `host-verify/`（101 / 115 只读取证 + 两机供给日志）。全部 `summary.json` 指纹 = `708ee06…`，与当前树一致 |
| 11. 提交并推送 | 执行 | 提交验证产物（分层证据 + 一致性核对报告 + 真机取证 + 本报告）→ 再次 `git push` |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 前置门禁 / 三方案 | 进入闭环前三方案三处全缺（`requirements` / `proposals` / `test-plans`），门禁 fail-closed 拦下 | `verify-standards.md` §二（三方案任一缺失 → 按 §1.8 补课路径补齐后再进入验证，fail-closed 无过渡期）；本轮补课后复判 `ok/ok/ok`，产出时机不限定（门禁只认准出时刻快照） |
| 步骤 7 / 入口就绪探针 | `check --env test --json` 静默无输出（rc=0 但无 JSON），改用 `check --json` 得 `{"overall":"pass"}` | §五 ensure-ready：以能取到就绪读面的形态探活；不影响任何证据，属入口读面形态事实（非本变更引入） |
| 步骤 7 / unit×cli | 100 例中 2 例 skipped | `AGENTS-test.md` §3.2 证据按实际状态记录：跳过属既有断言（非本变更触碰 `cli/` 源码），`status=pass`、失败 0；计划表态 needed 的**执行**义务已兑现 |
| 步骤 9 后 / 真机复核 | 两机 `provision --only ensure-monitor --yes` 均 rc=1 | §七「记账 + 继续」：失败项全在**存量债务**——101 `算力限额:buildkitd` / `GC策略:收敛`（10.72GB > 10GB）/ `自证:执行器指标`；115 `GC策略:收敛`（10.62GB > 10GB）。本变更承诺的「监控四项 + 三端口 PASS」与看板集合一致在两机均成立（见 `host-verify/README.md`） |
| 步骤 9 后 / 迁移窗口 | 两机本轮重跑日志均为「看板集合已一致 —— 跳过迁移窗口」，未再发生 12s 不可视窗口 | design D4 的幂等分支（集合一致只 `cp -f`）；真实 uid 迁移在首次部署该分支供给时已完成，本轮为幂等重入验证。D4 文本未回写该分支，已在 `consistency-report.md` WARNING 记账，不改 design（改文本会使已取证指纹失效） |
| 步骤 4 / 一致性核对 | WARNING 1 + SUGGESTION 1 未就地消解 | §三「仅带 `<file>:<lines>` 证据的 CRITICAL 停下；WARNING / SUGGESTION 记账继续」；两条均带位置证据但非 CRITICAL，按档位 delivery 记账继续 |

## 三方案语义对齐结论（AI 判定）

| change | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|--------|----------------------------------------------|------|------|
| align-machine-dashboard-catalog | 全覆盖：R-1 命名七要素 → D1（+`dashboard-catalog.test.sh` 前缀/唯一性断言 + §4.12 七要素条款）；R-2 revision 固定 → D2（+revision 键解析、`-r<rev>` 缓存键、全仓无 `latest`、缺键 fail-fast 断言）；R-3 清单单一定义 → D3（+5 行断言与 payload 前置一次且仅一次的契约套件）；R-4 provisioning 归一 → D5 / D6（+folder/jq/自产 uid 与标题断言、真实形状改写后 `expr` 不变）；R-5 迁移无孤儿 → D4（+迁移段断言，真机 `resource` 表 0 孤儿）；R-6 报告互证 → 实施约束（+`upgrade-report.md` 无「4 面板」断言）；R-7 双机一致 → 迁移计划第 6 步（真机两机取证 + 监控四项/三端口 PASS）；R-8 三方案与证据纪律 → 全程（三方案随提交，副本同步 0 差异，证据指纹一致） | 对齐 | 每个 R 项都能沿「需求 → D1–D7 中至少一条决策 → 该决策在 needed 层（unit / systest / e2e）的通过标准或真机判定点」走通，无悬空需求、无无依据决策；R-5 / R-7 的通过标准落在真机只读取证而非单元断言，与「迁移孤儿只能在真机判」的语义判断一致 |

## 图例

- 短把手：`align-machine-dashboard-catalog` = 当前分支承载的 change 名（与 `dev-notes/test-reports/align-machine-dashboard-catalog/` 同名）。

**最后更新**：2026-11-08
**版本**：1.0
