# 迭代需求：add-worktree-audit-skill

> 本迭代把「项目工作现场的价值盘点」从一次性手工探索沉淀为可复用的只读能力：新增 skill `and-worktree-audit`（全部 worktree 含 master 执行入口 + 全部关联会话；四档 A-D 价值分级 + E1-E4 非价值对账），并扩展共享采集引擎补齐价值层判定所需的机械面（领先提交主题 / ahead-behind / origin 对照 / 逐 worktree change 完成度 / master 归档核销 / 滞后镜像判定）。
> 本文件是**迭代层需求文档（权威）**；openspec change `add-worktree-audit-skill` 的 `proposal.md` / `design.md` 引用本文档（见 `norms/AGENTS-docs.md` §1.8「落地层引用迭代层文档而非替代」）。
> 最后更新：2026-11-06

## 一、概念对齐

- **价值盘点 ≠ 状态面快照**：`and-env-tidy` 的盘点是收敛动作的状态面前菜（服务回收 / 固化决策）；本能力是「接下来值得投入什么」的决策面——读者是人，动作只读，[禁止] 执行任何收敛 / 回收 / 废弃。
- **未完成 ≠ 无价值，未合并 ≠ 有价值**：手工盘点暴露四个机械判定防不住的陷阱（最有价值的现场 change 全完成但未合并；领先 3 提交的现场内容自述已被取代；worktree 内 change「未完成」可能是滞后副本——本地 0/23 对 master 归档 23/23；会话标题与现场实际内容不符）。价值判定 [必须] 先经 master 归档核销消解滞后副本假信号，再定档。
- **机械层 / 推理层分层**：采集、状态排除、归档核销、镜像判定全部脚本化（确定性可复跑）；价值分级与主要内容合成留 LLM（每条判定附证据指针，供人工覆核）。

## 二、需求清单

| 编号 | 需求 | 归属 | 优先级 | 判据摘要 |
|------|------|------|--------|----------|
| R-1 | 新增只读价值盘点 skill | `and-worktree-audit` | P0 | SKILL.md + references/ 齐备；执行入口 = master worktree（入口不符即停）；安全红线 = 只读不自动修；反触发边界（tidy / discard / qualify / admit）明写 |
| R-2 | 采集引擎价值层扩展 | `skills/_shared/worktree_inventory.py` | P0 | 新增 `ahead_behind` / `commit_subjects` / `origin_counterpart` / `worktree_change_tasks` 可选键；detached 以 head sha 充当 ref；既有消费（tidy / gate）零回归 |
| R-3 | master 归档核销与滞后镜像判定 | `skills/_shared/worktree_archive_reconcile.py`、`worktree_mirror_check.py` | P0 | 核销三态 + 镜像四态；双判据（归档目录名 + 勾选数）失配不臆断；存疑宁误报不漏报（E4 误判会传导为回收动作） |
| R-4 | 携带 changes 口径带来源抽层 | `skills/_shared/worktree_branch_changes.py` | P1 | 抽出 `change_statuses_with_source`（带来源标记），`change_statuses` 降为薄壳，行为不变 |
| R-5 | 报告口径与主要内容合成 | `and-worktree-audit` | P0 | 报告四块结构（一行结论 / 价值榜 / E 对账清单 / 待人工确认区）；主要内容三层信号合成；[禁止] 严重度 / 优先级排序；报告头部记盘点时刻与 master tip 指纹 |
| R-6 | 命令面与运行期镜像同步 | `.opencode/` | P1 | `.opencode/commands/and-worktree-audit.md` 存在；`.opencode/skills/` 副本与 `skills/` 全等（SHA256） |

## 三、需求详情

### R-1 新增只读价值盘点 skill（`and-worktree-audit`）

**需求**：新增 `skills/and-worktree-audit/`（`SKILL.md` + `references/audit-standards.md`），对项目全部工作现场做一次只读价值盘点：每现场输出「会话标题 | 主要内容 | 价值档位 | 建议下一步 | 证据指针」，非价值现场进 E1-E4 对账清单。价值四档：A 可直接推进（未合并 + change 全完成 + 阻塞已解除）/ B 实质未完成（核销后仍有任务缺口或实质未提交工作）/ C 待裁决（自述被取代 / 留档待裁决）/ D 探讨·决策残留（方案 / 规范探讨 / 裁决结论，未落为能力或正式决定）。

