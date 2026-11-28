# 验证报告 feature/rebind-machine-115-entry-address

- 时间：2026-11-28 09:03:00
- 分支：feature/rebind-machine-115-entry-address
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.11
- 代码指纹：bd6088ee347a2ca06a38b6e2650e2890de04a733646b3c4c1244a5e0ead1a9f6

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；合并门禁 `allowed=true`（unit / systest / e2e 三层 pass + `shell-syntax` pass + 三件套 ok + C 实例 ok），`and-feature-assess` 判 `allow`（findings 0）。
- 证据：4 面产出（unit 2 单位、systest 29 例、e2e 1 例、static 1 项），39 件回传（`latest` + `runs`，含 fp `bd6088e` 重跑轮），逐件 `git hash-object` 相等，目标机工作树 `status` 空。
- 需要你处理 / 异常：无。两条既有红项（`registry-ui` :5001、buildkit GC 10.29GB>10GB）与本轮无关，随机器看管面处置。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes`：1 change / 18 任务 / 18 完成，`verdict=complete`，phantom 空 |
| 迭代解析 / 三件套齐备 | R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值；迭代目录 `2026.11.28-rebind-machine-115-entry-address`（页脚批次 + change 清单 + 分支） |
| 形态声明 / 复核结果 | 未声明 / not_declared | 非纯文档迭代：真改 `norms/` 与 `skills/_shared/tests/`，不适用纯文档豁免 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py`：`mirrored 1`（`.dsh/skills/_shared/tests/env-ready-read-face.test.sh`），`removed 0` |
| 环境快照 | 101（解析自 `.dsh/machines/active`，2026-11-28 08:44） | 机器声明面指针语义（本 change 不改 `active`） |
| 机器名硬编码自查 | 豁免（指针主题） | `machine_pinning.items` 空 / `exempted_changes` 含本 change；advisory 非阻断 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | commit `92c5510f`（3 改动文件 + change 工件 + 迭代三件套；`git add -A -- <路径>`，非裸 add） |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → `Already up to date`（master = `885f7197` = 分支基点，*origin/master 同点*） |
| 3. 冲突解决 | 不适用 | 无冲突（合并没有产生合并提交） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = 0；明细见 `test-reports/consistency-report.md`（`skip_specs` → 规范面不适用；实核任务 / 设计 / 模式） |
| 5. 推送 | 执行 | `origin/feature/rebind-machine-115-entry-address` 新建（gitee 回执 new branch），upstream 已设 |
| 6. 检出 | 执行 | 101：`git fetch origin +refs/heads/...` → `git worktree add ~/.andops/worktrees/andops/feature/rebind-machine-115-entry-address` → HEAD `92c5510f` |
| 7. 单元测试 | 执行 | `test --layer unit` 两单位一次提交：`andops-unit-andops-ec644b76` / `andops-unit-cli-ec644b76`，均 `phase=complete rc=0 runner_rc=0`；收证后 `latest/unit/*` status=pass |
| 8. 构建/部署 | 执行 | `build`（零清单幂等成功，零镜像）；`up` 幂等建 `andops-feature-rebind-machine-115-entry-address`（零工作负载） |
| 9. 系统内 / 端到端 | 执行 | systest：`andops-systest-andops-ec644b76` complete rc=0，29 例全过（含 `env-ready-read-face.test.sh` 新用例 (9)）；e2e：build → up → check → smoke → recycle ×2 → entry-contract，rc=0，`latest/e2e` pass |
| 10. 证据 | 执行 | 39 件回传（`latest/` + `runs/`）：文件名集合相等、逐件 `git hash-object` 相等、目标树 `git status --porcelain -uall` 空（目标树 reset 至最终提交 `5fb3d373`）；static `latest/checks/shell-syntax.json` rc=0 |
| 11. 提交并推送 | 执行 | 提交 `444bc2d0`（证据 + 报告 + C 实例 + 副本同步）→ 推送；重跑轮 `5fb3d373` 再推；报告修订 `f26e3067` 为最终 tip（目标机 reset 至该提交，`status` 空） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 6 | 验证目标机 = 101（非本 change 主题的 115） | `AGENTS-deploy.md` §九 机器指针语义（`active` 决定目标机；本 change 不改 `active`）；环境层证据取 101，属「执行」不属偏差 |
| 步骤 8/9 | 目标机 `registry-ui`（:5001）与 buildkit GC 两条既有红项 | `verify-standards.md` §八「记账 + 继续」：与本轮改动无关，随机器看管面处置，不阻断闭环 |
| 步骤 7 | systest `parallelism.workers = 1`（默认 4） | 运行期事实留痕，不影响判定；调参经正常 change 由人裁决 |
| 步骤 7-10 | 首轮证据指纹 `ec644b7` 在 `local_copy_sync` 提交副本后被作废（`.dsh/skills` 不在指纹排除面） | `AGENTS-test-flow.md` §1.2：改任一字即失效须重跑；处置 = 先提交副本同步，再在 101 上按最终树重跑四层（`bd6088e`），旧轮证据保留于 `runs/` 作历史 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.28-rebind-machine-115-entry-address | R-1 → D1；R-2 → D5（机器侧供给）；R-3 → D3；R-4 → D4；三层通过标准分别锚到 unit / systest / e2e 证据 | 对齐 | 4 条 R 全部有判据与证据落点；unit 2 单位 / systest 29 例 / e2e 1 例均 pass；R-4 的断言在 systest 的 (9) 用例上直接命中 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.28-rebind-machine-115-entry-address | mixed | `and-norm-audit`（限定本轮改动面：`readiness-standards` §B 一句 + 元数据） | pass（`check_norms` errors=0；11 条 advisory 为既有跨层引用清单，非本轮引入） | 本报告本节 + `python3 skills/_shared/tests/check_norms.py .` 输出 |
| 2026.11.28-rebind-machine-115-entry-address | mixed | code 面 | 不适用（无 audit 面） | — |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| — | D | 对仓 myagent 的 Ingress 与 `HOST` 尚未切换，新 URL 未生效 | 对仓自身迭代另行立项（本迭代只读交接核对，见 tasks 6.1）；触发点 = 对仓切换窗口 |
| — | F | `mem0.myagent-master.<base>` 的 host 在基域名前有两段，偏离 `AGENTS-deploy.md` §4.1「恰好一段」 | 暂缓（触发点 = 对仓 myagent 切换迭代时自查；本仓不写对仓） |
| — | F | 101 与 115 的 `registry-ui`（:5001）均不可达；115 buildkit GC 未收敛 | 暂缓（触发点 = 机器看管轮，经 `and-machine-repair` / 看管面处置） |

台账参与：无承接本迭代的台账行（记「无台账承接项」）。

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | 无（证据 `timing.terminal_elapsed` 为 null，不阻断） |
| systest | — | 240 | — | 无（同上；`parallelism.workers=1`，仅留痕） |
| static | — | — | — | 无 |
| e2e | — | — | — | 无 |

## 图例（optional）

- rebind-machine = 当前分支对应迭代目录 `dev-notes/feature/2026.11.28-rebind-machine-115-entry-address/`；change = `rebind-machine-115-entry-address`。
