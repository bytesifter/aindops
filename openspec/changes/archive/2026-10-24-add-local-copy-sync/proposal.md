# Proposal：add-local-copy-sync

## Why

`check_skill_copy_sync.py` 守护的不变量（运行期副本 = 源）在 feature worktree 内**没有可用的修复动作**：checker 给出的修复「在仓库根跑 `and update`」在 feature 侧被禁止（正源是主工作树，归档先例明令禁止），而副本不同步意味着 qualify 在 feature worktree 里验证的是**旧契约**——「测试的 skill ≠ 本轮改的 skill」。同一道题历史上已出现四种处置（手抄 / 预期红留痕 / 推给后续迭代 / 置之不理），全靠人临场裁决：修复动作必须在检查发生的层可用，这一体系自身哲学在此处失效。

## What Changes

- **新增共享脚本** `skills/_shared/local_copy_sync.py`：feature worktree 内**本地镜像**——源 = 当前 worktree `skills/`（`and-*` + `_shared/`，口径与 copy-sync 一致），目标 = 当前 worktree `.opencode/skills/`；纯 worktree 内拷贝，幂等，[禁止] 跨 worktree 取源。
- **checker 修复句分场景**：`check_skill_copy_sync.py` docstring 修复路径改为——feature 侧跑本地镜像脚本；master 侧跑 `and update` 再生。
- **规范增补**（`norms/AGENTS-skill.md` §五）：副本同步分场景条款——feature 侧会话以本地镜像自举、master 侧经 `and update` 再生、[禁止] 跨 worktree 取源；元数据更新。
- **qualify 接线（D4）**：SKILL.md 增条件性义务、`references/verify-standards.md` 验证闭环前置增「本地镜像同步」步（本轮改动触及 `skills/` 才适用，git diff master 判定）——使验证的 skill = 本轮改的 skill；skill 版本 bump（SKILL.md 0.4.5 → 0.5.0，verify-standards 1.9 → 2.0）。
- **I5 自洽回写**：`and-feature-qualify` spec 对齐行 0.4.5 → 0.5.0（本 change 自身消费上一 change 建立的版本对齐守卫）。
- 不变更：`and update` / andops-cli 行为契约（本地镜像不是 CLI 动词）、copy-sync 的判定逻辑（只改修复句）、纯指针式 spec。

## Capabilities

### New Capabilities

（无——共享脚本与规范文本变更，不新增行为契约。）

### Modified Capabilities

（无——qualify 的行为正文变更只维护在其内部 `references/`（其 spec 自声明「行为正文变更不同步 spec」）；CLI 契约不动。本 change 走 `skip_specs: true`。）

## Impact

- **代码**：`skills/_shared/local_copy_sync.py`（新增）+ 单测；`skills/_shared/tests/check_skill_copy_sync.py`（docstring 修复句）。
- **规范**：`norms/AGENTS-skill.md` §五（分场景条款，版本 2.6 → 2.7）。
- **skill**：`and-feature-qualify` SKILL.md（条件性义务 + version bump）、`references/verify-standards.md`（同步步 + 版本 bump）、`openspec/specs/and-feature-qualify/spec.md` 对齐行。
- **连带收益**：本 change 实施时跑一次本地镜像，顺带修复 `add-modality-guard-and-spec-version-sync` 遗留的 10 文件副本发散。
- **风险**：两套同步机制并存（本地镜像 / `and update`）若场景边界写不清会互相踩——由 §五 分场景条款 + 脚本内 worktree 自举断言（[禁止] 跨 worktree 取源）双保险。
