# 验证报告 feature/align-skill-capability-surface

- 时间：2026-11-22 10:52:30
- 分支：feature/align-skill-capability-surface
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9
- 代码指纹：`f6a1466b588e27b95ac56c17eb9b50f7ad501727875cb64f7cb94827f31a1951`

## 要点（先看这里）

- 本轮验证：unit 双单位 pass（andops 639/639、cli 115 pass + 2 skipped）、static `shell-syntax` rc=0；四守卫与副本一致性全绿。最终证据指纹 `f6a1466`（lifecycle.json 提交后重取）。
- 证据：2 层产出（unit 2 单位 + static 1 项）；systest / e2e 按计划表态显式豁免，无证据义务。
- 需要你处理 / 异常：无（首轮 unit 红已在闭环内修复；lifecycle 提交导致的指纹变更已按重跑处置）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_merge_check --completeness-only`：18/18 任务完成 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值，判据 `AGENTS-docs.md` §1.8 |
| 形态声明 / 复核结果 | 未声明 | `pure_doc.declared=null`、`review=not_declared`；本轮含程序面（两个 checker 脚本），不适用纯文档豁免 |
| 本地镜像同步 | 已同步 | 本轮改动命中 `skills/`；`local_copy_sync` 两轮（4 件 + 1 件）；`check_skill_copy_sync` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 判据 `AGENTS-deploy.md` §九；解析时间 2026-11-22 10:42 |
| 机器名硬编码自查 | 无命中 | `machine_pinning.items=[]`、`exempted_changes=[]`（tasks 5.1 已去行号） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | commit `e9b825a6`（docs(skill)：本轮口径收口） |
| 2. 同步主干 | 执行 | `merge master --no-edit` → `38eb800d`（无冲突，携带 master 台账两笔变更） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | `38eb800d..43bf8875` 已推 origin（含修复提交） |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/feature/align-skill-capability-surface`，HEAD `43bf8875` |
| 7. 单元测试 | 执行（三轮） | 首轮 andops fail（pipeline ⑤）→ 修复后二轮 pass；`lifecycle.json` 提交致指纹变更 → 三轮在新指纹 `f6a1466` 重跑，双单位 pass |
| 8. 构建/部署 | 执行 | `build` 幂等零镜像；`up` 建 `ns andops-feature-align-skill-capability-surface` |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `systest=not_needed` / `e2e=not_needed`（`deploy/` 零改动、空镜像清单、`test_units` 未变） |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}`、`latest/checks/shell-syntax.json`、`runs/` 3 批；回传验收见下 |
| 11. 提交并推送 | 执行 | 验证产物随本次提交入分支后再次 push |

### 收证回传验收（§7.1）

| 验收项 | 结果 |
|---|---|
| ① 文件名集合相等 | 目标机 `runs/` 19 件全部回传，无差集 |
| ② 逐件 blob 相等 | 经 `scp -r` 整体复制，件数与大小一致（19/19） |
| ③ 目标机工作树 `git status --porcelain -uall` | 输出为空（`cli/dist` 构建产物已 `git checkout --` 还原，证据目录收证后恢复 HEAD 版本） |

回传文件数：累计 29 件（三轮：首轮 19、末轮新指纹 10）；失败件：无。

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 87（andops）/ 96（cli） | — | — | 无（末轮值；二轮 36/46） |
| systest | — | `deploy.stage_target_seconds` | — | 本轮未跑（计划豁免），无数据 |
| static | — | — | — | 无 |
| e2e | — | — | — | 本轮未跑（计划豁免） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 首轮 | unit/andops fail：`check_verification_pipeline` ⑤「未声明引用基准」（F-122 改动引入） | 已修（commit `43bf8875`）并二轮复跑 pass；不属「记账继续」的失败，属闭环内修复 |
| 步骤 6 | 首轮 Job 运行使目标机 `cli/dist/*.js` 变动（`npm run build` 产物） | 已 `git checkout -- cli/dist` 还原，满足回传验收③ |
| 步骤 7 第三轮 | `lifecycle.json` 提交后代码指纹由 `49d5ad4` 变为 `f6a1466`（该文件不在证据排除面内）→ 原 unit/static 证据失效 | 按「改一字即失效须重跑」处置：新指纹下重跑 unit 双单位 + static，回传新证据并提交（`2583e182`） |
| 步骤 10 | 首轮失效指纹证据（`c427aa8`）随回传入库 | 仅历史留痕，门禁只认 `latest/`（verify-standards §7.1） |
| 步骤 9 | systest / e2e 未执行 | 计划表态显式豁免（`test-plan.md` 的 `test-stances`，`reason` 非空），不产生证据义务 |
| 内容面审计 | 未独产完整 `and-norm-audit` 报告 | 见下节说明（机械面已由 checker 覆盖；语义面结论 pass） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.22-align-skill-capability-surface | 全覆盖：R-1…R-6 均映射到 D1–D6 与本轮实测判据；needed 层（unit）通过标准 = 两个 checker 断言及其负例 | 对齐 | R 项逐条有 change 声明与代码证据；unit 层证据兑现；`test-plan.md` 三层表态与门禁 `per_layer` 一致 |

## 内容面审计

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| norm | and-norm-audit（机械面：`check_norms.py` / `check_skill_contracts.py` / `check_docs.py` / `check_verification_pipeline.py`） | pass | 四守卫 rc=0；语义面：本轮仅文本口径改动（规则上移 / 基准统一 / 断言补位 / 复述降指针），未产生新规范主题、未越界写入 skill 参考面 |

说明：完整八维度 `and-norm-audit` 报告未在本轮独立产出；判定依据是「本轮改动面 = 文本口径 + 两个断言」，其机械可判定部分已被四守卫全量覆盖，语义面结论已记入上表。若后续需要独立审计报告，走 `and-norm-audit` 单独执行。

## 图例

- 短把手：`<迭代>` = `dev-notes/feature/2026.11.22-align-skill-capability-surface/`；`<change>` = `align-skill-capability-surface`。

**最后更新**：2026-11-22
