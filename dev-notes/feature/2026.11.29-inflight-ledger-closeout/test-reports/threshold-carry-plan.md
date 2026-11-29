# 门槛余项承接与执行计划（change carry-closeout-threshold-tasks）

**迭代**：2026.11.29-inflight-ledger-closeout　**日期**：2026-11-29
**说明**：本文是「13 条门槛项判定表」的落地附件。`test-plan.md` 属迭代三件套（随后续起草落盘），届时本文 §5 / §6 两节并入其「分层验证」与「治理轮演练」节——**内容先在此定稿**，避免与三件套起草轮重复。

## 1. 13 行现状证据复验（task 1.1）

复验命令：逐指针读取行文本并比对关键词（`python` 脚本一次跑完，输出见下表）。全部 **OK**。

| # | 项 | 指针 | 复验结果 |
|---|---|---|---|
| 1 | reclaim 1.4 评审结论 | `skills/_shared/references/safety-redlines.md:71` | OK（「三条删除通道」判据正文在位） |
| 2 | reclaim 5.2 目标机通道 2 | `norms/flow/discard-standards.md:118-125`（乙档删除序列） | OK（`## 九` 于 `:143`，序列在位） |
| 3 | reclaim 5.3 批量演练 | 同上 + 治理报告四态账缺失 | OK（近两份报告无四态账，见 §6） |
| 4 | reclaim 6.1 prune 实现/运行面 | `deploy/deploy.sh:38`（usage）/ `:2522`（分发）/ `:2048`（实现） | OK |
| 5 | reclaim 6.2 治理侧调用点 | `norms/flow/governance-standards.md:67` / `:109`；`skills/and-env-tidy/SKILL.md:73` | 本轮已改为真实调用形态（§2 记录） |
| 6 | reclaim 7.1 recycle 两保护 | `deploy/deploy.sh:2302`（拒收回）/ `:2382`（runner 保留集） | OK |
| 7 | reclaim 9.2 演练 | `norms/flow/discard-standards.md:143-150` | OK（判据在位；运行级待治理轮） |
| 8 | reclaim 9.4 台账 | `dev-notes/issues.md:30` / `:103` / `:106` | OK（关闭依据草稿见 `ledger-closeout-draft.md`） |
| 9 | evidence 4.2 `(15-a)/(15-b)` | `deploy/tests/entry-contract.test.sh:1407` / `:1410` | OK |
| 10 | evidence 4.3 整体回归 | 同上套件 | OK（本机无 POSIX bash，见 §5 门槛） |
| 11 | evidence 6.1 工作树空 + runs 对拍 | `norms/core/AGENTS-test.md` §3.2 | OK（判据在位；运行级待目标机） |
| 12 | evidence 6.2 全量守卫 | 本地四项 + 套件一项 | OK（本地四项 rc=0，见 §7） |
| 13 | evidence 6.3 文档映射 | `docs/reference/contracts/evidence.md`（存在）；`docs/architecture/contracts/evidence.md`（不存在） | OK（活跃面零命中，见 §3） |

其他复验事实：

- `deploy/deploy.sh:1639` 含 `env -u EV_ROOT -u EV_LATEST bash "${REPO_ROOT}/deploy/tests/entry-contract.test.sh"`（F-46 的真实位置）。
- 本机 bash 现状：`bash -c 'echo BASH_OK'` rc=1、stdout 空（WindowsApps 的 WSL 桩且无已安装分发）→ [禁止] 本机代跑套件。

## 2. reclaim 6.2 落地（本轮实现面）

- `norms/flow/governance-standards.md` §四 清理条：散文「经入口 `prune`（入口未暴露 → 记原因）」→ 真实调用形态 `deploy/deploy.sh prune --scope images|ns|tmp [--dry-run]` + 降级分支「入口不可用（目标机不可达 / 入口未部署 / 无 POSIX bash 执行面）→ 记原因」；判据仍指 `./norms/flow/AGENTS-deploy.md` §3.2（[禁止] 复述）。§五 失败纪律同步为「入口不可用」。
- `skills/and-env-tidy/SKILL.md` 义务段同口径（形态示例 + 指针到标准 §四 + 降级分支）；version `0.14.0 → 0.14.1`。
- `norms/flow/governance-standards.md` version `2.8 → 2.9`、最后更新 2026-11-29。
- 验证：`check_norms.py` rc=0（errors 0）；`check_skill_contracts.py` rc=0；`test_report_contract.py` rc=0；`prune --scope` 在标准 1 处、SKILL 1 处命中；`入口未暴露` 旧措辞 0 处残留。

