# change↔代码一致性核对报告：rekey-test-evidence-and-retire-tier（本轮 worktree 携带 4 个 change）

- **结论字段**：可复核 CRITICAL 数：**0**（初核命中 2 条，均带 `<file>:<lines>` 证据；经人判「治本」补实现后复核归零，见 §五）
- **档位（profile）**：delivery
- **核对时间**：2026-11-01
- **核对方式**：openspec 自带核对能力（`openspec-verify-change` 工作流，只读）；逐 change 由宿主喂入，[禁止] 内部交互式选择
- **核对入参**：本步**重取**的前置门禁口径 change 列表（`_shared/worktree_branch_changes.py`，于固化 `0288ace` 后重取）：

  | change | 任务 | source | 判定 |
  |--------|------|--------|------|
  | `add-host-clean-file-sweep` | 28/28 | diff | complete |
  | `add-host-govern-skill` | 34/34 | diff | complete |
  | `rekey-test-evidence-and-retire-tier` | 20/20 | diff | complete |
  | `tune-host-govern-thresholds` | 20/20 | diff | complete |

- **口径说明（幽灵条目）**：脚本同时返回 `add-host-clean-skill`（`source=branch`，`total=0`）→ 三态 `undecidable`。经核查 `openspec/changes/add-host-clean-skill` **不存在**（`Test-Path` 为 False），该名来自分支名 `feature/add-host-clean-skill` 被「命名匹配 `feature/<change>`」规则命中。**本次经人判定为「非 change」并放行**，不计入核对对象。
  - 与上一份报告（`dev-notes/test-reports/tune-host-govern-thresholds/consistency-report.md:15`）的口径差异：上次人判为「有 change、只是没对应上」并映射到 `add-host-govern-skill`；两次裁定结论一致（均排除于核对对象之外），理由不同，事实以本次核查为准（目录确实不存在）。
- **边界声明**：本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入；G3 只消费分层证据的 `summary.json`。

## 一、Summary Scorecard

| 维度 | 状态 |
|------|------|
| Completeness | 4 个 change 共 102/102 任务完成；需求 26 条（ADDED），2 个 change 声明 `skip_specs: true` |
| Correctness | 26/26 需求有实现落点；**2 条 CRITICAL**：迁移侧缺 deny-list 门、缺风险档 / 提权门 |
| Coherence | 4 份 design 的决策均已落地；迁移侧与「clean / migrate 共用一套门」的设计声明不符（与 2 条 CRITICAL 同源） |

## 二、CRITICAL（初核 2 条，均带位置证据）

### 2.1 迁移侧完全没有 deny-list 门（`add-host-govern-skill`）

- **内容**：spec 要求 deny-list 命中的目标无论是否在 catalog 内都被跳过，Scenario 明写「不执行删除**或迁移**」；实现只在 clean 侧建门，迁移主循环无任何 deny 判断。
- **位置证据**：
  - 声明：`openspec/changes/add-host-govern-skill/specs/and-host-govern/spec.md:111-119`
  - 实现缺口：`skills/and-host-govern/scripts/lib/migrate.ps1:235-374`（主循环无 deny 分支；全文件仅 `:218`、`:261` 命中关键字，分别为未使用参数与只读字段拷贝）
  - 对照实现：`skills/and-host-govern/scripts/lib/clean.ps1:470`、`:486`
  - 声明面反证：`.opencode/andops.yaml:20`（「deny_list 是删除侧地板」）、`skills/and-host-govern/references/migration-standards.md:107`（把 deny-list 归入 clean 列）与同表 `:108`（「共用…deny-list 地板」）互相矛盾
- **判定**：实现缺失 + 三处声明口径不一致。属语义冲突，按规范不由 AI 替选，已交人裁定（人判：**覆盖迁移侧，补实现**）。
- **消解状态**：**已消解**。门落在 `skills/and-host-govern/scripts/lib/migrate.ps1:283-289`（动作门之后、系统目录禁区之前，复用 `clean.ps1:42-50` 的判定，含子路径），记账为 `skipped` + 原因 + `totals.skipped++` 并进 `ledger.jsonl`；`host-govern.ps1:132` 补传 `-DenyList`（声明面 `deny_list` 贯通）；口径文档同步见 §五。

