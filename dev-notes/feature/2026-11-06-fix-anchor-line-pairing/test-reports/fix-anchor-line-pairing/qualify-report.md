# 验证报告 fix-anchor-line-pairing

- 时间：2026-11-06 15:52:00
- 分支：feature/fix-anchor-line-pairing（merge master 后 HEAD `5ac89ab`）
- 档位（profile）：delivery
- 验证标准版本：2.4
- 代码指纹：`077d558da9cecf11baa4f229c3b70c068d487a6628c6b1e78aef79aaa140bed4`

## 要点（先看这里）

- 本轮验证：**通过**——锚点配对根修在目标机 115 全链取证，门禁 `allowed: true`（reasons 空）。
- 证据：unit 2 份产出（andops 223/223、cli 98 pass + 2 skipped，同指纹 `077d558`）+ static 声明面强制（shell-syntax rc=0）；systest / e2e 走计划表态豁免通道（无证据义务）。
- 需要你处理 / 异常：无。一处过程记账（首次 unit 跑漏 cli 单位，门禁即时拦截后补跑，见偏差记账）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes.py` 携带口径 = [fix-anchor-line-pairing]，`--completeness-only` 判 complete（4/4 任务，branch 来源）；无未提交 / 未跟踪 change 目录 |
| 三方案齐备 | R=ok / P=ok / T=ok / 互引=ok | 机械面 `worktree_merge_check.py` docs_triad 四字段全 ok；语义面 AI 判定见下「三方案语义对齐结论」——全覆盖，对齐 |
| 本地镜像同步 | 已同步 | 本轮改动命中 `skills/`（两个 tests 文件）→ 执行 `local_copy_sync.py`：mirrored=0 / removed=0（apply 任务 1.3 已同步且提交后源树未再变，副本即最新）；留痕即本行 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 不适用 | `git status --porcelain` 干净（apply 4/4 已全部提交，HEAD `18e86a2`），无改动可提交 |
| 2. 同步主干 | 执行 | `merge master --no-edit` → `5ac89ab`（吸收 rebind 收口 `458f5e9..6c277bc`：集成验证证据 + change 归档） |
| 3. 冲突解决 | 不适用 | merge 零冲突（`git status` 无 UU/AA/DD）；改动面零交集（rebind= machines 声明面 / capability-selection 桩 / 证据；本分支= `skills/_shared/tests/` 两文件 / 三方案 / change 目录） |
| 4. 一致性核对 | 执行 | 口径重取 = [fix-anchor-line-pairing]（非空）；openspec-verify-change 三维核对：**可复核 CRITICAL 数：0**（D1–D5 全一致、模式一致）；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/fix-anchor-line-pairing` → gitee 新分支，exit 0（先推后拉，使目标机可 fetch） |
| 6. 检出 | 执行 | skill 直驱 115（root@192.168.31.115）：base clone fetch（单分支 refspec `+refs/heads/feature/fix-anchor-line-pairing`，见偏差记账 #2）→ `git worktree add ~/.andops/worktrees/andops/feature/fix-anchor-line-pairing` → HEAD `5ac89ab` 与本地一致 |
| 7. 单元测试 | 执行 | ensure-ready `check --json` = overall pass；`test --layer unit` × 2 单位：andops **223/223 pass**、cli **98 pass + 2 skipped (0 failed)**，carrier=shared-runner（ns Job），先于构建；证据同指纹 `077d558` |
| 8. 构建/部署 | 不适用 | 零工作负载项目（build 幂等不产镜像，`deploy/project.yaml` 生产清单为空）；systest / e2e 计划表态显式豁免 → 无构建产物消费者；unit 经共享 runner 镜像栈 + hostPath 执行，不依赖 build 产物 |
| 9. 系统内 / 端到端 | 不适用 | 计划表态段显式豁免（`not_needed` + reason 非空，见 test-plans README）——无证据义务，不记证据 |
| 10. 证据 | 执行 | `latest/unit/andops/`（summary.json + report.md）、`latest/unit/cli/`（同构）、`latest/checks/shell-syntax.json`（rc=0，声明面强制）；全部自目标机回传，[禁止] 手写 summary.json（收集方派生） |
| 11. 提交并推送 | 执行 | 验证产物（证据 + consistency-report + qualify-report）提交进当前分支后再次 push（见末次提交） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 | 首轮 `test --layer unit` 仅跑 `--app andops`，漏声明面第二单位 cli → `worktree_merge_check` 门禁拦截「unit/cli 证据缺失（指纹不符）」→ 补跑 `--app cli` 转绿 | 三态处置「某层测试失败 / 未执行 → 证据按实际状态记」；门禁 fail-closed 即时拦截，补跑后 `allowed: true`，无遗留 |
| 步骤 6 | base clone `git fetch --prune origin` 因 bare 仓无 heads 镜像 refspec 只更新 FETCH_HEAD；改用单分支显式 refspec `+refs/heads/feature/fix-anchor-line-pairing` | 检出路径（verify-standards §五「确保 base clone：缺则 clone、否则 fetch」的执行细节）；全 heads 镜像 fetch 被拒（rebind 旧 worktree 占用 head，回收归 tidy / admit 生命周期）→ 最小干预只取本分支，不越权 |
| 步骤 8/9 | build/up 与 systest/e2e 未执行 | 三态「不适用」：表态豁免通道（`not_needed` + reason 非空，verify-standards §三）——事前豁免，无证据义务，非「激活未执行」 |

## 三方案语义对齐结论（AI 判定）

| change | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|--------|----------------------------------------------|------|------|
| fix-anchor-line-pairing | 全覆盖 | 对齐 | R-1→D1/D3（边界语义 + 保守正则）→ test-plans「unit 全量通过 + 真实树扫描零违规」——unit 223/223 + 合并树扫描 exit 0 已兑现；R-2→D2（纯函数可测）→ 同一通过标准（16 用例含 6 合成行）；R-3→D4（真阳性保留 + master 树零变化）→ 同上（合并树含 master 全量，0 违规）；R-4→D5（装配面 + 指纹纪律）→ 门禁「本地镜像同步已同步」+ 三方案提交先于取证（`18e86a2` 先于任何证据产出）。needed 层仅 unit，链上无缺口 |

## 图例

- 短把手：<feature> = 当前分支承载的 change 名（与 `dev-notes/test-reports/<feature>/` 同名）。
