---
name: and-worktree-cleanup
version: 0.1.0
description: "worktree 三模式（分析/清理/固化）的清理环节：依赖 and-worktree-analyze 前置盘点，对当前应用中「feature 分支已合并 master 且各时间维度独立超龄」的对象做确认后级联清理（worktree remove → branch -d → session delete，每写操作单独确认，branch -d 失败即停不用 -D，脏 worktree 先指引固化）。当用户要求清理过期/超龄的会话、worktree、feature 分支、查看残留清理、老化清理、垃圾回收（GC）时使用。反触发：分析/盘点（走 and-worktree-analyze）、提交/落分支/合并/推送（走 and-worktree-solidify）、worktree 创建（opencode 内置）、游离态与非 feature 分支删除不在本 skill 清理范围。"
metadata:
  requires:
    bins: [git, python]
---

# and-worktree-cleanup 清理（确认后级联）

本 skill 是 **worktree 三模式（分析 / 清理 / 固化）的清理环节**：依赖 `and-worktree-analyze` 前置盘点，对**当前应用**（当前会话 projectID）中「feature 分支已合并 master 且各时间维度独立超龄」的对象做**确认后级联清理**（worktree → 分支 → 会话）。**只处理当前应用**，不跨应用。

**本 skill 目录**：即本 `SKILL.md` 所在目录；共享模块在 `../_shared/`。

**默认值权威源**：`../_shared/references/`（inventory / classify / gate 契约；不活跃阈值默认 15 天可覆盖）。
**API 契约**：`../_shared/references/inventory-contract.md`（opencode 端点、CLI 回退）。

## 依赖 analyze 前置盘点（硬前置）

- 清理前 SHALL 先加载 `and-worktree-analyze` 完成当前应用全量盘点分类，基于其**对话上下文**中的分类结果选择清理目标。
- 调用者未先运行 analyze 时，本 skill **先执行盘点步骤**（复用 `../_shared/` 的 inventory → gate → classify 链，口径与 analyze 一致），SHALL NOT 在无盘点结果的情况下自行臆断候选。
- analyze 产物不落盘；本 skill 消费同会话内的上下文结果。

## 前置门禁与范围（硬边界）

- **门禁 G1（当前应用）**：只处理当前 projectID 内的会话、worktree 与分支；git 命令天然限定当前仓库。
- **门禁 G2（自保护）**：当前会话及其 worktree 从清理候选中**硬性排除**，即使满足全部条件。
- **范围限定**：只清理 **feature 分支已合并 master** 的三元组（worktree + 分支 + 会话）；游离态 worktree、无沙箱会话、非 feature 分支**不在清理范围**（仅 analyze 提示）。

## 执行步骤

### Step 0 前置盘点（依赖 analyze）

调用共享盘点 + 门禁 + 分类链（L1 直接执行命令）：

```bash
# 盘点 -> 门禁(排除当前会话) -> 分类
python <本skill目录>/../_shared/worktree_inventory.py --project <projectID> --json \
  | python <本skill目录>/../_shared/worktree_gate.py --stdin --session <当前会话ID> \
  | python <本skill目录>/../_shared/worktree_classify.py --stdin [--days <N>]
```

- 阈值默认 15 天；调用者可指定天数覆盖。
- 从分类结果取 `stale_cleanable`（超龄可清理）作为候选。

### Step 1 候选判定（各时间维度独立超龄 + 已合并）

对 `stale_cleanable` 中的每个 feature 分支，确认：

1. **feature 分支**：`refs/heads/feature/*`（分类模块已保证）。
2. **已合并 master**：`git merge-base --is-ancestor <分支> master`（exit 0 = 已合并）。未合并 → 不清理，仅提示。
3. **各时间维度独立超龄**：分支 `committerdate`、会话 `time.updated`、worktree `reflog` 各维度独立判定，任一超龄即该维度可清理；最终清理执行以用户确认为准，不要求三者同时超。

输出候选清单（含各维度时间与超龄状态），请求用户确认。

### Step 2 级联清理（每写操作单独确认）

按固定顺序清理每个确认的候选三元组：

```
D1 git worktree remove <目录>
D2 git branch -d <分支>
D3 opencode session delete <id>
```

- **每个写操作 SHALL 单独经用户确认**，确认只覆盖当次操作，SHALL NOT 连续执行未确认的写操作。
- **D1 前检查工作区**：`git status --porcelain` 干净才请求确认删除；**脏（有未提交改动）→ 停下**，指引调用者先运行 `and-worktree-solidify` 固化，或由用户明确决定丢弃后再继续；本 skill 不提交、不 `--force` 丢弃。
- **D2 失败即停**：`git branch -d` 因分支未完全合并失败时 → 停下报告原因，**不使用 `-D` 强制删除**，遗留 worktree/会话保持原状等待用户决策。
- **D3 放最后**：worktree/分支全部处理完才删会话；会话删除不可逆，确认时展示会话 id 与标题。

## 反触发

- 分析 / 盘点 / 分类 → `and-worktree-analyze`，不处理
- 提交 / 落分支 / 合并 / 推送（收尾固化）→ `and-worktree-solidify`，不处理
- worktree 创建（`git worktree add`）→ opencode 内置，不处理
- 游离态 worktree / 无沙箱会话 / 非 feature 分支的**删除** → 不在本 skill 清理范围（只进 analyze 报告）
- 普通 git 操作（改文件、rebase 等）不涉及老化清理 → 不触发本 skill

## 与 analyze / solidify 的协作边界

- 本 skill 只做清理，不做提交/合并/推送（那是 `and-worktree-solidify`）
- 清理前发现候选 worktree 脏 → 指引调用者先 `and-worktree-solidify` 收尾，或明确丢弃后再继续
- 三 skill 共享 `../_shared/` 的盘点 / 分类 / 门禁模块与契约文档

## 交互式确认纪律

- 每个写操作前**必须停下等待用户确认**，不得连续执行写操作
- 用户确认覆盖的只是当次写操作；新的写操作仍需单独确认
- 会话删除不可逆，确认时展示会话 id 与标题
- 清理目标必须来自 analyze 口径的候选清单，不臆断
