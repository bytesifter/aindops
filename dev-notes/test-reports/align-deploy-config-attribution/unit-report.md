# 单元测试报告 align-deploy-config-attribution

- 时间：2026-10-17
- 应用：andops
- 分支：游离 HEAD（opencode 沙箱 worktree，未具名分支）
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：57
- 通过：57
- 失败：0
- 覆盖率：未测量
- 结论：pass

## 明细

| 目录 | 用例数 | 结果 | 备注 |
|------|--------|------|------|
| skills/_shared/tests | 57 | pass | 共享引擎（worktree_* / readiness_m0 / check_norms ×2） |
| 合计 | 57 | pass | 约 22.6s |

## 契约与规范一致性校验脚本（确定性）

| 脚本 | 结果 |
|------|------|
| check_norms.py | 通过（errors=0 warnings=0，9 类判定全绿） |
| check_no_loose_defaults.py | 通过（默认常量散落 0 处命中，扫 34 文件） |
| check_no_action_verbs.py | 通过（共享契约动作动词 0 处命中） |
| check_declaration_keys.py | 通过（声明面空头键 0 缺失） |
| check_base_definition.py | 通过（基础定义不变量 0 处违规） |
| check_skill_copy_sync.py | 通过（0 处不一致；A6 已同步镜像） |

## 规范正文判据推演（本变更为规范内容变更，核心验证在此）

### 任务 1.3 —— `namespace` 走新判据

- 输入：`deploy/project.yaml` 首键 `namespace`（env 无关、项目级、非密；入口与 skill 双方读）。
- 走判据：**第一刀 env 相关性** → `env 无关` → 落 `deploy/project.yaml`（§九 第一刀）。
- 结论：落点唯一，与 §10.1 一致。✓

### 任务 3.3 —— 示例与判别线同时成立

| 样本 | 消费者所在机 | 判别线判定 | 结果 |
|------|--------------|-----------|------|
| `POSIX_SHELL`（`.opencode/exec-env.local.env`） | 执行机 | 落在「消费者为执行机」的面 | 合法个人项 ✓ |
| `<machine>.local.env` 的 per-person 覆盖 | 执行机 | 同上 | 合法个人项 ✓ |
| `NS_PREFIX`（原示例，已移出） | 目标机（入口合成 `ns`） | 借目标机文件面交付个人值 | **非法** ✓ |

### 任务 6.4 —— 判据覆盖缺口闭合（四类各举一键）

| 类别 | 样本键 | 落点 | 唯一？ |
|------|--------|------|--------|
| env 无关的项目级常量 | `deploy/project.yaml` 的 `namespace` | `deploy/project.yaml` | ✓ |
| 仅应用入口消费 | `deploy/envs/<env>.env` 的载体 / app 键 | `deploy/envs/<env>.env` | ✓ |
| 仅机器域 skill 消费 | `.opencode/machines/<machine>.env` 的 `HOST` | `.opencode/machines/<machine>.env` | ✓ |
| 双方都出现 | 同键名两侧各自定义 | 两侧各自文件（禁跨面一致性校验） | ✓ |
| 密钥（修饰） | `PG_PASSWORD` | 随所在面进 `*.secrets.env.age` | ✓ |
| 个人项（修饰） | `POSIX_SHELL` | `*.local.env`（且消费者为执行机） | ✓ |

### 任务 2.2 —— §十 无第二处声明面归属

- 复核：§十 内唯一带「归属」字样的规则是**镜像本地化**的机器半 / 应用半分工，属**镜像供给职责**，非**配置声明面归属**。
- 结论：声明面归属仅存于 §九 → 无重复权威。✓

## change 完整性前置门禁

- 判定：`worktree_merge_check.py --dir . --change align-deploy-config-attribution --completeness-only` → `total 15 / done 15 / incomplete 0` → **complete**，无需人判。

## A6 既有副本漂移修正（任务 7.1–7.5）

### 7.1 6 处差异的语义判定（逐处）

| # | 文件 | 镜像独有行 | 判定 | 依据 |
|---|------|-----------|------|------|
| 1 | `_shared/worktree_branch_changes.py` | 16 | **过时残留** | 镜像侧 `undecidable` 命中 **0**、`verdict` 2；源码侧 9 / 15。镜像为二源旧口径（`命名 ∪ diff`）且输出 `[{change,status}]`，无三态模型 |
| 2 | `_shared/worktree_merge_check.py` | 2 | **过时残留** | 独有行仅为旧 help 文本与 `task_completeness(...)` 的打印；源码侧同功能位齐备（`task_completeness` 10 命中、`completeness-only` 1 命中） |
| 3 | `_shared/tests/test_worktree_branch_changes.py` | 21 | **过时残留** | 镜像测试断言的是旧 `collect` 返回 `[{change,status}]`；源码测试断言三态 |
| 4 | `_shared/tests/test_worktree_merge_check.py` | 0 | **纯过时**（严格子集） | 无镜像独有行 |
| 5 | `and-feature-qualify/SKILL.md` | 1 | **过时残留** | 独有行为旧门禁句（「分支携带 change 的完成度已判」），源码为含口径与三态的完整句 |
| 6 | `and-feature-qualify/references/verify-standards.md` | 1 | **过时残留** | 同上，独有行为旧「change 完整性前置门禁」表述 |

结论：**6 处均无「需回灌源」的独有增量**，可安全以 `skills/` 为源覆盖（依据 `cli/src/registry.ts` 单一权威）。

### 7.2–7.5 结果

- 同步 6 处 → `check_skill_copy_sync.py` **0 处不一致**（exit 0）
- 声明面复核 → `and-feature-qualify/SKILL.md` 镜像侧仅正文一行变化（hunk 位于 metadata 段之后），**metadata 未动**；`check_no_action_verbs.py` exit 0
- 规范侧重跑 → `check_norms.py` / `check_declaration_keys.py` / `check_base_definition.py` / `check_no_loose_defaults.py` 均 exit 0
- 完整性 → 见下节「change 完整性前置门禁」

## 关键风险

- 无（失败：0）。原先记录的 `check_skill_copy_sync.py` 既有 6 处漂移已由任务 7.1–7.5 修正；经判定其全为**过时残留**（镜像落后于源一代），无内容回灌需求。
