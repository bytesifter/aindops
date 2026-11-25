# Design

## 上下文与约束

- 现状实现（`worktree_inventory.py`）：`fetch_target_branches` 一次 ssh 内取两个面板——`REFS_MARK`（`for-each-ref refs/heads`）与 `WT_MARK`（`git worktree list --porcelain`）；后者当前**只用于**建立 `branch → path` 映射（`_parse_worktree_branches`），detached 记录与非注册目录被丢弃。
- 契约：`inventory-contract.md` 要求每个面有 source 三态（`observed` / `unobserved:<reason>`），[禁止] 空集冒充；`lifecycle-object-contract.md` A 表已有 `target-worktree`（`identity_kind = path`，`identity_pattern = ~/.andops/worktrees/<project>/<branch>`）。
- 目标机 `~/.andops/worktrees/<project>/` 下除注册树外，历史上还存在非工作树目录（`dev-notes` / `feature`）。

## 决策

### D1 同一 ssh 轮次内新增解析，不增远端往返

`fetch_target_branches` 的 porcelain 面板扩展为 `_parse_worktree_records`，产出记录列表 `{path, branch|None, head, detached, locked, prunable}`：

- 有 `branch refs/heads/<b>` 行 → `detached=False`，`branch=<b>`；
- 无 `branch` 行 → `detached=True`，`branch=None`，`head` 取 `HEAD` 行（短 SHA）；
- `locked` / `prunable` 行原样带入（用于「不应删」归因）。

独立目录面：在同一脚本内加一段 `find ~/.andops/worktrees/<project> -maxdepth 1 -mindepth 1 -type d`（或以 `ls -1` 等价），与注册树路径集合做差集 → `unregistered_dirs`。差集在**本地**计算（树路径字符串对拍），保持单一 I/O。

### D2 数据面与投影

新增顶层字段：

- `target_worktrees`: `[{path, branch, detached, head_sha, locked, prunable, machine, dirty_files}]`，`dirty_files` 复用既有目标机脏件探测（若该轮未采，记 `null` 而非 0）；
- `target_worktree_summary`: `{attached, detached, unregistered, undecidable}`；
- `target_worktrees_source`: 与 `target_branches_source` 同值域（`observed` / `unobserved:<reason>`）。

variants：`target_worktrees` 支持 `--only` / `--item` 范围过滤（沿用既有 scope 契约）；`summary` 随 `target_worktrees` 走。

### D3 报告与 C 表投影

治理报告稳定小节「目标机游离工作树（detached / 非工作树目录）」逐对象列 path + head + dirty + `merged?`；C 表按 A 表 `target-worktree` 落行，`identity` = path，`blocked` 归因写 `detached` / `unregistered`。**候选 ≠ 授权**：本 change 只让对象可见，删除仍归 `and-env-tidy` 交办 / `and-feature-discard` 授权。

### D4 三态纪律

ssh 失败 / 项目命名空间缺失 → `unobserved:<reason>`，`target_worktrees = None`；不得以空数组表示「无对象」。

### D5 identity 口径裁决 = A（泛化占位符，不新增对象类型）

A 表现状：`target-worktree | identity_kind=path | identity_pattern=~/.andops/worktrees/<project>/<branch>`。detached 树的路径里没有 `<branch>` 段，现措辞装不下它。三选对比：

| 选项 | 内容 | 判定 |
|---|---|---|
| **A（采用）** | `identity_pattern` 改 `~/.andops/worktrees/<project>/<worktree-name>` | 对象语义不变、C 表可直接落行；`<worktree-name>` 覆盖分支名与 detached 目录名两形态 |
| B | 新增 `object_type = target-worktree-detached` | A/B/C 三表各加一行，与既有类型几乎无差别，放大维护面 |
| C | 不动 A 表，detached 只存在于盘点 JSON | 报告有对象而 C 表无类型，复制 F-70（stash 缺类型）的同款缺口 |

采用 A：A 表只改一个占位符措辞，`validation = validate-identity` 语义不变（仍校验 path 归属与存在性）。

## 风险与缓解

| 风险 | 缓解 |
|---|---|
| `find`/`ls` 在目标机差异（busybox） | 用 `ls -1`（最小的 POSIX 兼容面），失败记 `unobserved:ls-failed` 而非空集 |
| dirty 探测放大远端往返 | 复用当轮既有探测结果；未采记 `null` |
| 误把非工作树目录当可删对象 | 报告标 `unregistered`，删除需 `discard` 逐对象授权；本 change 不产出删除动作 |

## 上游引用

- `docs/architecture/lines/environment.md`、`docs/architecture/system-model.md`
- `skills/_shared/references/inventory-contract.md`（数据面 / 记因）
- `skills/_shared/references/lifecycle-object-contract.md` §二 A 表 `target-worktree`
- `norms/AGENTS-deploy.md` §八
