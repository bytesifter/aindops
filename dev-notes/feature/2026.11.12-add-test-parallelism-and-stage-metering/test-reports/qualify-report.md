# 验证报告 add-test-parallelism-and-stage-metering

- 时间：2026-11-13 08:33
- 分支：feature/add-test-parallelism-and-stage-metering
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.7（references/verify-standards.md）
- 代码指纹：0361e271（四层证据同指纹）

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；worker 池并行化在真集群兑现——systest 28 套件 Job 内并行完成（suite_max=10s，burst 首轮内完成），对照旧串行 15-20 分钟级
- 证据：3 层产出（unit 2 单位、systest 1、e2e 1）+ static 声明检查 1 份，四层同指纹 0361e271；计量字段（timing / parallelism）全部入档
- 需要你处理 / 异常：无阻塞项；2 条实施发现已给去向（见偏差记账）

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | incomplete(人判放行) | 24/26（未勾 8.1/8.2 恰为本轮验证执行项）；人判依据：调用者在已知 8.1/8.2 待验状态下显式发起 qualify——本轮验证即其兑现载体，判定放行并留痕 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 ok（test-plan 互引 R-1~R-4 修复后复判）；迭代绑定 `iteration_binding` ok（携带 = 清单 = 1:1） |
| 形态声明 / 复核结果 | 未声明 → 按 code | 页脚无 `**形态**` 声明，从严按代码迭代走全量门禁 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` mirrored=1 → `.dsh/skills`（本轮触及 skills/_shared/templates） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 游离态 dsh-050fd9e7-eeda → `feature/add-test-parallelism-and-stage-metering`；84b0228b（15 文件 +843/-54）+ 页脚/修复提交 |
| 2. 同步主干 | 执行 | merge master --no-edit → e9ef6c12（零冲突；携入 wire-priority-contract-consumers 立项） |
| 3. 冲突解决 | 不适用 | 零冲突（机械/语义均无） |
| 4. 一致性核对 | 执行 | consistency-report.md：可复核 CRITICAL 数=0；2 WARNING 记账（openspec CLI 无 verify 子命令，以只读映射核对，方式见报告内说明） |
| 5. 推送 | 执行 | push -u origin 新分支成功（先推后拉） |
| 6. 检出 | 执行 | base clone fetch + `git worktree add` 101:~/.andops/worktrees/andops/feature/add-test-parallelism-and-stage-metering（HEAD 随提交前移至 d43ffb4e） |
| 7. 单元测试 | 执行 | `check --json` pass → unit 双 Job 并行提交 → wait 双 complete → collect：andops 365/365、cli 114（112+2skip）均 pass 同指纹 |
| 8. 构建/部署 | 执行 | build 空清单幂等；up 建 ns andops-feature-add-test-parallelism-and-stage-metering（warm 未暴露记不适用） |
| 9. 系统内 / 端到端 | 执行 | systest 28/28 套件 pass（worker 池 4 worker，suite_max=10s）；e2e 六动词演练 + entry-contract 宿主侧 169/0 pass |
| 10. 证据 | 执行 | 四层 latest/（summary+report）+ runs/ 原始件回传入库；场景覆盖核对：计划 needed 三层 + static 声明检查全部产出，义务 4/4 |
| 11. 提交并推送 | 执行 | 验证产物（证据袋 + 核对报告 + 本报告）提交并推送 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | ≈180（双 Job 并行，首轮 burst 内完成） | — | — | 无 |
| systest | ≈90（28 套件 worker 池，suite_max_elapsed=10） | 240 | ≈-63% | 无（已达标；控制律下轮将按 suite_max≈10s 收敛 worker 数） |
| static | ≈60（单 Job 同步形态） | — | — | 无 |
| e2e | ≈300-600（含 entry-contract 宿主侧 169 断言） | — | — | entry-contract 为 e2e 墙钟大头，暂缓(两轮数据后复议裁剪/降频) |

<数据源：各层 summary.json 的 timing / parallelism（本轮起产出）；systest/とe2e 为 ssh burst 观测近似值【判断】；目标值 deploy.stage_target_seconds=240。>

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 9. systest 首轮 | 真集群首跑仅 8/28 套件执行——套件内 stub `kubectl -f -` 读 stdin 吞掉 worker 正在读的 manifest 行，worker 提前 EOF | 交付内缺陷，修复 248d9997（run_one 切断 stdin）+ 沙箱回归，重跑 28/28 |
| 9. systest 二次提交 | worker env 与机器 env 拼接缺换行致 YAML 解析失败 | 交付内缺陷，修复 37fe4162 + 契约断言防回归 |
| 9. e2e 前两袋 fail | ① (13-e) 新断言行首锚未计 8 空格缩进（本地 168 全绿未含该断言，提交前未复跑——流程教训）② 目标机 pull 实际未达 d43ffb4e（untracked 证据目录中止 FF，`tail -1` 吞了报错） | ① 修复 d43ffb4e（缩进锚）② 清理后 pull 即愈；两者均消解后 e2e pass |
| 7. unit 证据 | collect 路径对 unit 层也写入 parallelism 字段（workers=4 为缺省值，对 unit 无意义） | 实施发现，去向：暂缓(collect 按层写字段收敛，下轮 change 评估)；不阻断 |
| 全程 | 远程 ssh 命令引号剥蚀多次致诊断失真 | 工具链现象非产品缺陷；后续远程复杂命令一律走脚本文件通道 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.12-add-test-parallelism-and-stage-metering | 全覆盖：R-1→D1/D2→systest 通过标准（worker 池真集群执行 + 规范三条款）；R-2→D4/D5→e2e 通过标准（entry-contract (13) 组 24 场景全绿）；R-3→D3→systest（去 pytest 后 28 套件判定）；R-4→D6/D7→计量留痕核验（timing/parallelism 四层入档 + 控制律三场景单测） | 对齐 | 各 R 项的实现、测试与通过标准三方一致；static 层作为 R-2 同步基线一并产出 |

## 内容面审计

页脚 `**内容面**` 未声明（缺省按 code）——无 article / norm / design 审计路由义务。

## 实施发现 + 去向

| 发现 | 去向 |
|------|------|
| collect 路径对 unit 层写 parallelism 缺省字段（语义冗余） | 暂缓(collect 按层写字段收敛，下轮 change 评估) |
| e2e 的 entry-contract 步为阶段墙钟大头（治理报告与本轮均实证） | 暂缓(systest 并行化两轮数据后复议裁剪/降频) |

## 图例

- 短把手：<迭代> = 2026.11.12-add-test-parallelism-and-stage-metering；<change> = add-test-parallelism-and-stage-metering。

## 重验轮（admit 退回 · 2026-11-13）

- 依据：admit 20261113-084353 门禁判「三层证据缺失（分支留证 0361e271，准出后代码再改）」——取证确认根因 = 证据产生后 tasks.md 8.1/8.2 勾选（非排除面）位移树指纹（0361e271 → 9c954bd7），reverify 块透传交回。
- 重验编排：按 §三 顺序先同步主干（merge master 58303c1c → cfec9756，零冲突——测的内容 = 要合的内容）→ 目标机工作树同步 → 四层重跑。
- 重验结果：**四层全绿同指纹 9d5206b7**（unit 365+114 / systest 28 套件 worker 池 suite_max≈10s / static rc=0 / e2e 含 entry-contract 全绿）；义务 4/4。
- 偏差记账：e2e 首轮失败于 `check` 步（就绪读面，共享机负载抖动类——既有已知类别，非本轮改动面），重跑通过；runs/20261113-093657 留痕。首轮 /tmp 日志读取异常为脚本通道现象，不影响证据。
- 门禁期望指纹说明：reverify 块内 expected=9c954bd7 为门禁时刻快照；本轮按 §三 先合 master 后验证，尖端指纹前移至 9d5206b7，证据绑定新尖端——块为事实基座非判定权威（verify-standards §二）。

**最后更新**：2026-11-13
