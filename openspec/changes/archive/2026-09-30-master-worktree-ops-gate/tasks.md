# Tasks

## 1. 规范条款（文档更新）

- [x] 1.1 扩展 `norms/AGENTS-openspec.md` §五为 worktree 分治：新增 `[禁止]` 在 master worktree 执行 `openspec new change` / `openspec propose` / `openspec apply-change`；新增 `[必须]` 新 change 生成与实施在 feature worktree 执行；保留既有归档规则（必须 master 归档、禁止 feature worktree 归档）。验证：读取 §五 文本含全部模态条款且归档规则未弱化，`openspec validate --change master-worktree-ops-gate` 通过（skip_specs 声明有效）。

## 2. 门禁脚本（TDD：测试先于实现）

- [x] 2.1 编写 `skills/_shared/tests/test_worktree_ops_gate.py`（pytest）：覆盖 master 分支拒绝、feature 分支放行、detached HEAD 放行、非 git 目录拒绝、输出 JSON 含 `allowed/branch/worktree_dir/reason` 字段。验证：`pytest skills/_shared/tests/test_worktree_ops_gate.py` 初始运行出现失败（红），断言逻辑成立。
- [x] 2.2 实现 `skills/_shared/worktree_ops_gate.py`（纯标准库，~60 行）：`--dir <目录>` → `{allowed, branch, worktree_dir, reason}`；`git -C` 显式锁定、路径归一化；`branch == master` 或非 git 仓库 → `allowed=false`，其余放行。验证：2.1 测试全部通过（绿）。
- [x] 2.3 双副本处理：验证运行时 `and-worktree-governance` 实际从 `skills/_shared/` 还是 `.opencode/skills/_shared/` 解析 `worktree_gate.py`；若两处均被加载则同步新增 gate 副本，两处内容 diff 一致；否则确认仅权威源。验证：两处 gate 文件 diff 为空或记录「仅权威源」结论于提交信息。

## 3. 命令模板接线（代码实现）

- [x] 3.1 `opsx-new.md` / `opsx-apply.md` / `opsx-propose.md` 各加 Step 0 门禁片段：执行 `python skills/_shared/worktree_ops_gate.py --dir <当前工作目录>`，`allowed=false` → 停下报告 `reason` 并提示切到 feature worktree，不执行后续步骤；`allowed=true` → 继续。验证：三文件均含 Step 0 且引用同一 gate 调用路径；在 master worktree 手动执行 gate 返回 `allowed=false` 并含可操作原因。

## 4. SKILL 模板接线（代码实现）

- [x] 4.1 `openspec-new-change` / `openspec-apply-change` / `openspec-propose` 的 SKILL.md 各加 Step 0 门禁片段（相对路径 `../_shared/worktree_ops_gate.py`，与治理 SKILL 模式一致）。验证：三文件均含 Step 0，且 gate 相对路径可解析到实际脚本。

## 5. 集成验证

- [x] 5.1 端到端判定：在 feature worktree（含本 change 的 cosmic-rocket）与 master worktree（`D:/code/andops`）分别执行 gate，确认 feature 放行、master 拒绝，拒绝信息含「feature worktree」指引。验证：两次执行输出符合预期。
- [x] 5.2 全量回归：运行 `pytest skills/_shared/tests/` 全部通过；`openspec validate --change master-worktree-ops-gate` 通过；归档前 `openspec/config.yaml` 的 `context` 目录结构描述与现状一致（无新增目录需更新）。