**判据**：SKILL.md 含 frontmatter（name / version / description 含反触发 / metadata.requires.bins）与必备章（执行入口 / 入参 / 安全红线 / 义务 / 停止纪律 / 标准驱动 / 反触发 / 共享模块协作边界）；行为标准唯一权威在 `references/audit-standards.md`，SKILL.md 不复述其正文；`check_skill_contracts.py` 零命中。

### R-2 采集引擎价值层扩展

**需求**：`worktree_inventory.py` 扩展价值层采集：领先提交主题、ahead/behind 计数（vs master 与 vs origin，origin 对照含推送差距）、逐 worktree 的 change 任务完成度。扩展字段为**可选键**（采集失败置 null / 省略），不破坏既有消费。

**判据**：`test_worktree_value_fields.py` 全绿（空区间 `[]` 与失败 `None` 区分、可选键装配、detached 以 head sha 充当 ref、真实仓库冒烟含 origin 推送差距）；既有 pytest 基线零回归（不新增「扩展字段必须存在」的破坏性断言）。

### R-3 master 归档核销与滞后镜像判定

**需求**：新增两个独立 CLI 判定模块。核销：对 worktree 内 change 在 master `openspec/changes/archive/` 按目录名匹配同名归档并统计勾选数，归档全勾 → 本地「未完成」信号作废、记滞后镜像（E4 候选）。镜像：dirty 现场与 master 做 blob 级对照，区分「滞后镜像（内容与 master 相同）」与「真实未提交工作」。

**判据**：`test_worktree_archive_reconcile.py`（三态 + 日期前缀剥除精确同名匹配 + 后缀撞名负例）与 `test_worktree_mirror_check.py`（四态 + rename 原路径跳过 + 存疑分支不判镜像）全绿；存疑分支必须有反向断言——[禁止] 存疑下判 mirror、[禁止] 静默作废。

### R-4 携带 changes 口径带来源抽层

**需求**：`worktree_branch_changes.py` 把「命名 ∪ diff ∪ 工作树未提交 / 未跟踪」口径抽为 `change_statuses_with_source`（每条 change 附来源标记），`change_statuses` 降为其薄壳；供盘点报告如实呈现 `changes_source` 记因。

**判据**：既有 `test_worktree_branch_changes.py` 与 `test_worktree_inventory.py` 关联用例零回归（薄壳行为不变）。

### R-5 报告口径与主要内容合成

**需求**：判定标准（四档判据 / E 清单判据 / 三层合成口径 / 报告口径 / 提交义务）随包写入 `references/audit-standards.md`（skill 内部唯一权威）。主要内容 = 领先提交主题 + change proposal Why/What（主）+ 会话标题（仅参考，标题常误导）；不读会话消息正文，会话元数据走 opencode API（[禁止] 直连 SQLite）。报告 [必须] 附证据指针，[禁止] 无证据定档。

**判据**：真实现场试运行产出报告四块结构齐备且含 master tip 指纹记因；判定与 2026-11-06 手工盘点基准一致（含滞后副本 `reconciled` 命中与零漏报红线）。

### R-6 命令面与运行期镜像同步

**需求**：命令面 `.opencode/commands/and-worktree-audit.md`（触发词 + skill 加载指令）随能力产出；`skills/` 与 `.opencode/skills/` 运行期副本经 `local_copy_sync.py` 保持全等（会话运行期加载的是副本）。

**判据**：命令文件存在且与 skill 对应；`check_skill_copy_sync.py` 退出 0；副本 SHA256 全等。

## 四、下游承接项

- **无**。本迭代纯本仓新增能力：skill 为分发型（默认随 CLI 分发，消费方经 `and update` 同步副本，属分发面而非契约义务）；`_shared` 扩展字段全部为可选键，无 BREAKING，无下游项目需自建 change。

## 五、迁移与回滚

- **本仓（andops）**：纯新增 + 可选键扩展，无存量迁移；回滚 = `git revert`，skill 移除走 `and forget`（行为契约见 `cli/README.md`）。
- **外仓（消费方）**：副本经 `and update` 再生；未同步由 `check_skill_copy_sync.py` 拦截（新旧契约混用）。

## 六、引用关系

- openspec change：`openspec/changes/add-worktree-audit-skill/`（proposal.md / design.md 引用本文档，不复述需求正文）。
- 迭代技术方案：`dev-notes/proposals/add-worktree-audit-skill/README.md`；测试计划：`dev-notes/test-plans/add-worktree-audit-skill/README.md`。
- 行为标准权威：`skills/and-worktree-audit/references/audit-standards.md`（随 skill 分发）。
