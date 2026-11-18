# 验证报告 retire-skill-type-doctrine

- 时间：2026-11-18 22:45:00
- 分支：feature/retire-skill-type-doctrine
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9
- 代码指纹：b76500cc20c0ed7584f66ac25e45a71729ae630d991d7c7787827a4b8f6e5201

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；unit 双单位 pass、static rc=0，systest / e2e 按计划表态豁免。
- 证据：2 层 + 1 项静态检查（unit/andops 513 pass、unit/cli 115 pass + 2 skip、shell-syntax rc=0），runs 共 10 件已回传。
- 需要你处理 / 异常：无阻塞；3 条偏差见「偏差记账」（入口仍要求页脚分支行 = F-02 复现）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_merge_check --completeness-only`：14/14 done、incomplete 0 |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值全 `ok`（判据 `AGENTS-docs.md` §1.8） |
| 形态声明 / 复核结果 | 未声明 / not_declared | 本轮改 `norms/` 与 `skills/`，不适用纯文档豁免；引擎 `pure_doc.declared=null` |
| 本地镜像同步 | 已同步 | `local_copy_sync.py`：mirrored 19→1 次增量，`check_skill_copy_sync` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 2026-11-18 22:21 解析；`check --json` → `{"overall":"pass"}` |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning.items = []`（advisory，非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 4 次提交：`1b85d135`（立项）/ `ff3a67ab`（措辞撤回）/ `b7fd5be6`（页脚声明制）/ `288e7edf`（分支行对齐）/ `55d164fe`（元数据刷新） |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → Already up to date（master 497f250b 即基线） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 = 0；13 项声明逐条机械核对；明细见 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/retire-skill-type-doctrine` → 成功（使目标机可 fetch） |
| 6. 检出 | 执行 | 目标机 bare fetch → `worktree add ~/.andops/worktrees/andops/feature/retire-skill-type-doctrine`（HEAD 288e7edf→55d164fe） |
| 7. 单元测试 | 执行 | 先 static（rc=0）；unit/andops `status=pass`（513/513）；unit/cli `status=pass`（115 pass + 2 skip） |
| 8. 构建/部署 | 执行 | `build`：空清单幂等成功（零镜像）；`up`：幂等确保 ns `andops-feature-retire-skill-type-doctrine` |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `not_needed`（systest / e2e 各带非空理由，见 `test-plan.md`）；判决不产生证据义务 |
| 10. 证据 | 执行 | `latest/`（3 件）+ `runs/`（10 件）；回传三项验收：文件集相等 ✓ / 逐件 SHA256 相等 ✓ / 目标机工作树 `status` 空 ✓ |
| 11. 提交并推送 | 执行 | 验证产物（证据 + 3 份报告）随分支提交并推送 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit/andops | 204 | 240 | -15% | 无 |
| unit/cli | 151 | 240 | -37% | 无 |
| static | — | — | — | 无（不产出 timing 字段） |
| systest | — | 240 | — | 计划豁免，不产生耗时 |
| e2e | — | — | — | 计划豁免 |

<数据源 = 各层 `summary.json` 的 `timing.terminal_elapsed`；systest / e2e 按计划豁免记「—」。目标值 240 = `norms/agents-defaults.yaml` `deploy.stage_target_seconds`。>

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 迭代页脚 | 补回 `**分支**` 行：入口迭代解析仍以该行为匹配键（首跑 `test --layer static` 报「页脚：缺失」rc=1） | F-02 复现（`deploy/deploy.sh` 迭代解析未落声明制）；`AGENTS-docs.md` §1.8 已声明该行退役，本轮属临时对齐，待 F-02 修复后移除 |
| 步骤 1 | 立项提交在 master 工作树完成、随后迁移到专属 worktree | `AGENTS-openspec.md` §六（生成与实施在专属 worktree）——违规已纠正并留痕 |
| 步骤 4 | 本机 `openspec` 无 verify 子命令，改为逐项机械核对并落报告 | verify-standards §三 step 4「依赖 openspec 自带一致性核对能力」；能力缺位时按 AI 核对，结论可复核 |
| 内容面审计 | norm 面按「触碰面 + 全局确定性检查」审计，未做全卷重审 | `and-norm-audit` 的周期性全量职责不在本轮；范围已在 `norm-audit.md`「局限」声明 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.18-retire-skill-type-doctrine | R-1/R-2 → D1/D2/D3 → unit（`check_skill_contracts` 禁标签 + 抬头）与 static（`bash -n`）；R-3/R-4 → D4/D5 → unit（副本一致 + 零命中 grep） | 对齐 | 每条 R 项均可追到技术决策与至少一个 needed 层判据；systest / e2e 豁免理由非空且与本轮无运行期行为相符 |

## 内容面审计

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| norm | `and-norm-audit` | pass（确证问题 0 / 待确认 0 / 信息项 1） | `test-reports/norm-audit.md`；信息项 = 三篇 docs 版本仍 3.0（仅措辞撤回，不升版） |

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|---|---|
| D-06 索引行拒绝理由引用本句（已撤），应改成本侧理由（命令面 / 契约重复 / 跨进程交接） | `dev-notes/backlog.md` D-06 行，交 `and-feature-admit` 汇总登记（feature 侧不改台账） |
| F-02 复现：入口迭代解析仍以页脚 `**分支**` 为匹配键，声明制未落执行面 | 并入 F-02 证据（`dev-notes/issues.md`），本轮以临时对齐规避 |
| F-83 复现：同步 static / unit 收证后 Job 未删除，ns `andops-feature-retire-skill-type-doctrine` 残留 6 个 Complete Job（2 static / 2 andops / 2 cli） | F-83（`dev-notes/issues.md`，e679730d 分支 `cleanup-static-job` 承接中）；本分支未含该修复 |

## 图例

- 短把手：`2026.11.18-retire-skill-type-doctrine` = 当前分支对应迭代目录（`dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`）；`retire-skill-type-doctrine` = 该分支携带的 change。