### 2.2 迁移侧缺高风险默认只建议、缺无提权降级（`add-host-govern-skill`）

- **内容**：spec 要求 `risk=high` 默认只建议、需显式开启后才执行；无提权时需提权条目降级为只报告。清理侧两道门齐备，迁移侧完全缺失，且 `win.migrate.tsv` 现存一条 `risk=high` 条目会被默认执行。
- **位置证据**：
  - 声明：`openspec/changes/add-host-govern-skill/specs/and-host-govern/spec.md:97-105`
  - 实现缺口：`skills/and-host-govern/scripts/lib/migrate.ps1:211-225`（`$Elevated` 声明后全程未引用）、`:235-374`（无 risk / elevated 门）
  - 调用面：`skills/and-host-govern/scripts/host-govern.ps1:130-131`（传 `-Elevated`）、`:138`（`-HighRisk` 只传给 clean）
  - 可触发的现实条目：`skills/and-host-govern/locations/win.migrate.tsv:13`（`risk=high` 的 `move-link`）
- **判定**：实现缺失，后果是高风险迁移在默认档即被执行。
- **消解状态**：**已消解**。两道门落在 `skills/and-host-govern/scripts/lib/migrate.ps1:299-305`（`risk=high` 且未开启 `-HighRisk` → 只建议）与 `:307-313`（`elevated=yes` 且无 `-Elevated` → 降级只报告），status 与 clean 侧同构（`skipped` + 原因 + `totals.skipped++`），`$Elevated` 已成为真实判据；三道门只在非只读档生效，`report-only` 仍给逐条预检结论。`host-govern.ps1:132` 补传 `-HighRisk`；`win.migrate.tsv:13` 的 `risk=high` 条目在默认档现记 `skipped`。

## 三、WARNING（记账，不阻断）

### 3.1 `add-host-clean-file-sweep`（1 条）

1. 删除阶段触达上限的状态语义与 spec / design 文本不一致：spec `spec.md:117` 与 design `design.md:129` 写「未判定并整体保留」，实现把删除遍历触顶记 `partial`（`skills/and-host-govern/scripts/lib/clean.ps1:278-281`、`:347-350`），标准侧也已按 `partial` 表述（`references/cleanup-standards.md:154`、`:188`）。
   - 建议：改 spec / design 的该句与实现和标准对齐（不改代码）。

### 3.2 `add-host-govern-skill`（7 条，均为跨 change 回写与声明面问题）

1. 「四机制 / 四节」与后续 change 的「五机制 / 五节」冲突且无 MODIFIED：`spec.md:39`、`:155` vs `scripts/lib/catalog.ps1:13`、`scripts/lib/report.ps1:31-37`；`add-host-clean-file-sweep` 的 spec 只有 ADDED。
   - 建议：在 `add-host-clean-file-sweep` 补 MODIFIED，或归档前同步本 change spec。
2. pkg 域 5 条使用 `age-sweep`，与「age-sweep 仅用于用户域」冲突：`spec.md:87`、`catalog.ps1:134`、`locations/win.clean.tsv:14,19,20,22,23`。
   - 建议：确定口径并回写 spec，把白名单判断改为显式枚举。
3. `extra_paths` 只放宽边界、不产生候选：`scripts/host-govern.ps1:84-94`。
   - 建议：明确语义写进 references，或为 `age-sweep` 生成候选。
4. 迁移报告量值列取了 clean 侧字段 `reclaimed_bytes`：`scripts/lib/report.ps1:289-303`。
   - 建议：改取迁移实际字段。
5. `special` 遇未知标识返回 `failed`，标准要求 `skipped`：`scripts/lib/special.ps1:115-117` vs `references/cleanup-standards.md:156`、`:235`。
   - 建议：统一为 `skipped` + 原因文案。
6. 声明面按 cwd 查找，切目录运行静默丢声明：`scripts/host-govern.ps1:60-62`。
   - 建议：按脚本位置向上查找，或缺失时显式 warn 并记入 result.json。
7. `Test-HostMigrateSourceIdle` 遍历无界：`scripts/lib/migrate.ps1:66` vs design `design.md:174-185`。
   - 建议：加深度 / 条数上限，超限降级为「未知占用」。

