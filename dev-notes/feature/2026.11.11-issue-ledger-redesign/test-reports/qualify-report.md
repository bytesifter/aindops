# 验证报告 issue-ledger-redesign

- 时间：2026-11-11 23:47:00
- 分支：issue-ledger-redesign
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：`and-feature-qualify/references/verify-standards.md` v2.7
- 代码指纹：`db449599d0bb2f65cae154751331f4985dcef7c550856b855bd1a3deccfbce6c`

## 要点（先看这里）

- 本轮验证：门禁全绿（`allowed=true`），change `issue-ledger` 12/12；`unit` 双层 pass，`systest` / `e2e` 按计划显式豁免；一致性核对可复核 CRITICAL 数 0。
- 证据：`unit/andops` 356/356、`unit/cli` 112 通过 + 2 跳过 + 0 失败，`shell-syntax` rc=0；同指纹 `db449599…`；零工作负载项目 `build` / `up` 幂等成功。
- 需要你处理 / 异常：无阻断；1 条记账——异步 `collect` 不派生 `summary.json`（F-01），unit 取证改用同步形态。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（12/12） | `worktree_merge_check.py --completeness-only --change issue-ledger` 输出 `verdict=complete`，无需人判 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 `ok`；页脚 `**批次**：2026.11.11` + `**change 清单**：issue-ledger`；语义结论见末节 |
| 形态声明 / 复核结果 | 未声明（`pure_doc.declared=null`、`review=not_declared`） | 本轮改 `norms/` 与 `skills/`，按 `./norms/AGENTS-docs.md` §1.8「[禁止] 把 norms/、skills/ 视作纯文档」从严，三件套照走 |
| 本地镜像同步 | 已同步（`mirrored: 0`） | 验证前已运行 `local_copy_sync.py`（checker / 两份 standards / 测试镜像均已同步）；本次复跑 0 处待镜像 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 本轮改动已提交：`55acc01a`（实现）、`2cea4325`（design D7 修正 + 一致性报告）、`ea51ab7c`（分支全 ref 对齐）；验证前无未提交实现改动 |
| 2. 同步主干 | 执行 | `git merge master` → `Already up to date`（分支基点 = master `1d7871d6`） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 **0**；1 条 WARNING（design D7 原写 and-norm-audit 接入，已按实现修正）与 1 条 SUGGESTION 记账；明细见 `consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/issue-ledger-redesign` = `ea51ab7c`（推送成功，目标机可 fetch） |
| 6. 检出 | 执行 | 目标机 101：`fetch` + `worktree add ~/.andops/worktrees/andops/issue-ledger-redesign` → `check --json` = `{"overall":"pass"}` |
| 7. 单元测试 | 执行 | `test --layer unit`：andops 356/356 pass；cli 112/114 pass（2 skipped、0 failed）；carrier `shared-runner`，同指纹 |
| 8. 构建/部署 | 执行 | `build` rc=0（零工作负载 / 零镜像）；`up --env test --branch issue-ledger-redesign` rc=0（ns `andops-issue-ledger-redesign`） |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `systest` / `e2e` 均 `not_needed`（无接口与运行产物变化），不产生证据义务 |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}/summary.json` + `report.md`；`latest/checks/shell-syntax.json`；原始件 `runs/` 已回传 |
| 11. 提交并推送 | 执行 | 本报告 + 分层证据 + 一致性报告随本提交入库并推送同分支 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7（unit 取证形态） | 未走 `test --async` / `collect`，改用同步 `test --layer unit` | `verify-standards.md` §三 + `./norms/AGENTS-test.md` §3.2：证据必须由收集方派生 `summary.json`；异步 `collect` 只搬文件（F-01），同步是唯一可取证形态 |
| 步骤 9（环境层） | 未跑 `systest` / `e2e` | 计划表态 `not_needed` 且理由非空（`./norms/AGENTS-test.md` §1.3）——事前豁免、不产生证据义务，与「激活未执行」不同通道 |
| 静态检查 | `shell-syntax` 独立于层表态照跑 | 声明面 `static_checks` 声明驱动（`./norms/AGENTS-test.md` §4.4） |
| 分支全 ref | 执行期把分支由 `issue-ledger-redesign` 对齐为 `feature/issue-ledger-redesign`（feat_dir 不变），因此重跑 unit / static 取证 | `verify-standards.md` §二 入口与非 master 分支约定；证据指纹以重跑后为准 |
| 内容面 | `code` 未调审计 skill | 迭代页脚 `**内容面**：code`；本 skill 内容面路由不覆盖 `code`（无需审计） |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.11-issue-ledger-redesign | code | 不适用（`code` 面无需） | — | — |

## 实施发现与待登记清单

> 单写者口径：qualify 不改 `dev-notes/issues.md`；以下由 `and-feature-admit` 在准入时汇总登记。

| 发现 | 去向 | 备注 |
|------|------|------|
| F-01 异步 `collect` 只搬文件、不派生 `summary.json` | `async-evidence-close`（既有行） | 本轮 unit 取证因此改同步；无需新增台账行 |
| 设计 D7 的 and-norm-audit 接入表述与实现不符 | 已在 `issue-ledger` 内修正 design D7 | 非缺陷、无新台账项 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-issue-ledger-redesign | R-1→D1/D6；R-2→D5；R-3→D2/D4；R-4→D3；R-5→D7；`unit` 通过标准含 checker 单测 + 全量 pytest | 对齐 | 五条 R 均有技术决策承接；`unit` 已由 356+112 用例与 checker 7 用例兑现，`systest` / `e2e` 豁免理由与「无接口 / 无运行产物」一致 |

## 图例

- 短把手：迭代 = `dev-notes/feature/2026.11.11-issue-ledger-redesign/`；change = `issue-ledger`。

