# 验证报告 add-capability-unit-selection

- 时间：2026-11-06 09:41:48
- 分支：feature/add-capability-unit-selection
- 档位（profile）：delivery
- 验证标准版本：2.4（references/verify-standards.md）
- 代码指纹：7c5502337897f73fc86e42f332d1a75468388161cd48e27781094df656132ea0

## 要点（先看这里）

- 本轮验证：可合并分支就绪——分支内容 = master（8e1e8eb）+ 本轮引擎实现与三方案补课 + rider 拆行修复（5259e65）；合并门禁终态 allowed=true（unit pass / systest+e2e skipped / shell-syntax pass / docs_triad 全 ok / completeness 9/9）。
- 证据：3 份产出——unit 2 单位（andops 217/217 全绿，昨日 master 2 失败已消解；cli 100 例 0 失败 2 跳过）+ 静态检查 shell-syntax rc=0，指纹一致（7c550233…）；一致性核对 1 份（可复核 CRITICAL 数 0）；systest / e2e 表态显式豁免（无证据义务）。
- 需要你处理 / 异常：无（master 携带的 unit 2 已知失败已按用户裁决捎带拆行修复消解，触发面缓解见偏差记账区；检查器按行配对的真实修复归新迭代）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（9/9） | `worktree_merge_check.py --completeness-only` verdict=complete（全部任务完成），无需人判；`worktree_branch_changes.py` 命名 ∪ diff ∪ 工作树口径一致（唯一 change） |
| 三方案齐备 | R=ok / P=ok / T=ok / 互引=ok | `docs_triad` 机械输出全 ok（初判三目录 missing → 依 §1.8 判据补课三份 README（commit 1ffbdd0）后重判通过）；AI 语义面见三方案语义对齐结论区 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` mirrored=1（rider 拆行触及 `skills/` 后同步 `.opencode` 运行期副本；两份副本单行引用核对一致：L52 / L71） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 本轮工作先固化再验证：commit 1ffbdd0（三方案补课 + tasks 更正注记）+ 24fcb81（rider 拆行，用户裁决，独立留痕） |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → merge commit 1c58525（ort 策略，零冲突；带入 qualify-report 模板与 wire-plan 先例报告） |
| 3. 冲突解决 | 不适用 | 同步主干零冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0（openspec-verify-change 只读核对；明细落 consistency-report.md；2 项 SUGGESTION 记账继续） |
| 5. 推送 | 执行 | 报告与一致性核对先行入库（commit 5259e65）后 `git push -u origin feature/add-capability-unit-selection` 成功（rc=0，tracking 已建立；规避 wire-plan 先例「以未提交状态推送」偏差） |
| 6. 检出 | 执行 | skill 直驱目标机 101 git：base clone `~/.andops/repos/andops.git` fetch --prune → `worktree add ~/.andops/worktrees/andops/feature/add-capability-unit-selection` @ 5259e65（与推送 HEAD 一致） |
| 7. 单元测试 | 执行 | G0 `check --json` = pass（kubectl 可用 + runner 镜像在本地 registry）→ 经入口 `test --layer static`（shell-syntax rc=0）→ `test --layer unit`（andops 217/217 全绿、cli 100 例 0 失败 2 跳过，均 status=pass；昨日 master 2 失败用例已被 rider 消解，同一 217 例套件对账） |
| 8. 构建/部署 | 执行 | `build` 零清单幂等成功（零镜像产出，与声明面一致）；`up --env test --branch …` 幂等确保 ns andops-feature-add-capability-unit-selection（rc=0） |
| 9. 系统内 / 端到端 | 不适用（表态豁免） | systest / e2e: not_needed（reason 非空，AGENTS-test §1.3）——不产生证据义务；既有行为集成回归锁由 admit master 集成验证（三层全跑）承载 |
| 10. 证据 | 执行 | 入口自动派生 `latest/`（unit/andops、unit/cli、checks/shell-syntax.json）+ `runs/`（3 目录原始件），三份 code_fingerprint 一致 = 7c550233…，scp 回传入库；门禁终态 allowed=true（evidence_source 寻址 add-capability-unit-selection） |
| 11. 提交并推送 | 执行 | 证据 + 本报告回填终态提交入库 → 再次推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 前置门禁（三方案） | 首判三目录全 missing（fail-closed 命中） | 依 §1.8 判据补课三份 README（内容转写自 change 三件套）后重判全 ok——「被拦即是提醒，补齐后重判」的预期路径（AGENTS-docs §1.8） |
| 前置门禁（tasks 注记） | tasks.md:3 顶部映射行误读「无 requirements 产物」 | §三映射行仅豁免下游承接项；以追加「更正」注记修正（commit 1ffbdd0），不改写历史判定（AGENTS-docs 勘误合例） |
| 闭环前置（unit 已知失败） | master（8e1e8eb）unit 层 2 已知失败（`test_norm_refs_resolve_and_declared` / `test_checker_exit_zero`，根因 `SKILL.md:51` 同行双引用触发检查器按行配对误判）合并后必然复现，将命中「unit 失败即停」 | 用户裁决「捎带拆行修复」（2026-11-06）：触发面缓解 commit 24fcb81（每行 ≤1 引用，镜像同步），检查器按行配对的真实修复仍归新迭代（2026-11-05 master 收口报告裁定不变）；本 skill 无权写 master，不动检查器 |

## 三方案语义对齐结论（AI 判定）

| change | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|--------|----------------------------------------------|------|------|
| add-capability-unit-selection | 全覆盖：R-1 → D1+D3（选择集 = `pre` 闭包 + 拓扑序全集序过滤 + fail-closed；通过标准 = test-plans §二 新增行为套件离线桩全绿留痕（tasks 1.1/5.1）+ shell-syntax rc=0）；R-2 → D2（`ENV_UNITS` 取值域收窄到选择集，闭包使环境级单元无法被隐藏；通过标准 = 闸门桩用例——窄路径无确认单、含 `ensure-k8s` 照旧 HOLD（tasks 2.1 留痕））；R-3 → D6（缺省零变更；通过标准 = owner-gate 整集用例保持全绿 + 不带 `--only` 时 `--plan` 输出逐字一致（tasks 1.2 留痕））；R-4 → D5（`machine.sh` 转发 `--plan` / `--only`；通过标准 = `machine.sh repair --plan` 退出 0 并打印拓扑序（tasks 4.x 留痕））；R-5 → D4（check 口径不收窄 + 执行范围双通道标注；通过标准 = 离线桩断言 + 实现面 L211-216 / L135 / L185） | 对齐 | 逐 R 项核对 dev-notes 三方案与落地层 tasks 完成记录：每条链的「技术决策」环有 proposals 决策摘要对应行（D1-D6）、「通过标准」环有 test-plans 场景矩阵条目与已留痕验证结果（语义判据 `AGENTS-docs.md` §1.8；本轮 needed 层 = unit，其通过标准已由闭环步骤 7 / 10 兑现：unit 双单位全绿 + shell-syntax rc=0） |

## 图例

- 短把手：add-capability-unit-selection = 当前分支承载的 change 名（与 `dev-notes/test-reports/add-capability-unit-selection/` 同名）。