### 3.3 `rekey-test-evidence-and-retire-tier`（2 条）

1. ~~收口报告骨架「未合并（原因）」表仍残留已退休的「档位 1/2」列~~：`skills/_shared/templates/integration-report.md:64`、`:66`（同提交内 `:26`、`:36` 已改为「计划表态」）。
   - **本轮已修**：列名改「计划表态」、取值改 `<needed 层列表 / 全 not_needed>`，副本已再生（`check_skill_copy_sync.py` exit=0）。
2. 本 change 自身尚无指纹证据，新门禁自判 `allowed=false`（`evidence_source` 为空，三条「未找到指纹前 7 位为 `6c66a88` 的证据」）。
   - 判定：**属预期内**——证据由本次准出的步骤 6-10 产出，非实现缺陷；`openspec/changes/rekey-test-evidence-and-retire-tier/tasks.md:45` 的退出条件要求本轮闭合。
   - 建议：本轮跑完三层测试并落 `summary.json` 后自然闭合。

### 3.4 `tune-host-govern-thresholds`（5 条）

1. 场景「积压一轮清完」的 THEN 与实现 / 标准冲突：`specs/and-host-govern/spec.md:38-41` vs `scripts/lib/clean.ps1:348-352`、`references/cleanup-standards.md:145`。
   - 建议：改场景 THEN 与 §4.5 对齐。
2. 「两阶段」预算口径少算扫描期计数遍历（实际三次受 `subtree_seconds` 约束）：`scripts/lib/scan.ps1:318-332`、`scripts/lib/clean.ps1:229-230`、`:248`、`references/cleanup-standards.md:194-198`、`design.md:73-84`。
   - 建议：改述为三次，或让 clean 复用扫描期计数。
3. `design.md` 自相矛盾：`design.md:7`（称不改脚本）vs `design.md:107-123`、`tasks.md:25-26`。
   - 建议：改 Context 首句。
4. task 5.4 的验收声明已被后续运行覆盖、无法按原样复核：`tasks.md:40` vs `dev-notes/host/LAPTOP-54A5IK37/ledger.jsonl:15-16`、`result.json:1`。
   - 建议：改引时间戳稳定的 md 产物。
5. 场景「两阶段各自计时」只有代码无测试断言：`scripts/lib/clean.ps1:137`、`:229-230`、`:248` vs `tests/clean.test.ps1:343-363`。
   - 建议：补 K16 断言计数阶段触顶整体保留。

## 四、SUGGESTION（记账）

| change | 条数 | 要点（位置证据） |
|--------|------|------------------|
| `add-host-clean-file-sweep` | 7 | 触顶未处理数不入报告（`clean.ps1:307-311`）；migrate 分节沿用 clean 表头（`report.ps1:282-303`）；`docs-consistency.test.ps1:108-119` 硬编码 change 路径；`excluded_bytes` 递归未传 `CapName`（`scan.ps1:134-137`）；跳过清单不显排除集（`report.ps1:309-321`）；上限等值误判未判定（`scan.ps1:117-122`）；缺多条目失败夹具 |
| `add-host-govern-skill` | 6 | 上限参数未贯通复验（`clean.ps1:498`）；非法 profile 静默回落（`config.ps1:235,290,293`）；机制优先级无运行期实现；`HostClean*` 命名残留；回滚未先判 reparse point（`clean.ps1:510-517`） |
| `rekey-test-evidence-and-retire-tier` | 3 | `plan_source` 语义未写入规范（`worktree_merge_check.py:53`、`:656`）；`tasks.md:12` 验证口径与实现不符；指纹不符在文档叫「过期」、输出叫「缺失」（`integration-standards.md:45`、`worktree_merge_check.py:504-510`） |
| `tune-host-govern-thresholds` | 4 | §4.5 状态表与后文不同步（`cleanup-standards.md:145`、`:154`）；K15 快机分支弱断言（`clean.test.ps1:350-363`）；年龄门解析链重复实现（`scan.ps1:311-316`、`clean.ps1:62-71`）；D6 断言依赖未归档 change 路径 |

## 五、CRITICAL 消解（人判：治本）

人判结论：**覆盖迁移侧，补实现**。已落地内容：

