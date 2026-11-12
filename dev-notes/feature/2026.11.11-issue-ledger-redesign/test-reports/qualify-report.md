# 验证报告 issue-ledger-redesign

- 时间：2026-11-12 09:16:00
- 分支：feature/issue-ledger-redesign
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：`and-feature-qualify/references/verify-standards.md` v2.7
- 代码指纹：`59a9d54ab126435c06c4bc395c2c30257d68e18c024ce768e8969c7e7a2d5ebd`

## 要点（先看这里）

- 本轮验证：master 前进 19 提交后重新准出；`allowed=true`，change `issue-ledger` 12/12，`unit` 双层 pass，`systest` / `e2e` 按计划豁免，一致性核对可复核 CRITICAL 数 0。
- 证据：`unit/andops` 365/365、`unit/cli` 112 通过 + 2 跳过 + 0 失败，`shell-syntax` rc=0；同指纹 `59a9d54a…`；`build` / `up` 幂等成功。
- 需要你处理 / 异常：无阻断；2 条记账——异步取证仍用同步形态（F-01 已在 master 关闭）；master 合并的 roadmap 语义冲突已按人工确认解法落地。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（12/12） | `worktree_merge_check.py --completeness-only --change issue-ledger` 输出 `verdict=complete` |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 `ok`；页脚 `**批次**：2026.11.11` + `**change 清单**：issue-ledger` |
| 形态声明 / 复核结果 | 未声明（`pure_doc.declared=null`、`review=not_declared`） | 本轮改 `norms/` 与 `skills/`，按 `./norms/AGENTS-docs.md` §1.8 从严，三件套照走 |
| 本地镜像同步 | 已同步（`mirrored: 0`） | merge 后复跑 `local_copy_sync.py` 0 处待镜像；`check_skill_copy_sync.py` 0 处不一致 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 本轮改动已提交：`55acc01a`（实现）、`2cea4325`（design D7 修正 + 一致性）、`ea51ab7c`（分支全 ref）、`0e5b35eb`（首轮证据）、`97e6f592`（master 合并） |
| 2. 同步主干 | 执行 | `git merge master` 合入 19 个提交；`docs/roadmap.md` 冲突（master 仍维护旧表并新增 F-29..31 / 关闭 5 条），解法见步骤 3；合并提交 `97e6f592` |
| 3. 冲突解决 | 执行 | **语义冲突**（同一逻辑区域双方修改）：经人工确认后保留分支的 roadmap 指针，把 master 的 F-01/F-03/F-05/F-19/F-20 关闭状态与 F-29/F-30/F-31 迁入 `dev-notes/issues.md`；其余文件自动合并 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 **0**；merge 后追加核对说明，见 `consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/issue-ledger-redesign` = `97e6f592`（合并推送；证据提交随后再推） |
| 6. 检出 | 执行 | 目标机工作树更新至 `97e6f592`；`check --json` = `{"overall":"pass"}` |
| 7. 单元测试 | 执行 | `test --layer unit`：andops **365/365** pass；cli 112/114 pass（2 skipped、0 failed）；carrier `shared-runner`，同指纹 |
| 8. 构建/部署 | 执行 | `build` rc=0（零工作负载 / 零镜像）；`up --env test --branch feature/issue-ledger-redesign` rc=0 |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `systest` / `e2e` 均 `not_needed`（无接口与运行产物变化），不产生证据义务 |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}/summary.json` + `report.md`；`latest/checks/shell-syntax.json`；原始件 `runs/` 已回传 |
| 11. 提交并推送 | 执行 | 本报告 + 分层证据 + 一致性报告随本提交入库并推送同分支 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7（unit 取证形态） | 未走 `test --async` / `collect`，改用同步 `test --layer unit` | `verify-standards.md` §三 + `./norms/AGENTS-test.md` §3.2：证据必须由收集方派生 `summary.json`；F-01 虽已在 master 关闭，本轮仍按同步取证 |
| 步骤 2/3（master 合并） | roadmap 语义冲突，解法经人工确认后执行（保留指针 + 台账迁移） | `verify-standards.md` §四：语义冲突 [禁止] 自动决定解法；本轮由调用者确认后落地 |
| 步骤 9（环境层） | 未跑 `systest` / `e2e` | 计划表态 `not_needed` 且理由非空（`./norms/AGENTS-test.md` §1.3）——事前豁免、不产生证据义务 |
| 分支全 ref | 首轮后把分支对齐为 `feature/issue-ledger-redesign`（feat_dir 不变），因此重跑取证 | `verify-standards.md` §二 入口与非 master 分支约定；证据指纹以重跑后为准 |
| 台账写入 | 本轮 merge 归一在 qualify 侧写入 `issues.md`（一次性迁移例外） | 单写者规则（`verify-standards.md` §八）约束常规登记；本轮是把 master 旧表迁入新台账的收口动作，常规登记仍归 admit |
| 内容面 | `code` 未调审计 skill | 迭代页脚 `**内容面**：code`；本 skill 内容面路由不覆盖 `code`（无需审计） |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.11-issue-ledger-redesign | code | 不适用（`code` 面无需） | — | — |

## 实施发现与待登记清单

> 单写者口径：qualify 不改台账（本轮 merge 归一的迁移例外除外）；常规发现由 `and-feature-admit` 准入时汇总登记。

| 发现 | 去向 | 备注 |
|------|------|------|
| F-01 / F-03 / F-05 / F-19 / F-20 已由 master 的 close-async-evidence / enforce-admit-merge-form / fix-declaration-residue 关闭 | 已迁入台账已关闭索引（关闭依据取自 master） | 本轮 merge 归一，一次性迁移 |
| F-29 / F-30 / F-31 为 master 新增问题 | 已迁入台账开放表（入口 P1 / skill P1 / 入口 P1） | 同上 |
| 无新增缺陷 | — | — |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-issue-ledger-redesign | R-1→D1/D6；R-2→D5；R-3→D2/D4；R-4→D3；R-5→D7；`unit` 通过标准含 checker 单测 + 全量 pytest | 对齐 | 五条 R 均有技术决策承接；`unit` 已由 365+112 用例与 checker 7 用例兑现，`systest` / `e2e` 豁免理由一致 |

## 图例

- 短把手：迭代 = `dev-notes/feature/2026.11.11-issue-ledger-redesign/`；change = `issue-ledger`。
