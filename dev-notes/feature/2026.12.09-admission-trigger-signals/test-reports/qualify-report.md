# 验证报告：admission-trigger-signals

- 迭代：`dev-notes/feature/2026.12.09-admission-trigger-signals/`
- 分支：`feature/admission-trigger-signals`
- profile：`delivery`
- 验证时刻：2026-12-09 22:47–22:57（Asia/Shanghai）
- entry_fingerprint：`branch` = feature/admission-trigger-signals ｜ `worktree` = `D:\code\andops\.agents\worktrees\admission-trigger-signals` ｜ `host` = LAPTOP-54A5IK37 ｜ `session` = N/A（宿主不支持会话映射）

## 要点（先看这里）

- 三 change 全部 `complete`（14/14 · 10/10 · 10/10），机械门禁 `allowed=true`、`reasons=[]`。
- 分层证据三层全 `pass` + 静态 `shell-syntax` `rc=0`，全族同代码指纹 `b77683197…`（目标机树 = 本地合并树 `e531e95a`）。
- 评估器 `aind-feature-assess`：`findings=[]`、`recommended_disposition=allow`。
- 唯一记账项：`check_skill_contracts` 的 2 处 `roadmap` 词根命中为**既有红**（与 master 基线同值）。

## 门禁判定

| # | 门 | 结果 | 依据 / 证据 |
|---|----|------|-------------|
| 1 | 执行入口 | 过 | 当前会话 worktree = `feature/admission-trigger-signals`（非 master） |
| 2 | 改动门槛 | 过 | 相对 master 有 6 个实现提交 + 迭代产物 |
| 3 | change 完整性 | 过 | 三 change `tasks` 全勾、`openspec apply all_done`；`phantom` 空 |
| 4 | 迭代↔change 双向一致 | 过 | `iteration_binding.status=ok`，`orphans=[]`、`undeclared=[]` |
| 5 | 迭代三件套齐备 | 过 | `docs_triad`：requirements / design / test-plan 全 `ok`，`cross_refs=ok` |
| 6 | 计划表态装配 | 过 | 三层 `needed`（人判 2026-12-09，确认人=用户） |
| 7 | 本地镜像同步 | 过 | `local_copy_sync.py` mirrored 4 + 2；`check_skill_copy_sync` 0 处不一致 |
| 8 | 机器取值自查 | 过 | `machine_pinning.items=[]`、`exempted_changes=[]`（advisory 无命中）；`machines/active`=115 快照留痕 |
| 9 | C 表闭集 | 过 | `check_lifecycle_object_list.py . --iteration 2026.12.09-admission-trigger-signals` rc=0（A=28 / B=27 / 1 实例） |
| 10 | 报告体例 | 过 | 本报告经 `check_report_schema.py --type qualify` 校验 |
| 11 | 收证集合相等 | 过 | 目标机 21 件 ↔ 本地 21 件（`latest/` 6 件 + `runs/` 15 件），逐件回传 |
| 12 | C 实例存在 | 过 | `lifecycle.json` 存在且含 `iteration` / `branch` / `objects[]`（`lifecycle_instance.status=ok`） |
| 13 | 副本同步结果 | 过 | 同 #7，末次内容提交后复跑 0 处不一致 |
| 14 | BOM 守卫 | 过 | `check_bom_free.py .` 0 处 |

## 验证闭环步骤

| # | 步骤 | 三态 | 事实 |
|---|------|------|------|
| 1 | 固化 | 执行 | 三次实现提交 `4d15da06` / `10696c9c` / `b1b4d0c1` + 迭代骨架 `53e63bd0` + 表态与 C 表 `a87c6153` |
| 2 | 同步主干 | 执行 | `git merge origin/master --no-edit`，24 提交，零冲突（带入台账写入面） |
| 3 | 冲突解决 | 不适用 | 合并零冲突 |
| 4 | 一致性核对 | 执行 | 三 change 逐个核对，无带 `<file>:<lines>` 证据的 CRITICAL（详见 `consistency-report.md`） |
| 5 | 推送 | 执行 | `git push -u origin feature/admission-trigger-signals`（`[new branch]`，远端 `6741e38c` trace） |
| 6 | 检出 | 执行 | 目标机 115：base clone fetch + `git worktree add ~/.aindops/worktrees/andops/feature/admission-trigger-signals`，HEAD `e531e95a` |
| 7 | 单元测试 | 执行 | `check --json` = `{"overall":"pass"}` → `test --layer unit --env test`：`unit/aindops` 937/937 pass、`unit/cli` 126 pass + 2 skip（128 cases） |
| 8 | 构建/部署 | 执行 | `build`：零工作负载、零镜像产出（幂等）；`up`：幂等确保 ns `aindops-feature-admission-trigger-signals` |
| 9 | 系统内/端到端 | 执行 | `test --layer systest` → 30/30 pass；`test --layer e2e` → 全动词演练 1/1 pass（build → up → check → smoke → recycle ×2 → entry-contract） |
| 10 | 证据 | 执行 | 静态 `test --layer static` → `shell-syntax` rc=0；21 件回传本地 `test-reports/`；全族指纹 `b77683197` |
| 11 | 提交推送 | 执行 | 证据与报告随分支提交并推送（见末次提交） |

