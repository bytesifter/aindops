# Proposal

## Why

`norms/AGENTS-deploy.md` 内部对**同一个对象**给出互相排斥的归属，且判据与它自己的示例打架：

- §四（第 53 行）：「`ns` 前缀**属项目部署配置**、由入口合成」。
- §九（第 111 行）：「**个人项**（如 `NS_PREFIX`）进 `*.local.env`」。

而 §九 的判据（第 109 行）说「仅应用入口消费 → `deploy/envs/<env>.env`」——`NS_PREFIX` 只被入口消费，却被示例判进了 `*.local.env`。**判据与示例互斥**，说明这一档缺判据。

该矛盾不是文字洁癖。规范把入口定位在**该分支的目标机 worktree 内本地执行**（§二、§五），而目标机只可达 origin 的内容；于是**gitignored 的输入在目标机上按定义不存在**，§四 由前缀合成 `ns` 因此**不可实现**。下游实证（myagent `deploy/deploy.sh`）：入口为兜住这一点，在派生链末端加了一档「环境名兜底」，其后果是目标值与环境名在字符串上不可分辨，令 §七（第 85 行）「破坏性动作由执行方自身门禁」形同虚设——`clean` / `recycle` 的目标守卫恒真。

同一次核查还暴露两处结构缺口：

- §九 的归属判据**没有 `deploy/project.yaml` 这一档、也没有「env 无关」这一维**。`deploy/project.yaml` 的首键 `namespace` 早已是这类键（env 无关、项目级、入库、非密），却只在 §10.1（落在 §十「镜像与出网」之下）描述，未被归属判据收录。按现判据，一个「env 无关 + 仅入口/skill 消费」的键会被判进 `deploy/envs/<env>.env`——**与实际落点相反**。
- 「个人项」这一档**缺一条区分线**。`POSIX_SHELL`（`.opencode/exec-env.local.env`，`openspec/specs/exec-env` 明文 per-person、gitignored、不入库）是合法个人项；`NS_PREFIX` 不是。两者的差别不在"是否个人"，而在**落点与其消费者所在机是否一致**——`POSIX_SHELL` 的消费者是执行机，`NS_PREFIX` 的消费者在目标机。

**另有一处既有漂移在 apply 阶段的收口门禁中被发现**：`skills/` 与自装副本 `.opencode/skills/` 有 6 处不一致，且**镜像侧为上一代内容**（如 `_shared/worktree_branch_changes.py` 缺三态判定与「工作树未提交 / 未跟踪」识别来源、`and-feature-qualify/SKILL.md` 仍是旧门禁口径）。按体系「单一权威」，源为 `skills/`、镜像为派生；该漂移使**安装到项目的 skill 行为落后于源**。经用户决定**并入本 change**（不另立变更）。

## What Changes

- **A1 §九 归属判据补一档**：新增「env 无关的项目级、非密常量 → `deploy/project.yaml`」；判据由"按消费者"扩为**两维**（先按 env 相关性，再按消费者）。密钥与个人项仍是**修饰**（随所在面进 `*.secrets.env.age` / `*.local.env`），不构成独立主类。
- **A2 §10.1 收敛为指针**：`deploy/project.yaml` 的**归属**改由 §九 判据拥有；§10.1 只保留**位置 / 名 / 格式 / 键**（首键 = 项目身份），不再独立定义归属——对齐体系「主题单一权威」。
- **A3 §九 个人项档换例 + 补判别线**：示例由 `NS_PREFIX` 改为**真实且合法**的个人项（`POSIX_SHELL`，佐以 `<machine>.local.env` 的 per-person 覆盖）；并补判别线——**个人项 [必须] 落在「消费者为执行机」的面；[禁止] 借目标机文件面交付个人值**（目标机上的差异只能来自入库声明或调用参数）。
- **A4 §四 前缀形态与可达性**：明确「前缀属项目部署配置、**可多段**（由项目声明合成）」；补「**`ns` 派生的全部输入 [必须] 在目标机可得**（入库声明或消费方传入的参数）；[禁止] 依赖 gitignored 面（`*.local.env` / `*.secrets.env` / `*.age`）」。
- **A5 元数据**：更新 `norms/AGENTS-deploy.md` 的「最后更新 / 版本」（成对、无重复行）。
- **A6 既有副本漂移修正（并入）**：以 `skills/` 为单一权威同步 `.opencode/skills/` 的 6 处；不改 `skills/**` 正文。附：本项与 A1–A5 的"配置归属"主题相邻但不同（它治的是**副本单一权威**），并入系用户显式决定，记录在案以备 review。
- **非目标**：
  - **机器域默认值的集中化与机器面归属**（可迭代版本默认值 → `agents-defaults.yaml`；registry 端口 / StorageClass / 宿主数据目录 → 机器声明面；`local-path` 与 floor 守卫解耦）——另立 change，本 change 不触碰 §一/§二/§十 的机器半。
  - **`and-feature-admit` 集成验证补 `--branch master`**：属 **skill 正文**（`references/integration-standards.md`），与"规范正文归属"不同主题；且其必要性取决于消费方 myagent 的 change 落地。本 change 只记关联，不改 skill 正文。
  - **多人区分（个人前缀）**：本规范不再承载该诉求——入库面人人相同，gitignored 面目标机不可达；若确需，走调用参数（如消费方入口的 `--ns`）另立 change。
  - §六.5「默认值集中」在机器域的扩展 → 随机器域 change。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——纯规范内容变更，无 spec 级行为契约变化；按 `../AGENTS.md` §六.9 与 `./norms/AGENTS-openspec.md` §一，本 change 在 `.openspec.yaml` 声明 `skip_specs: true`）

## Impact

- **修改规范文件**：`norms/AGENTS-deploy.md`（§四 / §九 / §10.1）
- **修改自装副本**：`.opencode/skills/**`（6 处同步；源为 `skills/**`，**不改源正文**）
- **明确不改**：`skills/**` 的**正文**（单一权威源）；`norms/agents-defaults.yaml`；`norms/AGENTS-deploy.md` 的 §一 / §二 / §三 / §五 / §六 / §七 / §八 / §十（除 §10.1 收敛外）
- **关联（跨仓，[禁止] 跨仓建 change）**：
  - myagent 的 `migrate-myagent-deploy-entry`（**已存在，in-progress**）：其 `ns = <project.yaml:namespace>-<project.yaml:前缀>-<sanitize(分支)>` 是**三段式**，而 §四 现写 `ns = <前缀>-<分支>`（两段）——**在本 change 落地前该公式与 §四 漂移**。两仓 change 的归档顺序须显式协调。
  - `openspec/specs/exec-env`（A3 换例的依据，只引用不改）。
- **spec**：无 delta（`skip_specs: true`）
- **校验**：`skills/_shared/tests/check_norms.py`（含元数据 / 锚点解析 / 模态标记等机器可判定项）+ `openspec validate align-deploy-config-attribution`
