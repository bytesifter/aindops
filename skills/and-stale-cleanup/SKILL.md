---
name: and-stale-cleanup
version: 0.1.0
description: "老化清理 skill：双模式——模式 1 分析（默认，只读：盘点当前应用内满足「feature 分支、已合并 master、会话/分支/worktree 三种时间维度同时超阈值」的候选三元组并输出附注），模式 2 清理（交互式：经确认后级联删除 worktree → 分支 → 会话），防止 opencode 会话残留堆积。仅在 master worktree 的会话中执行清理。当用户要求清理过期会话/worktree/分支、查看残留、老化清理、垃圾回收（GC）时使用。反触发：提交/落分支/合并/推送（走 and-worktree-manage）、worktree 创建（opencode 内置）、游离态与非 feature 分支清理不在本 skill 默认范围。"
metadata:
  requires:
    bins: [git]
---

# and-stale-cleanup 老化清理

本 skill 对**当前应用**（当前会话所属 projectID 项目）做老化清理：双模式——模式 1 分析（默认，只读）；模式 2 清理（交互式，确认后级联删除）。**只处理当前应用**，不跨应用；**只在 master 分支的会话中执行清理**。

**本 skill 目录**：即本 `SKILL.md` 所在目录；`references/` 在此目录下。

**默认值权威源**：`references/defaults.md`（不活跃阈值默认值等可迭代配置）。
**API 契约权威源**：`references/api-contract.md`（opencode 端点、实测说明与 CLI 回退）。

## 前置门禁与范围（硬边界）

- **门禁 G1（清理模式强制）**：当前会话工作目录必须 checkout 在 master 分支（`git symbolic-ref --short HEAD` 解析为 `master`）。不满足时**拒绝清理模式**，说明「需在 master worktree 的会话中执行」。
  - 分析模式：门禁不通过时**仅允许只读分析**，不执行任何删除。
- **门禁 G2（当前应用）**：只处理当前会话 projectID 内的会话与 worktree。数据源一律以当前 projectID 过滤：
  - worktree 清单：`opencode api GET "/api/worktree?projectID=<当前>"`
  - 会话清单：`opencode api GET "/api/session?project=<当前>"`
  - git 命令天然限定当前仓库（`git worktree list` 只列当前仓库 worktree）
- **门禁 G3（自保护）**：当前会话（调用会话 ID）及其 worktree 从候选**硬性排除**，即使满足全部条件。

## 模式选择

- **默认模式 1 分析**：调用者未指定模式时，执行只读分析
- **模式 2 清理**：调用者显式要求清理时执行（如"清理过期会话"、"清理残留"）

---

## 模式 1：分析（默认，只读）

> 本模式 SHALL NOT 删除或修改任何对象。

### Step 1.1 门禁检查

执行 G1/G2/G3 检查（见上）；门禁结果记入报告头部，不阻断分析。

### Step 1.2 盘点（读当前应用 inventory）

1. **worktree 清单**：`opencode api GET "/api/worktree?projectID=<当前>"` → `[{directory, strategy}]`
2. **会话清单**：`opencode api GET "/api/session?project=<当前>"` → 每项含 `id`、`title`、`time.updated`、`location.directory`
3. **feature 分支清单**：`git for-each-ref --format='%(refname:short)' refs/heads/feature/*`
4. **worktree↔分支归属**：`git worktree list --porcelain`（`branch refs/heads/...` 与 detached 标记）

### Step 1.3 候选判定（全部同时满足才候选）

对每个 **feature 分支**（锚点）执行：

| 条件 | 判定 | 数据源 |
|------|------|--------|
| C1 已合并 | `git merge-base --is-ancestor <分支HEAD> master`（退出码 0） | git |
| C2 会话不活跃 | 关联会话 `time.updated` 距今 > 阈值 | API |
| C3 分支不活跃 | 分支 `committerdate` 距今 > 阈值 | `git for-each-ref --format='%(committerdate:iso)'` |
| C4 worktree 不活跃 | worktree `reflog` 最后时间距今 > 阈值 | `git -C <worktree目录> reflog -1 --format=%cd` |

