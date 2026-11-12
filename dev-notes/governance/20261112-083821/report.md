# 集成收口报告 20261112-083821

- 时间：2026-11-12 08:38:21
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：M（`D:/code/andops`，master 分支）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：**unit-only（宽松）**
- 集成标准版本：references/integration-standards.md v2.8

## 要点（先看这里）

- 本轮合并 2 个分支：`fix-residue-and-merge-form`（携带 fix-declaration-residue / enforce-admit-merge-form）与 `close-async-evidence`；归档 3 个 change。
- **宽松授权**：close-async 的 G3 未兑现（systest fail = F-19 既有红、e2e 因失败即停未执行），经用户明确授权后合并；F-19 由同批 `fix-declaration-residue` 修复，依赖关系留痕见下。
- 语义冲突已按授权解：close-async 与 master 的 F-21/F-22 编号冲突 → 分支两条重编号为 **F-30/F-31**，roadmap 版本 1.6；F-01/F-03/F-05/F-19/F-20 状态收口。
- 需要你处理：ns 回收仍全停（F-21）；目标机 2 个工作树脏被拒；本地工作树删除在 dsh 宿主 N/A。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/fix-residue-and-merge-form | 2026.11.11-fix-residue-and-merge-form | fix-declaration-residue, enforce-admit-merge-form | unit / systest needed；e2e not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`） | 已合并(--no-ff) `1a653ed2` | 分支已删除（origin，尖端 `4d567e6c`） |
| feature/close-async-evidence | 2026.11.11-close-async-evidence | close-async-evidence | unit / systest / e2e needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 未过（`allowed=false`：systest `fail` = F-19；e2e `missing`）→ **宽松授权合并** | 已合并(--no-ff) `42668371` | 分支已删除（origin，尖端 `adcbf729`） |

- 门禁判据：迭代解析 + 计划表态 + 三件套 + 迭代↔change 双向一致 + G3 测试完整性（`worktree_merge_check.py` 确定性输出 + AI 层语义判定）。本轮原始判定：`_gate_fix.json`（allowed=true，unit/systest pass、e2e skipped）、`_gate_close.json`（allowed=false，unit pass、systest fail、e2e missing）。
- **宽松豁免留痕（人工授权）**：用户指令「采用宽松模式，把前面两个 worktree 合并过来」→ 对 close-async 的 G3 未兑现予以豁免。豁免依据：① unit 双层 pass（andops / cli，同指纹）；② systest 唯一失败为 **F-19**（`registry-ui-surface.test.sh` 硬编码 `.opencode/machines`），该缺口由同批先合入的 `fix-declaration-residue` 修复；③ e2e 因 systest 失败即停未执行（`verification-pipeline.md` §三）；④ profile `unit-only` 的 master 集成验证不要求环境层全跑。豁免不改变安全红线。
- 语义冲突（roadmap）：close-async 分支在 F-20 之后加入自己的 F-21（准入豁免）/ F-22（ref 读取），与 master 既有的 F-21（recycle 快照）/ F-22（dsh 操作面）同号。经用户授权：保留 master F-21…F-29，分支两条重编号为 F-30/F-31；F-01/F-03/F-20 置 `已关闭(close-async-evidence)`，F-05 置 `已关闭(enforce-admit-merge-form)`，F-19 置 `已关闭(fix-declaration-residue)`；roadmap 版本 1.5 → **1.6**。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-fix-residue-and-merge-form | R-1/R-2（F-19 残留收敛、F-05 合并形态守卫）→ 决策与 unit/systest 通过标准齐备 | 对齐 | 迭代三件套 `docs_triad` 全 ok；unit/systest 证据同指纹 `d3fb94c`；e2e 显式 not_needed |
| 2026.11.11-close-async-evidence | R-1..R-4（async 证据链 / wait rc / e2e env / 计数）→ D1..D4；unit 与 systest 为 needed，e2e needed | 对齐（证据强度按宽松授权） | 四 R 均有决策承接；systest 红为 F-19 既有缺口且由同批修复；e2e 因失败即停未执行，已留痕 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| fix-declaration-residue | 过（unit/systest） | 已归档（`archive/2026-11-12-fix-declaration-residue`） | 未合并进主 spec（`skip_specs`） | 是（T1 结构提交） |
| enforce-admit-merge-form | 过（unit/systest） | 已归档（`archive/2026-11-12-enforce-admit-merge-form`） | 未合并进主 spec（`skip_specs`） | 是（T1 结构提交） |
| close-async-evidence | **未过**（systest fail / e2e missing）→ 宽松授权 | 已归档（`archive/2026-11-12-close-async-evidence`） | 未合并进主 spec（`skip_specs`） | 是（T1 结构提交） |

- 归档资格合并后复判：三分支均已合并 master；`close-async-evidence` 任务 23/24（6.3 待迭代三件套 + systest），按宽松授权与「`openspec archive` 通过即达成」归档并留痕。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: fix-residue-and-merge-form + close-async-evidence master 收口` | 成功 | T1 结构提交：归档产物随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261112-083821` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 前置提交：`docs(roadmap): 增 F-29（测试 Job 无 TTL）v1.4→1.5`（清理工作区，使 roadmap 可合；随后合并提交为 `1a653ed2` / `42668371`）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(不适用) | profile `unit-only` 不含环境步；unit 经入口 Job 直接执行，未驱动 build/up |
| unit | 已执行 | andops 358/358、cli 112 通过 + 2 跳过 + 0 失败（carrier `shared-runner`）；同指纹 `2c587759…`（master 集成树） |
| integration（系统内） | 未执行(不适用) | profile `unit-only` 不含环境层；证据按档位记 `not_executed`（原因：profile unit-only） |
| e2e | 未执行(不适用) | 同上 |

- profile `unit-only`：仅 unit；环境层（systest / e2e）按档位不执行，证据记 `not_executed`（原因：profile unit-only）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 本轮两个指定对象均已合并；其余未合并对象（`feature/issue-ledger-redesign`）不在本次「前两个」范围，未处理 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.11-fix-residue-and-merge-form / 2026.11.11-close-async-evidence | code | 不适用（`code` 面无需填本表） | — | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 分支派生回收（ns） | 入口 `recycle` 对两分支均 rc=2「快照全停：引用快照采集失败（七类负载声明未取全）」；ns 与 Completed pod 保留，交 `and-env-tidy` / 后续 `prune` |
| 目标机工作树 | `fix-residue`（脏 2）/ `close-async`（脏 1）被 git 拒绝移除（未 `--force`）；保留，交人工确认 |
| 本地工作树 / 分支 | dsh 宿主无 OpenCode `DELETE /api/worktree` 等价入口（N/A）；本地分支仍被工作树 checkout，保留 |
| 语义冲突 | roadmap F-21/F-22 编号冲突已按用户授权解（分支两条重编号 F-30/F-31，版本 1.6） |

## T2 追加（集成验证与发现即登记）

- 执行时间 2026-11-12 08:39–08:44；目标机 101（`ubuntu26-101`）。目标机 master worktree 供给：`fetch` + `merge --ff-only origin/master` 至 `7c99965`（推送后代码）；就绪门 `check --json` = `{"overall":"pass"}`。
- 证据回传：target `dev-notes/governance/20261112-083942/evidence/{unit,runs}` 已回传入库至 `evidence/`（`unit/<unit>/` 双文件 + `runs/<时间戳>-<指纹前 7 位>/` 原始件）；`code_fingerprint` = `2c587759…`（master 集成树）。
- 宽松档位留痕：profile `unit-only`，systest / e2e **按档位不执行**（证据记 `not_executed`，原因：profile unit-only）；close-async 的 systest 红（F-19）以「同批 fix-declaration-residue 的分支 systest pass 证据」+ 用户宽松授权为依据，见 T1 门禁小节。
- 发现即登记：F-30（准入豁免无独立通道）/ F-31（`--ref` 评估绑定工作区）随 close-async 合入；F-01 / F-03 / F-20 关闭于 close-async-evidence，F-05 关闭于 enforce-admit-merge-form，F-19 关闭于 fix-declaration-residue；roadmap 版本 1.6。
- 目标机残留（记账）：master worktree 内 `dev-notes/governance/20261110-* / 20261111-* / 20261112-083942` 为历次执行产生的未入库目录（证据已回传），且 36 个 Completed pod / 46 Job 仍未回收（F-29 / F-21），交后续 `prune` 与 `and-env-tidy`。
- 未执行补充项：master 环境层（systest / e2e）未跑；若需 master 侧直接确认 F-19 修复，下一轮可按 `delivery` 档补跑。

## 图例

- 短把手：M = `D:/code/andops`（master worktree，本轮执行入口）。