1. `skills/and-host-govern/scripts/lib/migrate.ps1`：新增 `DenyList` / `HighRisk` 入参，在动作门与系统目录禁区之外补三道门——`deny-list` 强制跳过（`:283-289`）、`risk=high` 未开启只建议（`:299-305`）、需提权但无管理员时降级为只报告（`:307-313`）；三道门只在非只读档生效，`report-only` 不短路预检。依赖判定复用 `clean.ps1`（懒加载，与既有 lib 加载风格一致）。
2. `skills/and-host-govern/scripts/host-govern.ps1:132`：迁移分派补传 `-DenyList` 与 `-HighRisk`，使声明面 `deny_list` / `high_risk` 贯通到执行层。
3. `skills/and-host-govern/references/migration-standards.md`：§三补「进入预检前先过三道共用门」（含三道门判据与命中时的记账）；§六表拆「专属门 / 共用门」；版本 0.1 → 0.2。
4. `.opencode/andops.yaml:20` 注释：改为「deny_list 是清理与迁移共用地板」。
5. `skills/and-host-govern/SKILL.md` description：把门从 clean 括号内移出，明示「两动作共用 deny-list 地板与风险档 / 提权门」。
6. `skills/and-host-govern/tests/migrate.test.ps1`：补 M7（deny-list，5 条）、M8（高风险默认只建议 + 显式开启，6 条）、M9（无提权降级 + 有提权，6 条）与 M5.5/M5.6（只读档仍给预检结论）。
7. `skills/and-host-govern/tests/integration.test.ps1`：补 I10（20 条），覆盖「声明面 → 入口 → 执行层」的 deny-list / 高风险 / 提权三路。
8. `openspec/changes/add-host-govern-skill/tasks.md`：新增 §11 记录本次核对触发与修复（任务 38/38 完成）。

**复核结果（只读，`openspec-verify-change` 重跑）**：

| 初核 CRITICAL | 复核判定 | 复核实证 |
|---|---|---|
| 迁移侧缺 deny-list 门 | **已消解** | `migrate.ps1:283-289`（动作门后、系统目录禁区前，无 catalog 例外）；`host-govern.ps1:132` 传参；`config.ps1:223` 声明键；试跑默认档与声明面两通路均 `skipped` |
| 迁移侧缺风险档 / 提权门 | **已消解** | `migrate.ps1:299-305`、`:307-313`；`$Elevated` 已成判据；`win.migrate.tsv:13` 默认档现 `skipped`；`-HighRisk` / 声明面 `high_risk: on` 两条路径均 `migrated` |

**回归**：`tests/*.test.ps1` 十个文件 **613 断言 0 失败**（较修复前 591 增 22 条）；`check_skill_contracts.py` / `check_norms.py` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` 均 exit=0；`openspec validate add-host-govern-skill --strict` = valid。

**分层证据与门禁自证**：见 `dev-notes/test-reports/add-host-clean-skill/gate-selfcheck.md`（四份 `summary.json` 均 `pass`、指纹 `5c4b800…`；门禁 `allowed=true`、`evidence_source` 四路齐备、判定耗时 162/183/161 ms）。

**复核新提建议（均为 SUGGESTION，本轮已处理 4 条）**：

- 已处理：`report-only` 与其他门序不一致（三道门改为只在非只读档生效，补 M5.5/M5.6）；`tasks.md` 断言计数 16 → 17；`SKILL.md` description 门归属不对称；`migration-standards.md` 对「双重生效」的过度承诺（改为「系统目录与枚举类双层；deny-list 与提权由执行层强制」）。
- 已处理：入口级回归缺口 → 已补 integration I10。
- 记账未处理：`report.ps1:289-303` 迁移量值列取 clean 字段等既有 WARNING（见 §三）。

## 六、核对结论

- **初核**：CRITICAL 2 条（均带 `<file>:<lines>` 证据）→ 按 `references/verify-standards.md` §三 / §七 判为「目标塌」，停止闭环、不推送分支、交人裁定。
- **人判**：治本——覆盖迁移侧、补实现。
- **复核**：两条 CRITICAL 均消解，未引入新阻断项，**可复核 CRITICAL 数：0**；其余 WARNING / SUGGESTION 记账后继续闭环。

**最后更新**：2026-11-01
**版本**：0.2