## 3. 文档映射核对（task 3.1 / 3.2）

**权威更正（实施发现）**：变更-文档映射在 `./norms/flow/AGENTS-docs-flow.md` **§二**（planning 稿原写 `./norms/core/AGENTS-docs.md` §三，属错误指针，已在 proposal / design / tasks 一并改正）。

活跃面检索：`docs/architecture/contracts/evidence` 在 `norms/`、`skills/`、`deploy/`、`docs/` 全树 **零命中**；旧路径只出现在已归档 change 的 `tasks.md`（历史冻结，[禁止] 回改）→ 3.1 结论 = **无需修正，记零命中审计**。

| 变更内容 | 映射表判据（§二 关键词） | 结论 |
|---|---|---|
| 治理标准清理条改调用形态（`norms/flow/governance-standards.md`） | 无 API / 功能 / 配置 / 架构 / 部署脚本变更关键词 | 纯内部（规范措辞）→ **无强制文档同步项** |
| `skills/and-env-tidy/SKILL.md` 义务段措辞 | 同上 | 同上 |
| 契约投影 `docs/reference/contracts/evidence.md` / `reclaim.md` | 回收判据与四态闭集**未改** | 不同步（指针仍有效） |
| 下游项目承接项 | 「契约 / 下游」未命中（无 `deploy.sh` 契约变更） | `requirements.md` 下游承接项无新增；三件套起草轮以此结论为准 |

## 4. 1.4 评审签认（task 4.1）

按 `../openspec/changes/carry-closeout-threshold-tasks/design.md` §D7 逐条确认：

| # | 结论 | 签认 |
|---|---|---|
| ① | 通道 1 退通道 2 的 fallback：`git worktree remove` 在「仅含忽略件」时静默连带删除 → 判据①必须把忽略件展开到**文件粒度**取证（`--ignored=matching -uall`、`!! <目录>/` 二次展开） | **无异议**（2026-11-29 人签认） |
| ② | 脏工作区（任何未跟踪 / 忽略 / 修改件）一律走通道 2（逐件取证 → 白名单 `git clean -fd --` / `git restore --` → 移除树 → 删分支） | **无异议**（2026-11-29 人签认） |
| ③ | 非目标边界：不含 registry / ns 回收（归入口 `recycle`）、不含目标机 git 载体之外的写、不含会话删除（只经宿主工具）、[禁止] `--force` / `-D` 兜底 | **无异议**（2026-11-29 人签认） |

**评审结论**：三条均无异议，1.4 门槛项（评审结论 + 通道口径与非目标边界）以本条记录收口。

## 5. 目标机运行级批（task 5.1，随部署 / 验证轮执行）

**门槛（三条全满足才执行）**：① 目标机 `115` 可达（`.dsh/machines/active` = `115`；`.dsh/machines/115.env` `HOST=10.126.126.1`）；② base clone 内本迭代对应分支工作树存在；③ 目标机有 POSIX bash。**任一条不满足 → 记原因，[禁止] 判通过、[禁止] 以本机 WSL 桩代跑。**

| 判定表行 | 命令（目标机 base clone 工作树内） | 预期 / 证据落点 |
|---|---|---|
| 4（reclaim 6.1 运行面） | `bash deploy/deploy.sh --help` | 输出含 `prune`；输出入 `test-reports/` |
| 6（reclaim 7.1 运行面） | `bash deploy/tests/entry-contract.test.sh` | 两条用例通过（Running ns 不回收 / `*/runner-*` 不在候选）；rc + 摘要入 `test-reports/` |
| 9（evidence 4.2） | 同上套件 | `(15-a)` / `(15-b)` 两项通过；逐项结果入 `test-reports/` |
| 10（evidence 4.3） | `EV_ROOT=/x EV_LATEST=latest bash deploy/tests/entry-contract.test.sh` | 整体 rc=0（调用方显式导出证据面时契约步不失败） |
| 11（evidence 6.1） | `git -C <wt> status --porcelain -uall` + `runs/` 对拍（文件名集合 + 逐件 `git hash-object` 相等） | 工作树为空；对拍表入 `test-reports/` |
| 12（evidence 6.2 套件项） | 同 10 | rc=0 与 Python 四项 rc=0 合并成「全量守卫」节 |
| 2（reclaim 5.2） | 单对象：取证 → 白名单 `git clean -fd -- <路径…>` → `git worktree remove <wt>` → `git -C <bare> branch -d <branch>` | `git worktree list` 项数减一 + 四项核查「已收敛」；`path` / `proof` 入 `test-reports/` |

