# Tasks

## 1. 本地镜像脚本

- [x] 1.1 新增 `skills/_shared/local_copy_sync.py`：镜像当前 worktree `skills/`（顶层 `and-*` + `_shared/`，SKIP `__pycache__`）到当前 worktree `.opencode/skills/`，单向全量、幂等、清除 only_dst；脚本内自举断言（源 = 脚本自身位置推导的 worktree `skills/`，[禁止] 跨 worktree 取源）；docstring 用 `[必须]/[禁止]` 表述（I4 扫描域内，不出现字面禁词）；验证：手跑一次镜像 13 文件、退出 0，copy-sync 随即转绿
- [x] 1.2 新增 `skills/_shared/tests/test_local_copy_sync.py`：镜像生成 / 幂等重跑 / only_dst 清除 / 自举断言拒绝外部源 / walk 口径与 `check_skill_copy_sync.walk` 一致（同一 tmp 树两 walk 集合相等）；验证：`pytest skills/_shared/tests/test_local_copy_sync.py` 4 passed

## 2. checker 修复句分场景

- [x] 2.1 `check_skill_copy_sync.py` docstring 修复路径改为分场景：feature 侧跑 `local_copy_sync.py`、master 侧跑 `and update`；判定逻辑零改动；验证：判定逻辑未动，checker 输出口径不变（1.1 后已实测 0 处不一致、退出 0）

## 3. 规范分场景条款

- [x] 3.1 `norms/AGENTS-skill.md` §五 分发副本条款改为分场景：master 侧 `and update` 再生 / feature 侧 `local_copy_sync.py` 本地镜像自举 / [禁止] 跨 worktree 取源 / `.opencode/commands/` 仍归 CLI；验证：条款符合模态表述规范
- [x] 3.2 同文件元数据 bump（版本 2.6 → 2.7、最后更新 2026-10-24）；验证：`python skills/_shared/tests/check_norms.py .` errors=0

## 4. qualify 接线（D4）

- [x] 4.1 `and-feature-qualify/references/verify-standards.md` §二末增前置同步步：适用判定（`git diff master --name-only` 命中 `skills/` 含未提交）→ 跑本地镜像并留痕；不适用记「不适用（本轮未改 skills/）」继续；版本 1.9 → 2.0；验证：文件含该步且 check_norms / I4 无命中
- [x] 4.2 `and-feature-qualify/SKILL.md` 义务列表增条件性义务一条（验证前本地镜像同步，指到 verify-standards §二）；version 0.4.5 → 0.5.0；验证：frontmatter version 为 0.5.0，I1 五面一致
- [x] 4.3 `openspec/specs/and-feature-qualify/spec.md` 对齐行 0.4.5 → 0.5.0（I5 自洽回写）；验证：`check_skill_contracts.py` 对齐 0 命中（I5 首个真实消费者实测通过）

## 5. 终检集成

- [x] 5.1 本 worktree 跑一次 `local_copy_sync.py`（顺带修复上一 change 的 10 文件发散）；验证：`check_skill_copy_sync.py` 0 处不一致
- [x] 5.2 全量收口校验：`check_norms.py` + `check_skill_contracts.py`（I1–I5）+ `pytest skills/_shared/tests` 全绿；验证：check_norms errors=0、契约守卫 0 处命中、pytest 124 passed

## Workflow follow-up

- 按项目流程走 feature worktree 固化与收口（and-feature-qualify），master 侧准入归 and-feature-admit。
- 归档后 master 侧 `and update` 再生副本并复跑五面终检。
