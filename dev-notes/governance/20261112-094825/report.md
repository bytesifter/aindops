# 集成收口报告 20261112-094825

- 时间：2026-11-12 09:48:25
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：M（`D:/code/andops`，master 分支）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md v2.8

## 要点（先看这里）

- 合并 1 个分支：`feature/issue-ledger-redesign`（change `issue-ledger`），问题台账迁出 `docs/roadmap.md` 到 `dev-notes/issues.md`（31 条 + 已关闭索引）。
- 「两个 worktree」核对：`fix-declaration-residue` 已在上一轮 admit 合并（`1a653ed2`，本轮无操作）；本轮实际只有 `issue-ledger-redesign` 未合并。
- **master 补齐**：roadmap 版本回退（分支解析为 1.5）已补到 **1.7**、`最后更新` 2026-11-12；`issues.md` 31 条含 F-29/F-30/F-31；`dev-notes/README.md` 常驻页索引已含 `issues.md`。
- 归档 1 个 change；收口提交与发布后按 `delivery` 做 master 集成验证（unit/build/up/systest/e2e）。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/issue-ledger-redesign | 2026.11.11-issue-ledger-redesign | issue-ledger | unit needed；systest / e2e 显式 not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`） | 已合并(--no-ff) `3de5e46b` | 分支已删除（origin，尖端 `b5cacf43`） |

- 门禁实测（`worktree_merge_check.py --dir <feature worktree> --branch feature/issue-ledger-redesign`，原始判定 `evidence/gate-issue-ledger.json`）：`allowed=true`、`reasons=[]`、`per_layer` unit `pass` / systest `skipped` / e2e `skipped`、`per_check` shell-syntax `pass`、`iteration_binding.status=ok`（carried 1 = declared 1）、`docs_triad` 全 `ok`、`task_completeness` issue-ledger 12/12、`pure_doc` `not_declared`；证据来源 `unit/andops` + `unit/cli`，指纹 `59a9d54a…`。
- 语义冲突预判：该分支已在 `97e6f592` 将 master 合并进分支，并把 `docs/roadmap.md` 的 F 状态与 F-29..F-31 迁入 `dev-notes/issues.md`；因此 master 是分支的祖先，本轮合并无冲突（先后两次 `merge --no-ff` 均为 clean）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-issue-ledger-redesign | R-1..R-6（单文件台账 / 单写者 / 状态闭集 / 关闭索引 / checker / roadmap 指针）→ D1..D7；unit 通过标准齐备 | 对齐 | `docs_triad` 全 ok；unit 双层证据同指纹 `59a9d54a`；systest / e2e 显式 not_needed；`dev-notes/issues.md` 31 条与 roadmap 指针一致 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| issue-ledger | 过（unit needed） | 已归档（`archive/2026-11-12-issue-ledger`） | 未合并进主 spec（`skip_specs`） | 是（T1 结构提交） |

## master 补齐（合并后）

| 项 | 处置 | 结果 |
|----|------|------|
| `docs/roadmap.md` §7.1 | 由问题表改为**指针**（唯一落点 `../dev-notes/issues.md`），版本由分支解析出的 1.5 **补到 1.7**，`最后更新` 2026-11-12 | 已补齐 |
| `dev-notes/issues.md` | 31 条（F-01…F-31）+ 已关闭索引；F-29/F-30/F-31 在位；F-01/F-03/F-05/F-19/F-20 在「已关闭（索引）」 | 完整 |
| `dev-notes/README.md` | 常驻页声明已含 `issues.md`（单文件台账，非动作类） | 已含 |
| 引用面 | `skills/and-feature-admit|qualify` 的标准指针更新由分支携带；`docs/roadmap.md` 指针生效 | 无悬挂 F 表引用 |

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: issue-ledger master 收口（台账迁出 + roadmap 补齐 v1.7）` | 成功 | T1 结构提交：归档产物 + roadmap 补齐随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261112-094825` | 成功 | T1 报告骨架提交 |

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` rc=0（零工作负载 / 零镜像）；`up --env test --branch master` rc=0（ns `andops-master`） |
| unit | 已执行 | andops 365/365、cli 112 通过 + 2 跳过 + 0 失败（carrier `shared-runner`）；同指纹 `dd09102e…` |
| integration（系统内） | 已执行 | systest 28 套件全通过（28/28），同指纹 `dd09102e…`——此前 27/28 的 F-19 红已消失 |
| e2e | 已执行 | 全动词演练 pass（build → up → check → smoke → recycle ×2 → entry-contract），同指纹 |