## 6. 9.2 演练前置清单（task 6.1，交 `and-feature-discard` 治理轮）

- **对象来源**：最近治理报告稳定小节——`dev-notes/governance/20261128-223600/report.md:56` `## 已合并载体残留（无主）`（6 条目标机已合并 feature 工作树，逐条 40 位尖端 SHA），及同报告 `## 目标机分支残留（无主）`。
- **挑选要求**：通道 1 / 2 / 3 **各 ≥ 1**；每对象 [必须] 经人**逐对象**授权（对象 + 理由 + 丢失清单）。
- **账目形态**：四态（**已回收** / **已不存在** / **不应删** / **失败**）+ `path` + `proof` + 尖端 SHA，[禁止] 自造第五态。
- **证据落点**：`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（§九 指定落点；`2026-11-20` 的 `drill-reclaim.md` 落点不合此口径，不能充当本轮证据）。
- **失败纪律**：git 拒绝即该对象停、记原因、继续其他对象；[禁止] `--force` / `-D` / `clean -x`。
- **判据指针**：`./norms/flow/discard-standards.md` §九。
- **本轮边界**：本 change 只登记触发点与前置清单，**不执行演练、不写「演练完成」类陈述**。核查方式：`Select-String '演练完成'` 的每处命中 [必须] 同句含 `[禁止]` / `不写` / `不执行` 等否定语——实测 3 处命中全为禁令句，**阳性宣称 0 处**。

## 7. 判定表与证据对拍（task 7.2）

13 行逐行对拍：证据可指认（§1 全 OK）**是**；归宿与验收形态有可执行命令或可指认交付物 **是**（运行级行 → §5 命令表；治理轮行 → §6 清单；本地行 → 已落地或本轮实现）。

| 行 | 证据可指认 | 验收形态可执行 | 结论 |
|---|---|---|---|
| 1 | 是 | 是（§4 签认） | 通过 |
| 2 | 是 | 是（§5 单对象序列） | 通过 |
| 3 | 是 | 是（§6 清单） | 通过 |
| 4 | 是 | 是（§5 `--help`） | 通过 |
| 5 | 是 | 是（§2 已落地 + checker） | 通过 |
| 6 | 是 | 是（§5 两条用例） | 通过 |
| 7 | 是 | 是（§6 清单） | 通过 |
| 8 | 是 | 是（`ledger-closeout-draft.md`） | 通过 |
| 9 | 是 | 是（§5 套件） | 通过 |
| 10 | 是 | 是（§5 整体回归） | 通过 |
| 11 | 是 | 是（§5 对拍） | 通过 |
| 12 | 是 | 是（§5 + 本地四项 rc=0） | 通过 |
| 13 | 是 | 是（§3 零命中审计 + 映射表核对） | 通过 |

**本地全量守卫（task 5.2 / 7.1，2026-11-29 实测）**

| 命令 | rc |
|---|---|
| `check_issue_ledger.py .` | 0 |
| `check_demand_backlog.py .` | 0 |
| `check_norms.py .` | 0（errors 0） |
| `check_skill_contracts.py` | 0 |
| `check_skill_copy_sync.py .` | 0（先跑 `local_copy_sync.py` 同步 1 件） |
| `check_docs.py .` | 0 |
| `test_report_contract.py` | 0 |
| `check_bom_free.py .` | 0 |
| `python -m pytest skills/_shared/tests -q` | 0（**782 passed**，362.81s） |

**运行级批的门槛复验**：目标机 `115` 已声明、宿主 `ssh` 可用；连接与 base clone 工作树存在性未实测（不发起连接）→ 该批归部署 / 验证轮，[禁止] 以「本机跑不通」当通过。
