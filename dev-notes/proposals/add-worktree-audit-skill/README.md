# 迭代技术方案：add-worktree-audit-skill（决策摘要）

迭代 `add-worktree-audit-skill` 的技术方案总览。完整推演见落地层 `openspec/changes/add-worktree-audit-skill/design.md`（D1 至 D9），本文件为迭代层权威摘要；两层冲突时以迭代层为准。

## 决策摘要

| 决策 | 内容 | 关联需求 |
|------|------|---------|
| D1 独立只读 skill，不并入 and-env-tidy | 动作（「跟进什么」决策面）、读者（人）、频率均与 tidy 的状态面前菜不同；价值分级需逐现场 LLM 推理，塞入 tidy 会拖垮其「先落总览再快速处理」节奏；备选「扩展 tidy 总览节」被否 | R-1 |
| D2 命名 `and-worktree-audit` | 对象段 `worktree`（单词，master 亦是 worktree）；动作段 `audit` 对齐只读审计家族（and-norm-audit / and-design-audit / and-implementation-audit）；备选 `and-worktree-inventory`（偏采集、弱判定义）与 `and-env-audit`（对象过泛，与 tidy 边界含混）被否 | R-1 |
| D3 采集复用 `_shared/worktree_inventory.py` 并扩展字段 | 新增领先提交主题 / ahead-behind（vs master 与 vs origin）/ 逐 worktree change 任务完成度；扩展字段为可选键，向后兼容；机械层全部脚本化（AGENTS-skill §四 三分） | R-2 |
| D4 master 归档核销算法（防滞后副本） | 对每个 worktree 的 change 在 master `openspec/changes/archive/` 按目录名匹配 + 归档勾选数统计**双判据**；归档全勾 → 本地「未完成」信号作废记 E4 候选；任一存疑入待人工确认区，[禁止] 臆断。核销与镜像判定落独立模块 `worktree_archive_reconcile.py` / `worktree_mirror_check.py`（机械结论 AI 不覆盖）；`worktree_branch_changes.py` 抽 `change_statuses_with_source` 带来源标记（R-4） | R-3 / R-4 |
| D5 主要内容三层信号合成，不读会话正文 | 领先提交主题 + change proposal Why/What 为主，会话标题仅参考；会话元数据走 opencode API（`GET /api/session`，沿 inventory-contract），[禁止] 直连 SQLite——API 是版本化契约面，db 是实现细节 | R-5 |
| D6 锚定对象 = 全部 worktree（含 master）+ 全部关联会话 | master 目录纯探讨会话按 D 档候选纳入；注册表幽灵 / 无会话孤儿分别对账呈现 | R-1 / R-5 |
| D7 执行入口 = master worktree | 与 and-env-tidy 口径一致，便于门禁与复盘；备选「任意 worktree 可跑」被否；全程只读（[禁止] 改任何现场状态） | R-1 |
| D8 报告形态与落点 | 对话内报告为主，落盘 `dev-notes/analysis/`（只读分析类落点）；价值档位是**处置分类**而非严重度分级（对齐 and-norm-audit 纪律，[禁止] 严重度 / 优先级排序） | R-5 |
| D9 判定标准随包维护 | 四档判据 / E 清单 / 三层合成 / 报告口径 / 提交义务写入 `references/audit-standards.md`（skill 内部唯一权威；产物规则归属依作者集判定，见 AGENTS.md §六.8 Q1） | R-1 / R-5 |

## 实施约束

- **只读红线**：对被盘对象 [禁止] commit / merge / 删对象 / 切换 worktree / 写目标机 / 修改任何现场状态；skill 自身报告的落盘与提交是产物必达（audit-standards §八），不属现场状态变更。
- **取数契约**：会话与 worktree 元数据经 `_shared/worktree_inventory.py` 的 opencode API 契约（失败按 CLI 回退记因 `session_source` / `project_id_source`）；git 全部 `git -C <目录>` 显式锁定。
- **向后兼容**：扩展字段全部为可选键，tidy / gate / classify 既有消费零回归（既有用例锁定，R-2 / R-4）。
- **副本自举**：命令面 `.opencode/commands/and-worktree-audit.md` 随能力产出；feature worktree 侧运行期副本经 `local_copy_sync.py` 镜像（R-6）。
