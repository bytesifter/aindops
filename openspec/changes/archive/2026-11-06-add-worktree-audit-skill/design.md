# Design

## Context

`skills/_shared/worktree_inventory.py` 已承担约八成采集面：项目锚点解析（projectID 经 `GET /api/project`）、会话清单（id / title / 目录 / 活跃时间 / category）、worktree 注册表与 git worktree 对账（含孤儿记录）、dirty 与 MERGE_HEAD 冲突检测、已合并判定、分支↔change 关联。契约见 `skills/_shared/references/inventory-contract.md`。

缺的正是价值层：领先提交主题、ahead/behind 计数、逐 worktree 的 change 任务完成度、对 master 归档的核销对照、价值分级与主要内容合成。判定依据见 proposal.md「Why」的四个陷阱；与 and-env-tidy 的边界论证见 proposal.md「What Changes」反触发条目。

## Goals / Non-Goals

**Goals:**

- 一次运行产出项目全部工作现场的价值盘点报告：会话标题、主要内容、价值档位（A/B/C/D）、建议下一步、证据指针；非价值现场进对账清单（E1-E4）。
- 机械层（采集 / 排除 / 核销）全部脚本化且确定性可复跑；推理层（分级 / 摘要）留 LLM 并附证据指针供人工覆核。
- 与 and-env-tidy 共享采集引擎，不重复造数据面。

**Non-Goals:**

- 不执行任何收敛动作（固化 / 回收 / 删除 / 合并）——只读，[禁止] 自动修。
- 不读会话消息正文（会话元数据走 API，见决策 D5）。
- 不判断 worktree 之外的目标机派生对象（集群 ns / 镜像 tag 归 and-env-tidy 对账）。
- 不做会话历史盘点（master 目录纯探讨会话仅作为 D 档候选纳入锚定现场，不展开历史回溯能力）。

## Decisions

- **D1 独立只读 skill，不并入 and-env-tidy**。理由：tidy 的盘点是收敛动作的状态面前菜（服务回收 / 固化），本 skill 是「跟进什么」的决策面（读者是人）；价值分级需逐现场 LLM 推理，塞入 tidy 会拖垮其「先落总览再快速处理」节奏。备选「扩展 tidy 总览节」被否：动作、读者、频率三者均不同，强行合并会放大 tidy 已有体量。
- **D2 命名 `and-worktree-audit`**。对象段 `worktree`（单词，锚定对象；master 亦是 worktree）；动作段 `audit` 对齐只读审计家族（and-norm-audit / and-implementation-audit / and-design-audit）。备选 `and-worktree-inventory`（偏采集、弱判定义）被否；`and-env-audit`（对象过泛，与 tidy 边界含混）被否。
- **D3 采集复用 `_shared/worktree_inventory.py` 并扩展字段**：新增领先提交主题（`git log master..branch --oneline`）、ahead/behind 计数（vs master 与 vs origin）、逐 worktree `openspec list --json` 的 change 任务完成度、master 归档核销对照数据。机械层全部脚本化（AGENTS-skill §四 三分）；扩展字段向后兼容（新增可选键），tidy 现有消费不受影响。
- **D4 master 归档核销算法（防滞后副本）**：对每个 worktree 的 in-progress / complete change，在 master 的 `openspec/changes/archive/` 按目录名匹配同名归档，并统计归档 tasks 勾选数；归档全勾 → worktree 侧「未完成」信号作废，改记滞后副本（E4 候选）。双判据（目录名 + 勾选数）任一存疑 → 入待人工确认区，[禁止] 臆断。
- **D5 主要内容三层信号合成，不读会话消息正文**：领先提交主题（主）+ change proposal 的 Why/What 摘要（主）+ 会话标题（仅参考）。理由：校准集证明标题常误导；提交主题与 proposal 是落盘事实；消息正文读取成本高且非必要。会话元数据一律走 opencode API（`GET /api/session`，沿 inventory-contract），[禁止] 直连 SQLite——API 是版本化契约面，db 是实现细节。
- **D6 锚定对象 = 全部 worktree（含 master 执行入口）+ 全部关联会话**。master 目录的会话无 worktree 支撑，其探讨型产出按 D 档候选纳入（用户裁决纳入 master）；注册表幽灵 / 无会话孤儿分别对账呈现。
- **D7 执行入口 = master worktree**，与 and-env-tidy 口径一致；全程只读（[禁止] 改任何现场状态）。备选「任意 worktree 可跑」被否：入口一致便于门禁与复盘。
- **D8 报告形态与落点**：对话内报告为主，落盘 `dev-notes/analysis/`（只读分析类落点，见 config context）；价值档位是**处置分类**而非严重度分级（对齐 and-norm-audit 纪律，[禁止] 引入严重度 / 优先级排序）。
- **D9 判定标准随包维护**：四档判据、E 清单判据、主要内容合成口径写入 `skills/and-worktree-audit/references/audit-standards.md`（skill 内部唯一权威；产物规则归属 = 作者集，单能力产物随包，见 AGENTS.md §六.8 Q1）。

## Risks / Trade-offs

- [并发收口会话在飞时，盘点结果即刻过期] → 报告头部记录盘点时刻与 master tip 指纹；消费前核对 tip 是否已移动。
- [L2 核销依赖归档命名约定 `archive/<date>-<name>/`] → 目录名匹配 + 归档 tasks 勾选统计双判据，失配入待人工确认区而非静默作废。
- [未提交内容甄别可能误判（真实工作 vs 滞后镜像）] → blob 级对照；存疑一律入 B 档 / 待人工确认区，宁误报不漏报。
- [opencode API 不可达] → 沿 inventory-contract 的 CLI 回退与 skip 语义（`session_source` / `project_id_source` 记因），[禁止] 假装会话面不存在。
- [LLM 分级波动] → 档位判据落 `references/audit-standards.md`，每条判定附证据指针；报告留人工覆核（替代守护，AGENTS-skill §四）。

## Migration Plan

纯新增能力，无存量迁移。分发：master 合入后经 `and update` 再生 `.opencode/` 副本；回滚：`and forget` 移除 skill（行为契约见 cli/README.md），`_shared` 扩展字段为可选键，旧消费方不受影响。

## Open Questions

- 只读审计报告是否承担 git 提交义务（and-env-tidy 的治理报告有显式提交纪律；audit 家族惯例待实现期核对 and-implementation-audit 后定，默认：落盘不提交）。
- 领先提交主题的归并粒度（逐条列出 vs AI 归并为 1-3 句）——实现期按现场规模定，不影响结构与任务分解。
