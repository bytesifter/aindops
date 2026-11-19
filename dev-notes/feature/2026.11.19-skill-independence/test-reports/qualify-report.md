# 准出验证报告：2026.11.19-skill-independence

## 要点（先看这里）

- 本轮验证：门禁绿（入口 / 合并 / 三件套互引 / 迭代绑定）+ 静态检查 rc=0；可合并分支已推送。
- 证据：静态面 1 份（`latest/checks/shell-syntax.json`）+ 三层按计划表态 `not_needed`（理由见 test-plan）；另有一致性核对与 norm 审计各 1 份。
- 需要你处理 / 异常：`add-iteration-draft` 任务 3.1（master 侧台账回写）经人判放行，承接至 admit 侧；无其它异常。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete ×4；incomplete(人判放行) ×1 | `--completeness-only`：split 20/20、harvest 10/10、placeholder 11/11、skill-map 9/9；draft 7/8（3.1 master 侧承接，人判 2026-11-19 放行） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值 + AI 语义结论（`AGENTS-docs.md` §1.8） |
| 形态声明 / 复核结果 | 未声明（not_declared） | 引擎 `pure_doc`：declared=null / review=not_declared / violations=[] |
| 本地镜像同步 | 已同步 | `local_copy_sync.py`（本轮改动触及 `skills/`，见 verify-standards §二） |
| 环境快照 | 101（解析自 `.dsh/machines/active`；解析时间 2026-11-19 20:35） | 机器声明面入参口径（`AGENTS-deploy.md` §九） |
| 机器名硬编码自查 | 无命中 | `machine_pinning.items=[]`、`exempted_changes=[]`（advisory 非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 分支提交至 7949eba4（split 19→20 勾选、lifecycle、证据、test-plan 互引） |
| 2. 同步主干 | 执行 | merge master → feature（25141232，仅 `dev-notes/issues.md` 变化） |
| 3. 冲突解决 | 不适用 | 文本合并无冲突；目标机 ff 前清理未跟踪证据（见偏差记账） |
| 4. 一致性核对 | 执行 | 0 CRITICAL；明细 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `feature/split-skills-single-mode` 已推送至 origin |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/feature/split-skills-single-mode` @ 7949eba4 |
| 7. 单元测试 | 不适用 | 计划表态 unit `not_needed`（无运行时代码改动，理由见 test-plan） |
| 8. 构建/部署 | 不适用 | 零工作负载：`build` 幂等不产镜像；本轮无部署面变化，静态检查 Job 在既有 ns 执行 |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 systest / e2e `not_needed`（无入口动词与集群行为变更） |
| 10. 证据 | 执行 | `latest/checks/shell-syntax.json`（rc=0）+ 三层豁免通道（计划表态） |
| 11. 提交并推送 | 执行 | 本报告与证据随分支提交推送（tip 见 `git log -1`） |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | — |
| systest | — | — | — | — |
| static | —（单 Job ~10s 量级，入口未产 timing 字段） | — | — | — |
| e2e | — | — | — | — |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 迭代目录解析 | 迭代目录名（`skill-independence`）与分支后缀（`split-skills-single-mode`）不一致，入口默认解析不可达 | 显式 `EV_ROOT/EV_LATEST` 钉证据面（`AGENTS-test.md` §3.2 合法路径），不阻断 |
| 目标机检出 | ff 更新被未跟踪证据文件阻挡（上一轮 `latest/checks` 未跟踪） | 清理 untracked 后 `reset --hard origin/<分支>` 重取；证据重跑（verify-standards §三 失败记账） |
| 静态检查重验 | 勾选 tasks 4.4 改 `tasks.md`、清理发布占位残留引用（AGENTS / norms）→ 代码指纹变化，shell-syntax 证据需重跑 | F-93 结构性重验；本轮共跑 4 次，末次 rc=0（指纹 fd7b80c9） |
| change 完整性 | `add-iteration-draft` 3.1 未完成（master 侧单写者） | 人判放行（2026-11-19），承接至 admit 侧登记 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.19-skill-independence | R-1..R-8 → design D1..D6/D8 → 三层 `not_needed`（理由在案）+ 静态检查通过标准（5 个 checker + 28 目录对拍 + 旧名 0） | 对齐 | 每条 R 有对应决策与可判定验收；无「needed 层缺通过标准」缺口 |

## 内容面审计

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| norm | `and-norm-audit`（范围收敛至本轮改动面：`AGENTS-skill.md` §三、`mode-system.md` §2、`retired-names.yaml`） | pass | `test-reports/norm-audit.md`；findings 0，机械面 `check_norms` rc=0 |

## 图例

- 短把手：`2026.11.19-skill-independence` = 当前分支对应的迭代目录；`<change>` = 该分支携带的 5 条 change（split-skills-single-mode / refactor-harvest-three-layer / add-iteration-draft / move-version-placeholder-to-docs / author-skill-map）。

## 版本记录

- 2026-11-19：首版；delivery 档；静态检查 rc=0；门禁与评估器 allow。

**最后更新**：2026-11-19
**版本**：0.1