- **阈值**：默认 15 天（见 `references/defaults.md`）；调用者可指定天数覆盖（如"清理 30 天前的"）。
- **关联关系**：分支 → `git worktree list` 找 check out 它的 worktree → worktree 目录精确匹配会话 `location.directory` 找到关联会话。**路径比较前统一归一化**（Windows 下 git porcelain 输出 `/`、session API 输出 `\`，比较前归一为同一分隔符）。
- **三种时间维度同时满足**：C2/C3/C4 任一不满足即排除，并在报告标注未满足维度。
- **游离态 worktree**（无 feature 分支归属）默认**不在清理候选**，仅列入附注。

### Step 1.4 附注输出（三类）

- **无沙箱会话**：`location.directory` 不在 opencode worktree 根（`~/.local/share/opencode/worktree/`）下的会话 → 只报告，不清理
- **游离态残留**：detached HEAD 的 worktree → 只报告，不清理
- **非 feature 分支**：非 `feature/*` 前缀的本地分支 → 只报告，不清理

### Step 1.5 输出契约

```
+-- and-stale-cleanup 分析报告 (只读) ----------------+
| 门禁: G1 <master|非master(仅分析)> / G2 <projectID> / G3 <当前会话已排除> |
| 阈值: <N> 天                                          |
+----------------------------------------------------+
| 候选三元组 (feature 分支 + worktree + 会话):           |
|   * feature/<名称> : 分支=<日期> 会话=<日期> worktree=<日期> 已合并=是 |
|     -> worktree <目录> / session <id>                 |
|   * (无候选时: "无候选")                              |
+----------------------------------------------------+
| 附注 (不清理, 仅供参考):                              |
|   - 无沙箱会话: <id> <title> @ <directory>            |
|   - 游离态残留: <directory>                           |
|   - 非 feature 分支: <branch>                         |
+----------------------------------------------------+
```

输出可供模式 2 直接消费（候选三元组的 worktree 目录、分支名、会话 id）。

---

## 模式 2：清理（交互式，确认后级联）

> 本模式按顺序执行完整级联链：**D1 worktree remove → D2 branch -d → D3 session delete**。每个写操作**必须单独经用户确认**，未确认不执行；确认只覆盖当次操作。

### Step 2.0 前置检查（强制）

1. **门禁 G1**：非 master 分支会话 → **拒绝**，停止
2. **必须已有分析报告**：先展示 Step 1.5 的候选清单，用户基于清单决定清理哪些项
3. **候选项展开**：调用者可指定清理全部候选，或挑选指定候选

### Step 2.1 删除 worktree（D1）

对每个候选的 worktree 目录：
1. 检查工作区状态 `git status --porcelain`：
   - **干净** → 展示删除操作请求确认，确认后 `git worktree remove <目录>`
   - **脏（有未提交改动）** → 停下，指引用户先 `and-worktree-manage` 收尾，或明确告知丢弃方案后再继续；**本 skill 不执行提交、不 `--force` 丢弃**
2. 报告删除结果

### Step 2.2 删除分支（D2）

- worktree 删除后，对原 worktree check out 的 feature 分支：展示分支名请求确认，确认后 `git branch -d <分支>`
- **失败停止**：`git branch -d` 因分支未完全合并失败时 → **停下**报告原因，**不使用 `-D` 强制删除**，遗留 worktree/会话保持原状，等待用户决策
- 无分支（调用者显式纳入的游离态 worktree）→ 跳过本步

### Step 2.3 删除会话（D3）

- 展示会话 id 与 title 请求确认（不可逆），确认后 `opencode session delete <id>`（或 `opencode api DELETE /api/session/{sessionID}`）
- 会话删除**放最后**：worktree/分支全部处理完才删

## 反触发

- 提交/落分支/合并/推送（收尾闭环）→ `and-worktree-manage`，不处理
- worktree 创建（`git worktree add`）→ opencode 内置，不处理
- 游离态 worktree、非 feature 分支、无沙箱会话的**删除** → 默认不在本 skill 清理范围（只进分析报告）
- 普通 git 操作（改文件、rebase 等）不涉及老化清理 → 不触发本 skill
- 跨应用清理（其他 projectID 的会话/worktree）→ 不在本 skill，不处理

## 与 and-worktree-manage 的协作边界

- 清理前发现候选 worktree **脏**（有未提交改动）时，本 skill **不做提交**：指引用户先运行 `and-worktree-manage` 收尾（提交→落分支→合并→推送），或由用户明确决定丢弃后再继续清理
- 本 skill 不做收尾链（提交/合并/推送）；`and-worktree-manage` 不做跨 worktree 批量与删除
- 两个 skill 职责互补、反触发不重叠

## 交互式确认纪律

- 每个写操作前**必须停下等待用户确认**，不得连续执行写操作
- 用户确认覆盖的只是当次写操作；新的写操作仍需单独确认
- 会话删除不可逆，确认时展示会话 id 与标题
- 分析模式（模式 1）为只读，无需确认可直接执行