- 档位 `delivery`：三层全跑（见 `integration-standards.md` §九）；T1 骨架四行固定 `未执行(待 T2)`。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 检查后无其他未合并对象；`fix-declaration-residue` 已在前轮合并，`add-dsh-target` / `record-known-issues` 早已合并 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.11-issue-ledger-redesign | code | 不适用（`code` 面无需填本表） | — | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 目标机工作树 | `feature/issue-ledger-redesign` 目标机工作树脏 7，`worktree remove` 被拒（未 `--force`）；保留交人工 |
| 分支派生回收（ns） | 目标机存在 `andops-feature-issue-ledger-redesign` 与 `andops-issue-ledger-redesign` 两个 ns；入口 `recycle` 预计仍受 F-21（快照全停）影响，待 T2 实测 |
| 本地工作树 / 分支 | dsh 宿主无 OpenCode `DELETE /api/worktree` 等价入口（N/A）；本地 worktree 保留 |

## T2 追加（集成验证与收口核对）

- 执行时间 2026-11-12 09:49–09:56；目标机 101。目标机 master worktree 供给：`fetch` + `merge --ff-only origin/master` 至 `69042e95`；就绪门 `check --json` = `{"overall":"pass"}`。
- 证据回传：target `dev-notes/governance/20261112-095106|095109|095248|095303` 的 `evidence/{unit,systest,e2e,runs}` 已回传入库至 `evidence/`；全部 `code_fingerprint` = `dd09102e…`（master 集成树）。
- 修复核对（`delivery` 全跑带来的直接证据）：
  - **F-19 已消失**：systest 28/28 全通过（此前 27/28，唯一红为 `registry-ui-surface.test.sh` 的 `.opencode` 硬编码）。
  - **F-20 已消失**：`wait --job --json` 现输出 `runner_rc` 字段（本轮 `runner_rc=0`），不再只报 Job 完成条件。
  - **F-01 已消失**：`test --collect` 现直接判 `status=pass` 并派生 `summary.json`（unit 两份、systest 一份均可被 G3 寻址）。
  - **F-21 范围收窄**：e2e 演练内 `recycle --branch master` 两次均成功（master ns 被回收）；但 `andops-feature-issue-ledger-redesign` 与 `andops-issue-ledger-redesign` 两个 ns 实测 `recycle` 均 **rc=2（快照全停）**，未回收。
  - **F-27 仍存在**：本轮证据仍散落 4 个时间戳目录（`095106` unit/andops、`095109` unit/cli、`095248` systest、`095303` e2e），证明「入口证据根按调用时刻取时间戳」未修。
  - **F-29 仍存在**：e2e 回收 master ns 后，101 全局 Completed pod 48 / Job 58（本轮测试新增大于回收）。
- master 补齐复核：`docs/roadmap.md` §7.1 为指针、版本 **1.7**、`最后更新` 2026-11-12；`dev-notes/issues.md` 31 条（F-01…F-31）+ 已关闭索引；`dev-notes/README.md` 常驻页索引含 `issues.md`；全仓无悬挂 F 表引用。
- 目标机残留（记账）：master worktree 内历次 `dev-notes/governance/20261112-*` 未入库目录（证据已回传）；`andops-feature-issue-ledger-redesign` 与 `andops-issue-ledger-redesign` 两个 ns 待回收（F-21 范围）。

## 图例

- 短把手：M = `D:/code/andops`（master worktree，本轮执行入口）。
