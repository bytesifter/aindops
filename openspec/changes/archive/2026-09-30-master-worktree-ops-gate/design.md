# Design

## Context

动机见 proposal.md（master worktree 被 new/propose/apply 污染，需与治理 G1 对称的反向门禁）。现有基础设施：

- 治理侧已有门禁模式：`skills/_shared/worktree_gate.py`（G1 master 执行入口，`git -C` 显式锁定、路径归一化、JSON 输出）。
- 既有判定口径：`git -C <dir> rev-parse --abbrev-ref HEAD == master`，主 worktree 恒 `[master]`，opencode 沙箱为 detached HEAD，feature worktree 为 `feature/*`。
- 接线面：`.opencode/commands/opsx-*.md`（AI 命令模板）+ `.opencode/skills/openspec-*.md`（skill 模板）。
- 双副本风险：`skills/_shared/` 与 `.opencode/skills/_shared/` 各有一份共享脚本。

## Goals / Non-Goals

**Goals:**
- master worktree 上执行 new/propose/apply 被确定性拦截（判定单一权威、可测）。
- 与治理「必须 master」形成对称分治：master = 治理/归档/稳定，feature = 生成与实施。
- 规范条款 + 命令/SKILL 接线 + 门禁脚本三层一致。

**Non-Goals:**
- 不拦截 `opsx-continue`（写 proposal/design/specs/tasks 产物，按用户决策不在本次范围）。
- 不拦截 `opsx-explore`（只读）/ `verify` / `sync`。
- 不追溯存量：master 上已存在的 change（`master-worktree-commit`）先完成归档，门禁只拦新操作。
- 不做 `.opencode/skills/_shared/` 存量迁移，仅确认加载源并保持新增 gate 一致。

## Decisions

### D1 判定口径：branch == master（与治理 G1 同源）

门禁判定「当前会话所在 worktree checkout 的分支是否为 master」。命令：`git -C <dir> rev-parse --abbrev-ref HEAD`；detached HEAD 返回 `HEAD`。

- 备选：区分主 worktree 与 linked worktree（`git rev-parse --git-dir` vs `--git-common-dir`）只禁主 worktree。
- 采纳理由：语义是「master 分支上禁止生成/实施」，linked worktree 若 checkout 到 master 分支同样应禁；且与治理 G1 判定完全一致，避免两套口径。主 worktree 恒 master，天然覆盖。

### D2 门禁脚本独立成模块，不扩展 worktree_gate.py

新增 `skills/_shared/worktree_ops_gate.py`（纯标准库，~60 行），不修改治理专用 gate：

- 输入：`--dir <目录>`（当前会话目录）
- 输出：`{allowed, branch, worktree_dir, reason}`（JSON，`ensure_ascii=False`）
- 判定：非 git 仓库 → `allowed=false`（无法判定，保守拒绝）；`branch == master` → `allowed=false` + 可操作原因；其余（feature/* / `HEAD` / 其他分支）→ `allowed=true`
- 复用既有模式：`git -C` 显式锁定、路径归一化（`\` → `/`）

- 备选：给 `worktree_gate.py` 加 `--mode ops` 复用一套脚本。
- 否决理由：worktree_gate 面向治理盘点 JSON（session/排除集/change 门控），输入输出契约完全不同；耦合会污染治理逻辑。独立模块保持单一职责，与 classify/inventory 平级。

### D3 接线面：3 命令 + 3 SKILL 双层 Step 0

统一门禁片段（Step 0），六个文件各插一段，命中即停：

```
Step 0（worktree 门禁）:
  python <shared>/worktree_ops_gate.py --dir <当前工作目录> --json
  若 allowed=false → 停下报告 gate.reason（提示切到 feature worktree），不执行后续任何步骤
  若 allowed=true  → 继续
```

- 命令模板（opsx-new/apply/propose）是 AI 主入口；SKILL（openspec-new-change/apply-change/propose）是底层 skill。双层接线保证无论从命令还是直接调 skill 均被拦。
- `<shared>` 解析：命令模板引用 `skills/_shared`，SKILL 用相对路径（与治理 SKILL 的 `../_shared/` 模式一致）。

### D4 判定目录 = 当前工作目录

opencode 会话 cwd 即所在 worktree 根，`--dir` 传会话工作目录即可。gate 内部对非仓库目录返回拒绝（防御）。

### D5 双副本：以 `skills/_shared/` 为权威源，副本运行时验证

`skills/_shared/` 经全局 config（`"skills": ["D:/code/andops/skills"]`）注册且含 `__pycache__`（实际执行过），定为权威源，gate 必落此处。`.opencode/skills/_shared/` 是否被运行时加载需实现期验证：

- 若 and-worktree-governance 实际从该副本解析 `worktree_gate.py` → 同步新增 gate 副本，两处保持一致，并记录在 tasks；
- 否则仅权威源一处。

## Risks / Trade-offs

- **命令模板是 AI 提示层，AI 可能跳过 Step 0** → 缓解：规范 `[必须]` 条款 + gate 确定性输出；与治理门禁同强度（AI 自觉 + 提示），接受为软拦上限；不引入插件级硬拦（成本不匹配）。
- **linked worktree 误伤（checkout 到 master 的分支被禁）** → 符合语义（master 分支不做 ops），不视为缺陷。
- **双副本漂移** → 缓解：D5 验证任务 + 两处同步。
- **存量 master change 卡死** → 缓解：Phase 0 已归档 `master-worktree-commit`；`session-governance-scope` 完成未归档，仅收尾残留不阻塞（skip_specs 不依赖其归档）；门禁不追溯。
- **非 git 目录拒绝** → 保守拒绝，命令模板在会话内运行必为 git 仓库，实际不触发。

## Migration Plan

1. **Phase 0（master 上）**：已完成——`master-worktree-commit` 完成并归档（c76bcbb 收口，含 delta 合入主 spec 与规范/脚本同步）；`session-governance-scope` 完成未归档，待后续归档收尾（不阻塞本 change）。
2. **Phase 1（本 feature worktree）**：实现本 change——规范条款 → 门禁脚本 → 命令/SKILL 接线 → 单测 → 验证双副本。
3. **Phase 2（master 上）**：合并 feature→master → 归档本 change → 门禁生效。此后 new/propose/apply 必须在 feature worktree 执行。
4. **回滚**：规范条款还原文本即可；脚本与模板改动可单独 revert；门禁未生效期间无行为差异。
