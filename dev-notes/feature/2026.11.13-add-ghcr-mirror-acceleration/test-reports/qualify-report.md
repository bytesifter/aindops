# 验证报告 2026.11.13-add-ghcr-mirror-acceleration

- 时间：2026-11-13 22:35:00
- 分支：feature/add-ghcr-mirror-acceleration
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：verify-standards.md 2.7
- 代码指纹：669ba2fbfb630397bd9f8c013e19a8d4f4af2fd1caa62f66a8907b858ea8bc53（目标机正式证据指纹，`worktree_merge_check` 排除面口径）

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行（1 项不适用 + 2 项计划豁免、无阻塞）；unit 层 shared-runner 载体双单元全过。
- 证据：unit × 2 产出（andops 417/417、cli 114 例 0 失败）；systest / e2e 由计划表态显式豁免（不产证据义务）。
- 需要你处理 / 异常：无阻塞项；实施发现 4 条已给去向（见偏差记账）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `_shared/worktree_branch_changes.py` verdict=complete（add-ghcr-mirror-acceleration 10/10）；`worktree_merge_check --completeness-only` total=10 done=10 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `worktree_merge_check` docs_triad 四项全 ok（README 分支兼容注记补齐后 notes 清空） |
| 形态声明 / 复核结果 | 未声明 | 页脚无 `**形态**` 行（内容面=code，非纯文档迭代），`pure_doc.review=not_declared`，三件套义务照常适用 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` mirrored=1（新增 `tests/proxy-no-proxy-invariant.test.sh` → `.dsh/skills/` 副本），exit 0 |

测试计划表态解析（§二 留痕）：unit=needed；systest=not_needed（零集群与零入口改动面，供给生效与代理端到端已在观测轮实拉留证）；e2e=not_needed（零入口与集群改动面，目标镜像实拉留证）。本轮验证层装配 = unit（按计划表态，未显式指定 layers）。

reverify 透传块：门禁未阻断（无 reverify 触发），无透传义务。

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | apply 轮已提交（`7c8af79a`/`db6fbcdb`）；本轮起始工作树干净 |
| 2. 同步主干 | 执行 | `git merge master`（71b8e82a）ort 自动合并零冲突（并行收口的 fix-integration-evidence-integrity 与本轮改动面不相交） |
| 3. 冲突解决 | 执行 | 无冲突（机械合并即终态） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0（skip_specs → spec 检查 Not applicable；Design Adherence 七决策逐条一致）；明细落 `test-reports/consistency-report.md`（[禁止] 作 G3 输入） |
| 5. 推送 | 执行 | `git push -u origin feature/add-ghcr-mirror-acceleration` 新分支推送成功（gitee） |
| 6. 检出 | 执行 | 目标机 115：base clone fetch（tip=24fd709a）→ `git worktree add ~/.andops/worktrees/andops/feature/add-ghcr-mirror-acceleration`（HEAD=24fd709a 一致） |
| 7. 单元测试 | 执行 | ensure-ready=pass（注入 115.env 机器事实后）；`test --layer unit --async` 提交双 Job → wait 终态 complete（runner_rc=0）→ collect 双证据 **andops 417/417、cli 114 例 0 失败（2 skipped）**，carrier=shared-runner，指纹 669ba2fb；详见偏差区「机器寻址」条 |
| 8. 构建/部署 | 不适用 | 零工作负载（`deploy/project.yaml` 空镜像清单）；ns/Job 由 test 动词自建自清（§七「不适用」通道） |
| 9. 系统内 / 端到端 | 不适用 | 计划表态显式豁免（not_needed + 理由非空），无证据义务 |
| 10. 证据 | 执行 | unit × 2 落迭代 `test-reports/latest/unit/{andops,cli}/`（入口 collect 派生 summary.json+report.md，runs/ 归档 junit+rc）；一致性核对报告落 `test-reports/consistency-report.md` |
| 11. 提交并推送 | 执行 | 目标机证据提交 `fd6aecd55` 并推送；本地 ff 对齐；qualify-report 随最终产物提交 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | —（timing.terminal_elapsed=null，首 burst 即终态） | — | — | 双 Job 首轮 burst（≤120s）内完成，无超时信号 |
| systest | — | — | — | 计划豁免未执行 |
| static | — | — | — | merge master 后指纹失效重跑一次：经入口 `test --layer static --async` → collect，shell-syntax rc=0 指纹对齐 669ba2fb（正式载体 shared-runner） |
| e2e | — | — | — | 计划豁免未执行 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 ensure-ready | 首次 `check --json` fail：「缺 runner 镜像」——根因为机器寻址错位（入口按 active=101 的 REGISTRY 跨机查询），注入 115.env 机器事实后 pass | §九 运行时参数口径：入口机器事实经注入（非缺陷，使用要点） |
| 步骤 7 证据双轨 | unit 层存在 apply 轮宿主留痕（`summary.json` carrier=host-shell，指纹 4649f46d）+ qualify 正式证据（shared-runner，指纹 669ba2fb）——正式证据为准，apply 留痕仅开发期过程记录 | §六 证据绑定代码指纹（被测代码变更即失效，重跑即愈） |
| unit/andops 宿主留痕（apply 轮） | `dashboard-catalog.test.sh` 因执行机 jq 缺失环境跳过 | §1.4 基础设施缺失显式跳过并写理由（shared-runner 内无此缺口） |
| 步骤 6/8 预存面 | registry-ui 被清未重建（`--only ensure-runtime` 闭包外）、buildkit GC 未收敛（10.72GB>10GB）——均 provision 闭包外预存，本轮不修 | §七 记账 + 继续（非目标塌；去向见实施发现） |

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|------|------|
| `check --json` 机器寻址错位时错误信息误导（报「缺 runner 镜像」实为查了 101 的 registry） | 暂缓(换测试机 / 多机执行场景复议时一并评「机器事实注入缺省化」) |
| `configure-runtime` 幂等清理 rm `registry-ui` 容器但不重建（归 `ensure-registry-ui` 单元）——`--only ensure-runtime` 留下缺口 | 暂缓(下次全量供给或 ensure-registry-ui 单跑时验证；立 F 项交 admit 汇总登记) |
| buildkit 构建缓存 10.72GB 超 10GB 上限（GC 未收敛） | 暂缓(`act runtime prune /var/lib/buildkit` 可收敛，待机主授权执行) |
| 宿主 xray 代理为桌面软件，115 公网出网可用性绑定宿主在线 | 已在 115.env 注释记录为环境事实（声明面承载，无台账项） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-add-ghcr-mirror-acceleration | 全覆盖：R-1 → D1/D7 → unit 通过标准（proxy.conf 落盘 + daemon Environment + ghcr pull 实证）；R-2 → D3 → unit 通过标准（proxy-no-proxy-invariant 8/8）；R-3 → D4/D5 → 文件存在性判据（115.env 注释段、design D3/D7 均在） | 对齐 | 需求、决策、通过标准三层互引无缺口；systest/e2e 豁免由计划表态承载 |

## 图例

- <迭代> = `dev-notes/feature/2026.11.13-add-ghcr-mirror-acceleration/`；<change> = add-ghcr-mirror-acceleration。
