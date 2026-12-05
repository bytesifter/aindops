# Proposal

## Why

worktree↔会话归属漏判复发（F-52 同族、修复后再现）：DSH 引擎判「无归属会话 / 所属会话不存在」并据此放行本地工作树回收，而宿主同名会话仍在——树已删、会话成幽灵（`wt=…（已不在磁盘）`）积压宿主，工作树删除前置「会话已归档或不存在」被失真判定满足。

2026-11-18 的 admit 实测（`dev-notes/governance/20261118-224536/report.md:128-129` 与 `:142-143`）：C 表把 `dsh-e679730d-2ad9` / `retire-skill-type-doctrine` 两棵树的会话记为「无归属会话」，`rc-local-worktree-1` / `rt-local-worktree-1` 证据写「所属会话不存在」，随后 `git worktree remove` rc=0；而宿主 `list_sessions`（2026-11-18 23:15）实况 `session-e679730d`（cwd = 该 worktree，未归档）与 `session-4055b7b1`（`wt=retire-skill-type-doctrine（已不在磁盘）`）均在列，同清单幽灵累计 5 条（`0166fc5e` / `4055b7b1` / `96dcd68e` / `f64d0d9f` / `e679730d`）。台账 F-95（`dev-notes/issues.md:31`，评分 63 / P1）已锁定承接；前置 change `demarcate-host-native-boundary` 明确把「事实权威对拍口径」留给本 change（`openspec/changes/archive/2026-11-23-demarcate-host-native-boundary/proposal.md:34`），`skills/_shared/references/host-boundary.md:16` / `:24` / `:33` / `:35` 亦把归属判定对拍宿主会话事实标为 F-95 消费点。

现状缺陷有两处，可机械核对：

- `skills/_shared/worktree_inventory.py:1339-1356` 的会话归属只做 `directory == master_dir_n` / `directory in wt_dirs` 的字面匹配，`worktree_to_session`（`:1475-1489`）同样按目录精确交集；会话在 worktree 子目录启动、盘符大小写不一致、worktree 内嵌 worktree 时都会落到 `orphan` 且无映射。
- `skills/_shared/dsh_sessions.py:57-75` 的投影只读 `identity.cwd` / 标题 / 统计，宿主投影里的 `worktree` / `forgeWorktree` / `workingDirectory` 归属字段（本机 2026-12-05 实证存在）未被读取；`~/.dsh/sessions` 目录存在性被当成会话存在性，宿主投影仍有记录的会话会被漏扫（F-95 同族的 cache 幽灵，`dev-notes/governance/20261121-223138/report.md:112` 已记 `session/not-found` 先例）。

## What Changes

- **归属事实补宿主投影**（`skills/_shared/dsh_sessions.py`）：`read_projections` 兼读 `worktree`（旧 schema，`created[]`）与 `forgeWorktree`（新 schema，`created`）及 `workingDirectory`；`scan` 会话行新增 `host_worktree` / `working_directory` / `worktree_branch` / `attribution_source` 可选键，并单列「投影有、会话目录无」的宿主记录。`directory` 取值改为「宿主工作树 → 会话目录映射 → cwd」优先级，保留原契约语义。
- **归属判定改「宿主事实优先 + 归一化对拍」**（`skills/_shared/worktree_inventory.py`）：`category` 扩为 `master` / `attached` / `orphan` / `ghost`；匹配用 `norm_key`（大小写 / 分隔符归一）+ 目录边界包含 + 最长前缀（支持 worktree 内嵌 worktree），不再要求字面相等；`worktree_to_session` 按归属工作树聚合，覆盖在子目录启动的会话。
- **新增盘点面 `ghost_sessions` + source 三态**：只收 top-level、宿主工作树路径属本项目 worktree 命名空间且「不在磁盘 / 不在 git 注册（或会话目录已缺失）」的宿主记录；行带 `host_worktree` / `working_directory` / `worktree_branch` / `session_dir_present` / `on_disk` / `registered_in_git` / `archived` / `idle_days`。`ghost_sessions_source ∈ observed / partial:<reason> / unobserved:<reason>`，未观测 [禁止] 记空集。对象闭集新增第 15 类 `ghost_sessions`（当前实现 14 类；契约表历史缺 `target_worktrees` 一行，同轮补齐后闭集表升 15 类），契约同步。
- **治理报告稳定小节**（`skills/_shared/templates/governance-report.md`）：新增 `## 幽灵会话（工作树已不在磁盘）`，位置在 `## 已归档会话（可删候选）` 之后、`## 目标机游离工作树（detached / 非工作树目录）` 之前；「候选 ≠ 授权」，删除仍交 `aind-feature-discard`。`norms/flow/governance-standards.md` §六 的契约小节清单同轮加入。
- **回收前置口径收紧**（`skills/aind-feature-admit/references/integration-standards.md` §五）：本地工作树删除前置不再接受「盘点无映射 = 会话不存在」；必须由宿主事实判「已归档」或「确无活跃会话」，且 `data_plane.attribution` 为 `ok`、DSH 宿主 `ghost_sessions_source` 为 `observed`；`partial` / `degraded` 时 fail-closed 保留并记因（`blocked-host`）。
- **测试与镜像**：补 DSH 双 schema 投影、子目录 / 大小写 / 嵌套 worktree、四值归属、投影有目录无的幽灵、未观测 vs 空集、报告小节结构与过滤闭集用例；`.dsh/skills/` 副本经 `local_copy_sync` 同步。

## Capabilities

无 spec 变更（本仓 `openspec/` 不设 specs，`.openspec.yaml` 置 `skip_specs: true`，见 `AGENTS.md` §六.9）。行为落点：

- 会话归属事实与幽灵判定：`skills/_shared/dsh_sessions.py` + `skills/_shared/worktree_inventory.py`；
- 契约口径：`skills/_shared/references/inventory-contract.md`（`sessions[]` 新字段 / `category` 闭集 / `ghost_sessions` 面 / `source` 三态 / 对象闭集升 15 类并补 `target_worktrees` 行）；
- 报告结构：`skills/_shared/templates/governance-report.md`（稳定小节）；
- 消费纪律：`norms/flow/governance-standards.md` §五 / §六、`skills/aind-feature-admit/references/integration-standards.md` §五、`skills/aind-env-tidy/SKILL.md` 会话回收义务段。

## Impact

- **引擎**：`skills/_shared/worktree_inventory.py`、`skills/_shared/dsh_sessions.py`（含 `.dsh/skills/_shared/` 镜像）。
- **契约 / 模板**：`skills/_shared/references/inventory-contract.md`；`skills/_shared/templates/governance-report.md`。
- **规范 / 消费标准**：`norms/flow/governance-standards.md` §五 / §六；`skills/aind-feature-admit/references/integration-standards.md` §五；`skills/aind-env-tidy/SKILL.md` 会话回收义务段。
- **测试**：`skills/_shared/tests/test_worktree_inventory.py`、`test_dsh_sessions.py`、`test_governance_report_template.py`、`test_session_ops_wiring.py`、`test_inventory_scope_contract.py`。
- **只读消费面不变**：`aind-worktree-audit` 的 E1-E3 与看板口径不改；`aind-env-tidy` 仍只出清单不实删。
- **不做**：目标机取数路径修复（F-187 / `fix-target-face-probe-path`）；幽灵会话实删（授权归 `aind-feature-discard`）；既有 5 条幽灵的清理本身。该 change 与 `fix-target-face-probe-path` 同改 `worktree_inventory.py`，按迭代 README 的实施顺序在其后合入，避免同文件冲突。