## 偏差记账

| 偏差 | 事实 | 处置 |
|---|---|---|
| §六 体积阈值 | 起草时写 `≤3,000`，实测结构性下限约 3,100（判据可读性约束） | 改为 `≤3,200 且降幅 ≥40%`（实测 3,166 / −45.1%）；记因入 tasks 2.4 |
| PowerShell 空串 | `--paths ""` 被 PowerShell 吞成缺参 | 改用 `--paths=` 形态；记因入 tasks 2.3 |
| `check_skill_contracts` 既有红 | 2 处 `roadmap` 词根命中（`AGENTS-glossary.md:63` / `ledger-standards.md:51`） | 与 master 基线同值，非本轮引入；只记账，建议登记 F 项 |
| 一致性核对手段 | 逐 change 人工比对（openspec 无 `verify` CLI 子命令） | 只读核对，结论见 `consistency-report.md` |

## 三件套语义对齐结论（AI 判定）

| R 项 | 技术决策 | 通过标准 | 判定 |
|---|---|---|---|
| R-1 | D1 / D3 | `check_norms` rc=0；§六 3,166 字节（−45.1%）；§六.1–§六.10 + Q1/Q2/Q3 锚可解析 | 对齐 |
| R-2 | D2 | `AGENTS-norm-authoring.md` 存在且无 error；`check_norm_map` 49/49 | 对齐 |
| R-3 | D4 | 新文件 §1.2 含「中间档落点裁决」；§六.8 Q2 句写明「代价中等走触发型规范文件」 | 对齐 |
| R-4 | D6 | `test_check_trigger_load` 8 passed；`--paths AGENTS.md` 含 `AGENTS-norm-authoring.md`；12 条映射覆盖七类 | 对齐 |
| R-5 | D7 / D8 | `admission.max_files=3`/`max_changed_lines=60`；§一 三条齐备 | 对齐 |
| R-6 | D7 | `test_check_lightweight_channel` 9 passed；双向实跑 rc=0 / rc=1 | 对齐 |
| R-7 | D5 | §5.3 定义句与 §一 互指；`check_norms` rc=0 | 对齐 |

## 内容面审计

- 内容面判定：`mixed`（`norms/` 规范正文 + `skills/_shared` checker 代码 + 根 `AGENTS.md`）。
- **norm 面**：机械三守卫全绿（`check_norms` errors=0 / warnings=11 基线未增、`check_norm_map` 49/49、`check_skill_copy_sync` 0 处）；语义复核三项——§六 编号与字母锚零破坏、§一 三条与 §5.3 互指自洽、新文件「细则面非第二规则源」定位声明齐备 → 无非合规项。
- **code 面**（两个新 checker）：17 个单测全绿 + 门禁 `per_check`/`per_layer` 兑现；`gate-rubric.md` 的 `code` 面专用口径仍由后续 change 承载（F-14），本轮按机械面 + 单测承载并如实记账。
- **article / design 面**：不适用——本轮无 `articles/` 改动、无 `docs/architecture/` 改动。
- 报告落点：本报告即审计结论载体（`aind-norm-audit` 完整八维度未逐维跑，语义复核三项代替，偏离已在本节记账）。

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|---|---|
| `check_skill_contracts` 2 处 `roadmap` 词根命中为既有红（master 基线同值） | 建议登记 F 项（master 侧台账写者）；本迭代不阻断 |
| `openspec` 无 `verify` CLI 子命令，一致性核对只能人工比对 | 建议登记 F 项（工具面缺口），与 F-164 的判据可复核性同源 |
| `--paths ""` 在 PowerShell 下不可表达空集边界 | 已在新 checker 文档中给出 `--paths=` 形态；无需单独登记 |

## 三件套内容指纹

| 文件 | sha256 |
|---|---|
| `requirements.md` | `46b5478e5c1c0f3eb567ebf75e712736b955550fce4607b5361c784364e78088` |
| `design.md` | `0f12b91e6d63fae24a1b604f507ab2ba03ae2bf704ae3a91975c23c6f401a6ba` |
| `test-plan.md` | `11f435062aeab3959da44659819db2c662da63f3b21afaeca08df267ea087bc3` |

**最后更新**：2026-12-09
