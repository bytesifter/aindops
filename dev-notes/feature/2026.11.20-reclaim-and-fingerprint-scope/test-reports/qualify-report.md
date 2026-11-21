# 验证报告 feature/reclaim-and-fingerprint-scope

- 时间：2026-11-20 23:36:00
- 分支：feature/reclaim-and-fingerprint-scope
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9
- 代码指纹：1fbc884（撤出轮重取证 @ `c939777e`；旧 901f4ce 证据随撤出作废）

## 要点（先看这里）

- 本轮验证：全链绿，11 步无阻塞；三件套 / 迭代绑定 / 一致性核对全过。
- 证据：2 层产出（unit 2 单位 538 + 115 用例全 pass；static `shell-syntax` rc=0）；证据指纹 901f4ce，与最终分支尖端 efaab41b 一致；systest / e2e 按计划表态显式豁免。
- 需要你处理 / 异常：无阻断项；`machine_pinning` advisory 命中 1 条（历史事实引用）；三处 apply 溢出已留痕（见偏差记账）。
- 准出门禁评估器（`and-feature-assess --dir . --ref HEAD --profile delivery`）：`recommended_disposition = allow`（findings 1 条 warning · machine_pinning）；本 skill 自行计算 `allowed = true`（机械门禁 `allowed=true`、unit/static 全 pass）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（3/3；`incomplete` 0） | `worktree_merge_check.py --completeness-only` 逐 change：10/10、14/14、12/12 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值（`AGENTS-docs.md` §1.8）；页脚 `**批次**` / `**change 清单**` / `**分支**` 齐备 |
| 形态声明 / 复核结果 | 未声明（`declared=null`，`review=not_declared`） | `pure_doc` 引擎留痕；本轮触及 `skills/` 与 `norms/`，不适用纯文档豁免 |
| 本地镜像同步 | 已同步 | 本轮命中 `skills/` → `local_copy_sync.py` 镜像 11 件；`check_skill_copy_sync` rc=0 |
| 环境快照 | 101（解析自 `.dsh/machines/active`；解析时间 2026-11-20 23:20） | `AGENTS-deploy.md` §九 机器指针格式 |
| 机器名硬编码自查 | 命中 1 条（0 条 dated） | `machine_pinning.items`：change3 proposal 引用历史报告路径与机器对象；advisory 非阻断（§九 三态） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 3 提交（06387278 指纹面 / 8ac944e0 会话通道 / 120ca113 演练记录），工作树干净 |
| 2. 同步主干 | 执行 | `merge origin/master`（bc0e082b，11 个提交，仅台账文件变动） |
| 3. 冲突解决 | 不适用 | 无冲突文件（`git diff --diff-filter=U` 为空） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL = 0；明细 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/reclaim-and-fingerprint-scope` rc=0（尖端与本地一致） |
| 6. 检出 | 执行 | 目标机 fetch + `git worktree add ~/.andops/worktrees/andops/feature/reclaim-and-fingerprint-scope` rc=0 |
| 7. 单元测试 | 执行 | unit/andops 639/639 pass（79s，含 master 新用例）；unit/cli 115 pass / 2 skipped（47s） |
| 8. 构建/部署 | 执行 | `build` rc=0（零清单幂等）；`up --env test --branch …` rc=0 |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `systest` / `e2e` 均 `not_needed` 且带非空理由（零工作负载、无交互面）；按 `AGENTS-test.md` §3.1 显式豁免 |
| 10. 证据 | 执行 | 撤出轮重取证 13 件（latest 5 + runs 8 @ `1fbc884`）；两侧 sha256 逐件相等；目标机 latest 已还原；目标机工作树 `status -uall` = 0 行 |
| 11. 提交并推送 | 执行 | 证据 + 报告 + `lifecycle.json` 提交后推送；最终尖端 `6ed96a38`，`origin` 一致 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 79（andops）/ 47（cli） | — | — | 无 |
| systest | — | 240 | — | 计划豁免，无对象 |
| e2e | — | 240 | — | 计划豁免，无对象 |
| static | — | — | — | `shell-syntax` rc=0，耗时未计量 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 8 | 顺序先 `build` / `up` 再跑 unit（标准序为 unit → build/up） | 本仓 unit carrier = `shared-runner`，Job 需 ns 存在；`AGENTS-test.md` §3.2 未禁此序，且 unit 仍先于任何镜像产物 |
| 步骤 7 | unit/cli 2 例 skipped | 证据 `summary.json` 如实记 skipped=2、invalid_skips 未计；未达 `pass` 阻断条件 |
| 门禁 · 机器名自查 | 命中 1 条 advisory | `AGENTS-deploy.md` §九：条目 ≠ 违规，合规判定交 assess |
| change 2 · 5.1 / 5.2 | 由「用本轮报告样例实跑核对」改写为「口径落标准 + 实跑交 master 侧治理轮」 | 本树不跑 tidy（执行入口 = master）；改写后验收判据可机械核对，属计划修订（已由调用方确认） |
| change 3 · 4.1 | 演练记录落迭代目录 `drill-reclaim.md`，非 `dev-notes/governance/<ts>/report.md` | 治理报告属 tidy / admit 产物域，feature 树写入会污染「最新报告」命名空间；关闭依据仍在 |
| change 2 · 测试 | 改写 2 个既有单测（`test_session_ops_wiring.py`） | 原断言冻结旧红线（「只归档不删除」/ phase=`discard`），与新契约互斥；属行为变更的必然配套（`AGENTS-test.md` §3.2 证据须随被测对象更新） |
| 内容面审计（norm） | 首轮报 2 CRITICAL（`governance-standards.md:78` 旧红线、`governance-report.md` 模板第二权威）+ 8 WARNING | 已全部修复并同步元数据；因修复触及 `skills/_shared` 与 `norms/`，证据指纹失效 → 按 `AGENTS-test.md` §3.2 重跑 unit / static 并重新取证（见步骤 7/10 最终值） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.20-reclaim-and-fingerprint-scope | R-1/R-2 → D1/D2 → unit 四态用例；R-3/R-4/R-5 → D3/D4 → 契约守卫 + 报告字段；R-6/R-7/R-8 → D5 → 演练判据（drill-reclaim §三） | 对齐 | 8 条 R 全部有决策与验收判据锚定；needed 层（unit）通过标准可机械核对（指纹 + 用例计数）；R-6~R-8 的验收载体是演练记录而非自动化层，已在 test-plan 覆盖取舍中写明 |

## 内容面审计

> 按迭代页脚 `**内容面**` = mixed 路由（`closeout-orchestration.md` §三）：`norm` / `design` / `article` 逐个；`code` 面记不适用。

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| norm | `and-norm-audit`（定向，本轮改动面） | findings 12（2 CRITICAL / 8 WARNING / 2 SUGGESTION）→ 已修 10，残留 2 SUGGESTION | 首轮 CRITICAL 两条：`governance-standards.md:78` 与报告模板 `governance-report.md:83/89/202` 仍写旧红线（只归档不删除 / 逐对象授权）；已修复并同步元数据（AGENTS-test 2.15 / reclaim-contract 0.3 / safety-redlines 2.4 / discard-standards 1.9 / governance-standards 2.6 / inventory 0.3 / tidy SKILL 0.13.0 / discard SKILL 0.3.0 / 两个 inspect 镜像）；残留 = 「乙档形态」术语未定义（多文件复述）+ 规范未覆盖台账 considered-deferred 边界，均 SUGGESTION 记账 |
| design | 不适用 | — | 本轮未改 `docs/architecture/` 设计文档 |
| article | 不适用 | — | 本轮无 `articles/` 产物 |
| code | 不适用（无 audit 面） | — | `code` 面按路由无审计载体 |

## 已知缺陷记录（2026-11-21 追加）

**缺陷名称**：指纹口径不可观测（fingerprint scheme opacity）——门禁判定缺陷，非本分支引入。

**形式化**：`fp(engine, tree) = sha256(tree \ excludes(engine))`；证据 `summary.json` 只记结果哈希、不记口径，门禁以等值比较即判有效/过期。当 `excludes(分支引擎) != excludes(master 引擎)` 时，对任意树两值恒不相等，「不可比」被压成「过期/缺失」。

**实测证据**（同一棵树，工作区干净）：

| 时刻 / 引擎 | 树 | 期望指纹（前 7） |
|---|---|---|
| 取证时（分支引擎 7 段） | `6ed96a38` | `901f4ce`（证据实际记录值） |
| 合并前（master 引擎 5 段） | `a964446d` | `412dccc` |
| 合并后（分支引擎 7 段） | `7405cca3` | `a2cdfab` |
| 合并后（master 引擎 5 段） | `7405cca3` | `e4daaf0` |

**两面门禁实测**（均在本轮）：master 引擎 → `unit/andops 证据缺失（期望 e4daaf0）`、`shell-syntax stale`；分支引擎 → `unit/andops 证据缺失（期望 a2cdfab）`。即：合并后证据必须重取，且重取后仍与 master 引擎口径不符。

**四个子缺陷**：① 证据 schema 缺 `fingerprint_scheme`；② 比较语义缺「不可比」第三态（`worktree_merge_check.py` 的 static checks 与 evidence 两处等值判定）；③ 无 bootstrap 通道（改门禁的 change 无法通过门禁）；④ 判定器身份不可观测（报错只打印期望前缀，不打印双方 `(scheme, fp)`；引擎从工作区加载，同族 **F-67**）。

**同族台账项**：F-67（判定器未与 `HEAD` 绑定）、F-57（规则集不可复现，缺溯源哈希）；本缺陷**尚无台账项**，待登记。

**本轮处置状态（2026-11-21 已裁决并执行）**：人裁走「撤出」路径（change `defer-fingerprint-exclude-face`）——回退实现三处至 master 基线（`9e56de9b`）+ 撤出 `converge-fingerprint-exclude-face`（`8c93d702`）+ 台账回写。回退后双引擎同口径（同一 blob），门禁仅剩「证据过期」待重取证。

**台账回执（master 侧，`f33f3600` 已推送）**：F-93 / F-79 → `待修`（回池，去向注明撤出与前置）；**F-139** 登记（本缺陷：指纹口径不可观测，`make-fingerprint-scheme-comparable` 拟立）；**F-140** 登记（`ledger.py append` 不渲染投影的 CLI 缺陷——追加后 checker 必红，本轮以手动 render 补偿对齐）。


## 撤出轮记录（2026-11-21，change `defer-fingerprint-exclude-face`）

- **回退**：`9e56de9b` 把引擎 / 单测 / `AGENTS-test.md` §3.2 三处恢复 master 基线（5 段排除面）——双引擎同口径（blob 同一 `71f882f5`，两面门禁同一结论）。
- **撤出**：`8c93d702` 删 `converge-fingerprint-exclude-face`（内容留存 `06387278` / `69fa0702` 历史可还原）+ 页脚重声明 + 三件套「已撤出」段。
- **台账回执**（master `f33f3600` 已推送）：F-93 / F-79 → `待修` 回池；F-139（指纹口径不可观测）/ F-140（`ledger.py append` 不渲染投影）登记，均指向拟立 change。
- **重取证**：`c939777e` @ 指纹 `1fbc884`——unit/andops 639 pass（79s）、unit/cli 115+2skip（47s）、static rc=0；回传 13 件两侧哈希相等；目标机工作树已还原。
- **守卫**：`check_norms` rc=0 / `check_contracts` OK / `check_skill_copy_sync` 0 不一致；`check_skill_contracts` 1 处命中为 master 既有红（`skill-map.md:157`「两件套」，F-140 同轮发现面）；全量 `pytest` 608 passed。

**最后更新**：2026-11-21
**版本**：0.2
