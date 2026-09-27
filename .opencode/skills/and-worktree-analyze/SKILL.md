---
name: and-worktree-analyze
version: 0.1.0
description: "worktree 三模式（分析/清理/固化）的统一前置盘点入口：只读盘点当前应用（当前 projectID）的全部 worktree、会话与 feature 分支，按五类分组分类展示（活跃可固化 / 超龄可清理 / 游离态 / 无沙箱 / 非 feature 分支），产物只进对话上下文、不落盘，供清理（and-worktree-cleanup）与固化（and-worktree-solidify）在统一口径下消费。当用户要求分析/查看/盘点当前应用的 worktree、会话或分支状态、或想先看清残留再决定清理/固化时使用。反触发：清理/删除（走 and-worktree-cleanup）、提交/落分支/合并/推送（走 and-worktree-solidify）、worktree 创建（opencode 内置）。"
metadata:
  requires:
    bins: [git, python]
---

# and-worktree-analyze 分析（只读盘点 + 分类展示）

本 skill 是 **worktree 三模式（分析 / 清理 / 固化）的统一前置盘点入口**：只读盘点**当前应用**（当前会话所属 projectID 项目）的全部 worktree、会话与 feature 分支，按分类口径展示状态，产物经对话上下文传递，**不落盘**。

**本 skill 目录**：即本 `SKILL.md` 所在目录；共享模块在 `../_shared/`。

**共享逻辑权威源**：`../_shared/references/`（inventory / classify / gate 三个契约文档，均只读）。

## 硬边界

- **只读**：本 skill SHALL NOT 删除、修改、创建任何对象（会话 / worktree / 分支 / 文件）。
- **当前应用限定**：只处理当前会话 projectID 内的会话与 worktree；git 命令天然限定当前仓库。
- **产物不落盘**：盘点分类结果只输出到对话上下文，SHALL NOT 写入任何中间文件或临时 JSON。
- **自保护**：调用会话及其 worktree 从「可清理 / 可固化」候选中硬性排除（仅展示，不操作）。

## 执行步骤

### Step 1 确定 projectID

从当前会话上下文获取 projectID（调用会话所属项目）。可通过 `opencode api GET "/api/session/<当前会话ID>"` 的 `projectID` 字段确认。

### Step 2 盘点（调用共享模块）

运行共享盘点模块（L1 直接执行命令）：

```bash
python <本skill目录>/../_shared/worktree_inventory.py --project <projectID> --json
```

- 输出含：会话清单（含 location.directory、time.updated）、已保存 worktree 清单（含 strategy）、git worktree 清单（含 branch/detached）、feature 分支清单（含 committerdate）、目录→分支→会话映射。
- 路径已归一化为正斜杠；API 失败自动回退 CLI 并标记 `session_source`。

### Step 3 门禁过滤（调用共享模块）

将盘点结果经管道送入门禁模块，自保护排除当前会话及其 worktree：

```bash
python <本skill目录>/../_shared/worktree_inventory.py --project <projectID> --json \
  | python <本skill目录>/../_shared/worktree_gate.py --stdin --session <当前会话ID>
```

- 门禁模块输出「过滤后的盘点结构 + gate 元数据」，可作为分类模块输入。

### Step 4 分类展示（调用共享模块）

将门禁过滤后的结果送入分类模块：

```bash
python <本skill目录>/../_shared/worktree_gate.py --inventory <gated.json> --session <当前会话ID> \
  | python <本skill目录>/../_shared/worktree_classify.py --stdin [--days <N>]
```

或从门禁输出文件读取：

```bash
python <本skill目录>/../_shared/worktree_classify.py --inventory <gated.json> [--days <N>]
```

- 阈值默认 15 天；调用者可指定 `--days N` 覆盖。
- 输出五类分组（见下）。

### Step 5 输出分类报告（对话上下文）

将分类结果按以下契约呈现给用户（**仅对话上下文，不落盘**）：

```
+-- and-worktree-analyze 分析报告 (只读) --------------+
| 应用: <projectID>  阈值: <N> 天                      |
| 活跃可固化 (有沙箱未超龄):                           |
|   * session <id> @ <dir>  [会话超龄=是/否]           |
| 超龄可清理 (feature 分支):                           |
|   * feature/<名称> 已合并=是/否                       |
|     分支超龄=是/否 会话超龄=是/否 worktree超龄=是/否  |
|     -> worktree <dir> / session <id>                 |
| 游离态 (detached):                                  |
|   * <dir>                                            |
| 无沙箱 (location 不在 worktree 根下):                |
|   * session <id> @ <dir>                             |
| 非 feature 分支:                                     |
|   * <branch>                                         |
+----------------------------------------------------+
```

- 分类结果留在对话上下文，供调用者随后选择进入 `and-worktree-cleanup` 或 `and-worktree-solidify`。
- 若后续调用清理/固化 skill，二者会先加载本 skill 口径的盘点结果；未运行本 skill 时二者内部会先执行盘点（口径一致）。

## 反触发

- 清理 / 级联删除 → `and-worktree-cleanup`，不处理
- 提交 / 落分支 / 合并 / 推送（收尾固化）→ `and-worktree-solidify`，不处理
- worktree 创建（`git worktree add`）→ opencode 内置，不处理
- 普通 git 操作（改文件、rebase 等）不涉及 worktree 盘点 → 不触发本 skill

## 与 cleanup / solidify 的协作边界

- 本 skill 只做只读盘点分类，不执行任何写操作
- `and-worktree-cleanup` / `and-worktree-solidify` 依赖本 skill 口径；产物不落盘，靠同会话对话上下文传递
- 三 skill 共享 `../_shared/` 的盘点 / 分类 / 门禁模块与契约文档
