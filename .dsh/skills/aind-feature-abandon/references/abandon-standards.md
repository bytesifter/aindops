# 在途迭代废弃标准（aind-feature-abandon 私有标准）

> 本文件是 `aind-feature-abandon` 的**唯一权威**：对象面与终态 / 对象清点 / 授权形态 / 丢件清单 / 与 discard、admit 的边界 / 报告要求 / 停止纪律。跨 skill 的编排事实（收口链、分工矩阵）与安全地板不在本文件承载，[禁止] 在本文件复述规范正文。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 只做**在途迭代的主动废弃**（人指名、未合并且未进主干）。已合并迭代载体回收归 `aind-feature-admit`（主回收）/ `aind-feature-discard`（乙 / 丙档）；候选驱动废弃归 `aind-feature-discard`；环境看管与扫描盘点归 `aind-env-tidy`。[禁止] 在本文件定义合并、归档或环境看管规则。

## 一、对象面与终态

| 对象类型 | 处置动作 | 终态 | 通道 |
|---|---|---|---|
| `active-change` | `openspec/changes/<change>/` 删除（**不进 archive**） | `deleted` | 文件系统（先落丢件清单） |
| `local-worktree` | `git worktree remove`（[禁止] `--force`） | `deleted` | git |
| `feature-branch`（本地） | `git branch -D`（未合并，逐对象授权） | `deleted` | git |
| `remote-ref`（feature 分支） | `git push <remote> --delete <branch>`（单独确认） | `deleted` | git（远端不可回滚，[必须] 带尖端 SHA） |
| `session`（关联会话，含子会话） | **不处置**：列交接项 | 交 tidy 归档 / discard 实删 | 宿主工具（本 skill [禁止] 调用） |

- 对象身份与 `identity_kind` 权威 = `../../_shared/references/lifecycle-object-contract.md` A 表；本表只写废弃动作。
- 删除顺序：会话交接清单 → change 目录 → worktree → 本地分支 → 远端分支（远端最后、单独确认）。

## 二、对象清点与承接反查

- 输入 = 人点名的对象；[必须] 从台账 `承接:` 行反查该迭代的在途对象（`grep 承接: <迭代三段>`），点名单 [必须] 与反查结果逐条对齐；多出 / 缺失即停并展示差集。
- 逐对象核身份：change 名 = kebab-case 且目录存在；worktree = 目录在 `git worktree list` 注册；分支 = `git rev-parse --verify` 可解析；远端分支 = `git ls-remote` 命中。
- 归属判据（哪种删除通道）指针 `../../_shared/references/reclaim-contract.md` §二 与 `../../norms/flow/AGENTS-deploy.md` §四（分支派生态）。

## 三、授权形态

- **逐对象授权**：[禁止] 批量；每个对象 [必须] 带「丢件清单 + 删除命令 + 尖端 SHA（分支类）」三件展示后才允许执行。
- `dry_run`（默认关）：为真时只出清单与计划，[必须] 不执行任何写动作。
- 远端删除 [必须] **单独确认**（与本地删除分开授权），删除前记录尖端 SHA 并写入报告。
- 授权记录 [必须] 落报告：对象 / 授权人 / 时点 / 确认文本摘要。

## 四、丢件清单

- 逐对象列「删除后不可还原」内容：未提交改动（`git status --porcelain`）、未推送提交（`rev-list --count <upstream>..HEAD`）、未入库 blob（引用不可达判定指针 `../../_shared/references/safety-redlines.md` §三）、change 目录内的定义与工件、关联会话的未固化内容。
- 清单 [必须] 与 `dry_run` 预览同源（同一份生成逻辑）；[禁止] 预览一套、执行另一套。
- 不可还原件 [必须] 附因；含不可还原件而人仍授权 → 报告逐条记「已确认丢失」。

## 五、与 discard / admit 的边界

| 情形 | 归属 | 判据 |
|---|---|---|
| 未合并且在途（人指名放弃） | **本 skill** | 台账 `承接:` 命中 + 分支未合并 + change 目录在 |
| 未合并但已成孤儿（无承接 / 无会话） | `aind-feature-discard`（甲档，候选来自报告） | 候选驱动，本 skill 不接单 |
| 已合并载体残留（分支 / worktree） | `aind-feature-discard` 乙档 / `aind-feature-admit` 主回收 | `merge-base --is-ancestor` 成立 |
| 已合并对象派生残留（ns / 镜像 tag） | `aind-feature-discard` 丙档（经入口 `recycle`） | 归属标注 × 分支台账 |
| 关联会话归档 | `aind-env-tidy` | 会话通道（`archive_session`） |
| 关联会话实删 | `aind-feature-discard` | 已归档 + 代码工作已入 git + 闲置 ≥ `idle_days` |

- 交叉情形 [必须] 停并报告，[禁止] 跨 skill 接单。

## 六、报告要求

- 落点：`dev-notes/analysis/<YYYYMMDD>-feature-abandon-<feat_dir>/report.md`（分析报告族命名 `<YYYYMMDD>-<动作>-<feat_dir>`）。
- [必须] 含：入口指纹 / 点名单与承接反查差集 / 逐对象丢件清单 / 授权记录 / 执行结果 / 未完成项 / 关联会话交接清单 / 承接行处置单 / 证据指针。
- 结构以 `../../_shared/references/report-contract.md` 为权威；本文件只写本 skill 的字段要求，不复述 envelope 规则。
- 运行末以显式路径提交并推送报告（[禁止] `git add -A`）。

## 七、停止纪律

1. 执行入口非 master → 停。
2. 点名单与承接反查不一致（多出 / 缺失）→ 停，展示差集。
3. 对象已合并进 master / 无法核身份 → 停并报原因（归 admit / discard）。
4. 单对象 git 拒绝 → 该对象停、继续其他对象，报告记因。
5. 人未授权 / 授权范围小于对象集 → 未授权对象保留，不猜。

## 默认值

- 报告目录：`dev-notes/analysis/<YYYYMMDD>-feature-abandon-<feat_dir>/`（skill 内置）。
- `dry_run` 默认关；远端删除恒单独确认。

**最后更新**：2026-12-06
**版本**：0.1
**相关文件**：`../SKILL.md`（调用面）、`../../_shared/references/lifecycle-object-contract.md`（对象 / 动作 / 阶段 owner 权威）、`../../_shared/references/reclaim-contract.md`（归属判据）、`../../_shared/references/report-contract.md`（报告 envelope）、`../../_shared/references/safety-redlines.md`（安全地板）
