<!-- andops:snapshot from norms/core/lifecycle-object-contract.md @ cf1d67228183 -->
﻿# 生命周期对象契约（lifecycle-object-contract）
> 类型：**契约**

本文件是 **A 对象生命周期表 / B 动作表 / C 运行实例表** 的唯一权威：定义对象的寿命与归属两轴、动作的依赖与跳过、运行实例的落点。消费方（`aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`）以指针引用本文件，[禁止] 在 skill 标准内复述正文或维护第二份对象矩阵。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。
> 与既有契约的分工：本文件定义**对象与动作**；删除前置判据与终态核查 = `./safety-redlines.md` §三；宿主能力判据 = `./inventory-contract.md`；回收四态账投影 = `./reclaim-contract.md`。

## 一、两轴

### 1.1 寿命（lifetime）

| 值 | 含义 | admit 成功后 |
|---|---|---|
| `ephemeral` | 只存在于一轮迭代 | [必须] 删除 / 回收；删不掉记 `blocked`，[禁止] 伪装完成 |
| `durable` | 必须留在仓库 / 机器声明，跨迭代存活 | [必须] 保留 / promote；[禁止] 被 cleanup 删除 |
| `released` | durable 经发布能力（未实现）发布后的版本态 | 由 release 产生；admit / tidy / discard 不产生、不删除 |

### 1.2 归属（owner）

| 值 | 含义 | 删除能力 |
|---|---|---|
| `repo` | git / openspec / dev-notes | skill 可管（git 判据内） |
| `host` | DSH / opencode 宿主状态 | 只能交接 / 宿主 UI；[禁止] 直接删宿主文件 |
| `machine` | 目标机 / 集群 / registry | git 归 skill（`worktree remove`），runtime 归入口（`recycle` / `prune`） |

[禁止] 用 `permanent` / `external` 作为分类值：`permanent` 是 `released` 的口语说法，`external` 是 owner（host / machine），两者都不是独立轴。

## 二、A 对象生命周期表

每行一个 `object_type`；C 实例行的 `object_type` [必须] 在本表。

host 对象含两型：`session`（top-level，宿主生成）与 `child-session`（subagent，随父级联）；父锚由 C 表 `parent_object_id` 承载，本表不复制父子关系。

> 机械执行归属（宿主通道 / AINDops 面 / 双轨）与宿主能力触达判据见 `./host-boundary.md`（指针消费，[禁止] 复述其格值）；宿主能力槽位（能不能做）见 `./inventory-contract.md` 能力登记表。

| object_type | lifetime | owner | produced_by | consumed_by | close_disposition | identity_kind | identity_pattern | authority | validation |
|---|---|---|---|---|---|---|---|---|---|
| source | ephemeral（工作区）/ durable（master） | repo | qualify | compile / build / test | promote（经 merge） | path | `<repo>/...` | git | `validate-identity` |
| compiled-output | ephemeral | repo / machine | compile | build | reclaim | path | 构建输出目录 | 入口 | 构建日志 |
| build-artifact | ephemeral | machine | build | deploy / collect | reclaim | digest / tag | 入口产物 | 入口 | digest |
| image | ephemeral（测试）/ released（发布） | machine | build | deploy / release | reclaim（测试）/ keep（发布） | tag | 与 branch-normalized 同源 | `norms/flow/AGENTS-deploy.md` §四 | `validate-identity` |
| test-evidence | durable | repo | test / collect | admit / report | keep / promote | path | `dev-notes/feature/<迭代>/test-reports/` | `./norms/flow/AGENTS-test-flow.md` §1.2 | summary.json |
| commit | ephemeral（分支）/ durable（master） | repo | commit | push / merge | promote（经 merge） | sha | 40 位十六进制 | git | `git cat-file -e` |
| remote-ref | ephemeral | repo | push | merge | reclaim | ref | `origin/feature/<...>` | git | ref 消失 |
| stash | ephemeral | repo / machine | any（保全 / 开发） | audit / drop-stash | drop（经授权） | ref | `<machine>:stash@{<n>}`（`machine` = `local` / `target`） | git | `git stash list` |
| master-commit | durable | repo | merge | release | keep | sha | 40 位十六进制 | git | `git log` |
| release-artifact | released | machine | release | — | keep | version | release 规则 | 发布能力（未实现） | tag |
| feature-branch | ephemeral | repo | qualify | merge | reclaim；abandon（经授权，未合并且在途） | branch | `feature/<iteration>` 优先；`feature/<change>` 允许 | `norms/flow/AGENTS-workbench.md` §六 | `validate-identity` |
| local-worktree | ephemeral | repo | qualify / 开发 | merge | reclaim；abandon（经授权，未合并且在途） | path | 分支派生 | git | 会话已归档或不存在 |
| target-worktree | ephemeral | machine | qualify（供给） | merge | reclaim | path | `~/.aindops/worktrees/<project>/<worktree-name>` | `norms/flow/AGENTS-deploy.md` §四 / §八 | `validate-identity` |
| k8s-ns | ephemeral | machine | up / deploy | collect / recycle | reclaim | name | `<namespace>[-<ns_prefix>]-<branch-normalized>`，DNS-1123，超长截断+哈希 | `norms/flow/AGENTS-deploy.md` §四 | `validate-identity` |
| pod | ephemeral | machine | up / test | collect | reclaim（随 ns 连带） | name | ns 内 | 入口 | job_poll |
| job | ephemeral | machine | test --async | collect | reclaim（收证即清） | handle | 入口句柄 | 入口 | `.handle` 认领锚 |
| image-tag | ephemeral | machine | build | deploy / recycle | reclaim | tag | 与 branch-normalized 同源 | `norms/flow/AGENTS-deploy.md` §四 | `validate-identity` |
| build-cache | ephemeral | machine | build | prune | reclaim / prune | path | registry / builder 缓存 | 入口 `prune` | 占用画像 |
| active-change | ephemeral | repo | qualify | merge / archive | archive；abandon（经授权，未合并且在途） | change-name | kebab-case | `norms/flow/AGENTS-workbench.md` §三 | 归档资格 |
| archived-change | durable | repo | archive | — | keep | change-name | 归档目录 | `aind-feature-admit` | 归档产物 |
| iteration-docs | durable | repo | pre-qualify | gate / audit | keep | path | `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/` | `norms/core/AGENTS-docs.md` §1.8 | 三件套 |
| report | durable | repo | report 动作 | 人 / 审计 | keep | path | `dev-notes/governance/<时间戳>/` 等 | `norms/core/AGENTS-docs.md` §1.8 | 落盘 |
| session | ephemeral | host | qualify（运行） | merge | archive；delete（**discard 实删唯一**，仅经授权） | session-id | 宿主生成（top-level） | `./inventory-contract.md` | `archivedSessionIds` |
| child-session | ephemeral | host | 宿主编排（qualify 运行） | merge | cascade（随父归档 / 删除，不单列通道） | child-session-id | 宿主生成（subagent 裸 UUID，[必须] 带父锚） | `./inventory-contract.md` | `validate-identity` |
| ledger-entry | durable | repo | any | ledger | keep / close | F-xx / D-xx | `F-<两位>` / `D-<两位>` | `dev-notes/issues.md` / `backlog.md` 头 | checker |
| requirement | durable | repo | any | ledger | keep | D-xx | `D-<两位>` | `dev-notes/backlog.md` | checker |
| declaration | durable | repo / machine | 项目 / 机器 | deploy | keep | path / key | `deploy/` / `machines/` | 声明面 | — |
| generated-file | ephemeral | repo | any（同步 / 构建） | sync | reclaim | path | `.dsh/skills` 镜像等 | manifest | `check_skill_copy_sync` |

## 三、B 动作表

每行一个 `action_id`；C 实例行的 `last_action` / `next_action` [必须] 在本表。`phase` ∈ `qualify` / `abandon` / `admit` / `tidy` / `discard` / `release`；`executor` ∈ skill / entry / git / host / human。executor=host 的通道出处与回退口径见 `./host-boundary.md` 触达区（指针消费）。

| action_id | phase | consumes | produces | executor | requires | requirement | skip_policy | evidence | failure |
|---|---|---|---|---|---|---|---|---|---|
| validate-identity | admit | feature-branch / active-change / k8s-ns / image-tag / target-worktree | 校验结论 | aind-feature-admit | — | required | 无（不可跳） | 身份核对记录 | 身份冲突停 |
| commit | qualify | 工作区改动 | commit | git | — | conditional | 无改动 → not_applicable | SHA | commit-failed |
| compile | qualify | source | compiled-output | entry | commit | conditional | 无构建面 → not_applicable | 构建日志 | compile-failed |
| build | qualify | source / compiled-output | build-artifact / image | entry | compile | conditional | `env=skip` → not_applicable | digest / tag | build-failed |
| ensure-ready | qualify / admit | declaration / machine | 就绪态 | entry / skill | — | required | 已就绪 → not_applicable | `check --json` | 未就绪记 not_executed |
| supply-worktree | qualify / admit | master / base clone | local-worktree / target-worktree | git | ensure-ready | conditional | `env=skip` → not_applicable | worktree 路径 | 供给失败 |
| up | qualify / admit | image / build-artifact | target-runtime（k8s-ns / pod） | entry | build + supply-worktree | conditional | `env=skip` → not_applicable | 部署证据 | deploy-failed |
| deploy | qualify / admit | image | target-runtime | entry | 同 up（别名） | conditional | `env=skip` → not_applicable | 同 up | 同 up |
| test | qualify / admit | source / image | test-evidence | entry | up | conditional | 无 needed 层 → not_applicable；T2 覆盖豁免 → skipped(waived)（人工确认） | summary.json | test-failed |
| collect | qualify / admit | job | test-evidence | entry | test | required | 无 Job → not_applicable | summary.json | 收证失败 |
| push | qualify | commit / local 分支 | remote-ref | git | commit | required | 无改动 → not_applicable | remote SHA | push-failed |
| gate | admit | iteration-docs / test-evidence / 计划表态 | 门禁结论 | aind-feature-admit | push | required | 无（不可跳） | 门禁表 | 未合并（原因） |
| merge | admit | feature-branch / commit | master-commit | aind-feature-admit | gate + push | required | 无（不可跳） | merge_sha | 冲突 / 形态异常停 |
| archive | admit | active-change | archived-change | aind-feature-admit | merge | required | 不满足归档资格 → blocked | 归档产物 | archive-failed |
| push-master | admit | master-commit | 远端 master | aind-feature-admit | merge | required | 无领先 → not_applicable | push 结果 | push-failed |
| promote | admit | code / docs / evidence / iteration-docs | durable（已并入） | aind-feature-admit | merge | required | 无（不可跳） | merge_sha | promote-failed |
| reclaim | admit | ephemeral（repo / machine 对象） | deleted | aind-feature-admit / entry | merge + archive | required | 对象不存在 → not_applicable | 四态账 | 不应删 / 失败 |
| handoff | admit | session / child-session | 待归档清单 | aind-feature-admit | merge | required | 无会话 → not_applicable | 清单 + `archivedSessionIds` | blocked-host |
| archive-session | admit / tidy | session / child-session | 已归档会话 | aind-feature-admit / aind-env-tidy（经宿主工具）；人（回退） | handoff | required | 工具拒绝（仍有运行中工作）→ blocked；通道不可用 → 回退宿主 UI | `archivedSessionIds` | blocked-host |
| delete-session | discard | session / child-session | deleted | aind-feature-discard（经宿主工具；工具不可用 → blocked-host） | archive-session + 代码工作已入 git + 闲置 ≥ `idle_days`（删除时刻复验实时值） | required | 未归档 → blocked（先归档）；含未入 git 内容 → 降逐对象授权；闲置未过线 → 拒收（`blocked-human`，保留交人判） | C 行 + 废弃报告 | 失败即停 |
| cascade | admit / tidy / discard | child-session | archived / deleted | host | archive-session（父）/ delete-session（父） | required | 父对象不在宿主账（父已归档 / 已删 / 不可解析）→ blocked-host | 父会话 `archivedSessionIds` / 父删除回执 | 级联未发生记 blocked-host |
| audit | tidy | ephemeral 孤儿 / 超期 | 盘点发现 | aind-env-tidy | — | required | 无（report-only 也产出） | 治理报告 | 未观测（原因） |
| delete | discard | 经授权孤儿 | deleted | aind-feature-discard | audit | required | 无候选 → not_applicable | 废弃报告 | 停 |
| drop-stash | discard | stash | deleted | aind-feature-discard（经 git） | audit | required | 无候选 → not_applicable；不可还原件未获授权 → blocked-human | 丢件清单 + `git stash drop` 回执 | 失败即停 |
| abandon | abandon | active-change / local-worktree / feature-branch | deleted / reclaimed | aind-feature-abandon | validate-identity + audit（清单） | required | 无在途对象 → not_applicable；未授权 → blocked-human | 废弃报告 + 丢件清单 + 授权记录 | 删除即停 |
| release | release | master-commit / durable image | release-artifact | 发布能力（未实现） | push-master | manual | 无版本计划 → not_applicable | tag / 制品 | release-failed |
| report | 全阶段 | C 实例 | report | 各 skill | 本阶段动作终态 | required | 无（不可跳） | 报告路径 | 报告失败记异常 |

### 3.1 依赖 DAG

```text
commit --> compile --> build --> up --> test --> collect
commit --> push --> gate --> merge --> archive --> reclaim
                              merge --> push-master
                              merge --> promote
                              merge --> handoff --> archive-session --> delete-session（discard，经授权）
                              archive-session --> cascade（随父级联）
                              delete-session --> cascade
（全部）--> report
```

- 父动作覆盖子对象：`handoff` / `archive-session` / `delete-session` 的 `consumes` 含 `child-session`——父行记 `archive-session` / `delete-session`，子行记 `cascade`；
- `cascade` 不参与主链：子会话随父归档 / 删除连带，父对象不在宿主账时子行记 `blocked-host`（父行缺席例外见 §4.1）；子会话 [禁止] 单独调用宿主归档工具（父归档覆盖子，`archived` 随父继承）。

- `reclaim` 与 `handoff` 可并行（`parallel_with`）；`reclaim` 中本地工作树行依赖 `archive-session` 前置（会话已归档或不存在才可删）；
- `delete-session` 在 discard 阶段、经授权后执行（授权形态见消费 skill：已归档且代码工作已入 git 且闲置 ≥ `idle_days` → 批量清单 + 一次授权；含未入 git 内容者降逐对象），不参与 admit 主链；
- `release` 依赖 `push-master`，与 tidy / discard 同为 admit 后旁路，[禁止] 并入 admit 主链。

### 3.2 跳过语义

| requirement | 允许的 C 终态 |
|---|---|
| `required` | `done` / `failed` / `blocked` |
| `conditional` | `done` / `not_applicable` / `failed` / `blocked` |
| `optional` | `done` / `skipped(waived)` / `not_applicable` / `failed` |
| `manual` | `done` / `blocked` / `skipped(waived)`（需人授权） |

- `not_applicable`：对象不存在或阶段不适用（如 `env=skip`）；
- `skipped(waived)`：对象存在但计划 / 门禁允许豁免，[必须] 带 `skip_reason + skip_authority`；
- `blocked`：不能执行（如 `blocked-host`），不是跳过，[必须] 带 blocked 原因；
- `required` 动作 [禁止] 记 `skipped`。

## 四、C 运行实例表

C 是**唯一**运行时清单：`dev-notes/feature/<iteration>/lifecycle.json`，随迭代目录入库（durable）。

- `qualify` 创建；`admit` 更新；`tidy` / `discard` 只读；
- 报告（integration / governance）只渲染 C，不再各拆两张表；
- C 行的 `object_type` / `last_action` / `next_action` [必须] 引用 A / B；[禁止] 自行发明。

### 4.1 schema

```json
{
  "scope": "iteration",
  "iteration": "<YYYY.MM.DD>-<feat_dir>",
  "branch": "feature/<...>",
  "run_id": "<YYYYmmdd-HHMMSS>",
  "objects": [
    {
      "object_id": "<稳定短 id>",
      "object_type": "session",
      "identity_value": "session-<uuid>（top-level）",
      "parent_object_id": null,
      "lifetime": "ephemeral",
      "owner": "host",
      "stage": "admit",
      "state": "pending-archive",
      "last_action": "handoff",
      "next_action": "archive-session",
      "evidence": "<路径 / 命令输出指针>",
      "blocked": null,
      "skip_reason": null,
      "skip_authority": null
    },
    {
      "object_id": "<子会话短 id>",
      "object_type": "child-session",
      "identity_value": "<uuid>（subagent 裸 UUID）",
      "parent_object_id": "<父 session 行的 object_id>",
      "lifetime": "ephemeral",
      "owner": "host",
      "stage": "admit",
      "state": "blocked",
      "last_action": "cascade",
      "next_action": "cascade",
      "evidence": "父会话 archivedSessionIds",
      "blocked": "blocked-host",
      "skip_reason": null,
      "skip_authority": null
    }
  ]
}
```

- 实例级 `scope` ∈ `iteration` / `governance`：`iteration` scope 用 `dev-notes/feature/<iteration>/lifecycle.json`（`iteration` 字段 [必须]）；`governance` scope 用 §4.5 落点（`iteration` 字段省略）。
- `parent_object_id`：`child-session` 行 [必须] 填，且必须在**同一实例文件**内指向 `object_type = session` 的行；其余对象行可 `null`。**例外**：父行缺席仅当该子行 `blocked = blocked-host`（父已从宿主账消失）时合法——此时 `parent_object_id` 仍 [必须] 填宿主侧父 id，`evidence` [必须] 记「父 id + 父不可解析判据」（盘点 `parent_id` + 父目录缺失）。
- **一行一对象**：`identity_value` 单值；host 对象（`session` / `child-session`）[禁止] 用 `×N` 聚合，或把多个 id 分隔后写进同一行；`object_id` 在文件内唯一。聚合行不再合法。

### 4.3 `blocked` 行的终态推进（owner / 触发器）

`blocked` 是**合法终态**（admit 可就此收尾），但对象在后续轮次消失或被授权删除时，其 C 行 `state` [必须] 被推进——否则「blocked 即永久悬空」：

| 推进 | owner（阶段） | 触发器 | 回写 |
|---|---|---|---|
| `blocked` → `reclaimed` | `aind-env-tidy`（tidy / `audit`） | 该行 `identity_value` 指向的对象**已不存在**（工作树注册与目录均无 / 分支 ref 无） | `state=reclaimed`、`last_action=audit`、`evidence` 记发现依据 |
| `blocked` → `deleted` | `aind-feature-discard`（discard / `delete`） | 经逐对象授权完成删除 | `state=deleted`、`last_action=delete`、`evidence` 指废弃报告 |

- 同一行只推进 `state` 与 `last_action`；`blocked` 原因 [必须] 保留在 `blocked` 字段，[禁止] 改写历史语义。
- 归档后的 C 实例是**冻结快照**：[禁止] 回改；推进只发生在**归档前**的活跃实例上。
- **冻结实例的历史动作名按别名解析**（F-191）：终态行（`reclaimed` / `deleted` / `archived` / `kept` / `not_applicable`）的 `last_action` / `next_action` 可含 B 表历史名（首例 `recycle` → `reclaim`），检查器按别名表归一后视为合法；别名表只收有历史实例证据的映射，[禁止] 用于新写实例或非终态行。
- 推进动作 [禁止] 新增第五类 owner：仍只经 `audit` / `delete` 两个既有动作。

### 4.2 状态闭集

`state` ∈ `created` / `active` / `pending-promote` / `promoted` / `pending-archive` / `archived` / `pending-reclaim` / `reclaimed` / `deleted` / `not_applicable` / `skipped(waived)` / `blocked` / `failed` / `kept`。

`blocked` 取值（`blocked` 字段）：`blocked-host` / `blocked-env` / `blocked-human` / `blocked-policy` / `blocked-shell`。

原因语义与区分判据：`blocked-host` = 宿主通道缺失（工具不可用 / 无该能力）；`blocked-env` = 环境不可用（机器 / 集群 / 依赖不可达，需换环境或修环境）；`blocked-shell` = **目录被进程占用**（如空壳目录仍被进程持有）——可**退避重试**，下一步是重试而非换环境；`blocked-human` = 待人工裁决；`blocked-policy` = 被策略禁止。

### 4.4 编写纪律（实例编写方）

- 无下一步动作 [必须] 写 `null`，[禁止] 用 `-` / `N/A` / 空串等占位符（占位符使「是否已推进」不可机械判定）。
- `owner` / `lifetime` [必须] 与 A 表同值；[禁止] 按对象外观自行判定（如把 `repo` 对象写成 `machine`）。
- [禁止] 以「表征归一」为由改写 `evidence` / `state` / `last_action` 等语义字段；表征归一仅限 `next_action` 占位符与闭集内取值纠正。

### 4.5 治理轮 C 持久化

- 治理轮（`aind-env-tidy`）纳入的对象行（会话 / stash 等，按本轮盘点面）[必须] 先落机器读面 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`（`scope=governance`），再由该文件渲染治理报告的「生命周期对象清单」——报告是只读投影，[禁止] 手写第二份。
- 无对象时也 [必须] 落盘 `objects: []`（未观测 ≠ 空集，记因口径见 `./inventory-contract.md` 数据面三态）。
- 对象行按 §4.1 与 §4.4 编写：`child-session` 行 [必须] 带 `parent_object_id`，父行 [必须] 在同一文件内（父行 `object_type = session`）；父行缺席仅限 §4.1 的 `blocked-host` 例外（记父 id + 不可解析判据）。

## 五、阶段 owner

| 阶段 | owner | 动作 | 边界 |
|---|---|---|---|
| qualify | feature 会话 | commit / compile / build / test / ensure-ready / supply-worktree / up / collect / push / report | [禁止] 回收 |
| admit | master（aind-feature-admit） | validate-identity / gate / merge / archive / promote / reclaim / handoff / archive-session / push-master / report | 当轮对象端到端；[禁止] 把本轮 feature 会话的收口推给 tidy |
| tidy | master（aind-env-tidy） | audit / archive-session / report | 只读代码对象与历史 / 孤儿；闲置会话可归档（可恢复动作），并出候选批清单**显式交接** `aind-feature-discard`；**不执行实删**（`delete-session` 归 discard）；当轮未收口记「admit 未收口」，[禁止] 接管。`audit` 发现 `blocked` 行对象已消失 → 按 §4.3 回写 `reclaimed` |
| discard | master（aind-feature-discard） | delete / delete-session / report | 只删经授权孤儿 / 未合并；会话删除须已归档 + 代码工作已入 git + 闲置 ≥ `idle_days`（删除时刻复验实时值）；[禁止] 碰 durable / released。`delete` 完成后按 §4.3 回写 `deleted` |
| abandon | master（aind-feature-abandon） | abandon / report | 只废弃经人指定的**未合并且在途**迭代；丢件清单 + 逐对象授权；[禁止] 碰已合并迭代载体 / `durable` / `released`；关联会话只列交接项（归档归 tidy、实删归 discard）；台账关闭不越权（承接行处置单交 `aind-workitem-close`） |
| release | master（发布能力，未实现） | release / report | 只消费 durable，产生 released；admit 后旁路 |

## 六、不变量

1. **C 的 object_type / action_id 闭包**：未在 A / B 声明的值，checker 拒绝。
2. **admit 后 ephemeral 必须终态**：`reclaimed` / `deleted` / `archived` / `blocked`；[禁止] 留 `active` 收尾。
3. **durable / released 不进 reclaim / delete**：tidy / discard 的候选 [必须] 是 ephemeral。
4. **host 对象只能经宿主工具通道 archive / delete**：[禁止] 直接删宿主文件；工具不可用时回退宿主 UI（人执行）。
5. **blocked 不等于 skipped**：报告分列；[禁止] 用 skip 掩盖 blocked。
6. **release 不参与主链**：admit 的终态是「可发布」，不是「已发布」。
7. **同一对象同一时刻一个 owner**：tidy / discard 只接管「无主」对象。
8. **一行一对象**：host 对象 `identity_value` 单值、`object_id` 在文件内唯一；[禁止] 以 `×N` / 多 id 分隔把多个对象写进一行。
9. **abandon 只碰未合并且在途**：已合并迭代载体仍归 `aind-feature-admit` 主回收 / `aind-feature-discard` 乙丙档；[禁止] 以 `abandon` 绕过合并门禁或删除已入主干的迭代载体。

## 变更记录

- 2026-11-15：初版（`unify-lifecycle-object-list`）——两轴、A/B/C 三表、身份规则、DAG 与跳过语义、阶段 owner、不变量；W1 三 owner 设计由本契约取代（W1 superseded）。
- 2026-11-16：会话归档接入宿主工具通道（`archive-session` executor = admit / tidy 经工具，人仅在回退时执行）；新增 discard 阶段 `delete-session`（requires `archive-session`）；A 表 session `close_disposition` 补 delete（仅经授权）；§六.4 改为「经宿主工具通道 archive / delete」。

- 2026-11-20：`delete-session` phase 扩为 `discard / tidy`、executor 增 `aind-env-tidy`；前置增「代码工作已入 git」，未满足降逐对象授权（change `upgrade-session-delete-channel` / F-94）。

- 2026-11-23：A 表 / B 表引言增宿主边界表指针（机械执行归属唯一权威 `./host-boundary.md`，change `demarcate-host-native-boundary` / D-31）；本表对象语义权威不变。

- 2026-11-27：**归属回退**——`delete-session` phase / executor 由 `discard / tidy` 回退为 `discard` / `aind-feature-discard` 单 owner（原 F-94 扩权 tidy 被重裁）；requires 增「闲置 ≥ `idle_days`（删除时刻复验实时值）」；A 表 session `close_disposition` 明写「**discard 实删唯一**」为该归属的唯一声明位；tidy 阶段 owner 改「归档 + 出清单 + 交接」（change `restore-session-delete-ownership` / F-172）。

- 2026-11-27：`blocked` 闭集增 `blocked-shell`（目录被进程占用 / 可退避重试，与 `blocked-env` 区分）；§4.4 增编写纪律（`next_action` 空值写 `null` 禁占位符、`owner` / `lifetime` 与 A 表同值、禁以表征归一改语义字段）（change `fix-legacy-lifecycle-instances` / F-159）。

- 2026-12-06：子会话建模——A 表增 `child-session`（`ephemeral` / `host` / `cascade` 随父级联）；B 表增 `cascade` 动作、`handoff` / `archive-session` / `delete-session` 的 `consumes` 扩 `child-session`；C 表增 `parent_object_id` 与实例级 `scope`，明确「一行一对象」；治理轮 C 持久化落 `dev-notes/governance/<时间戳>/lifecycle.json`（change `model-child-session-lifecycle` / F-151）。

- 2026-12-06：stash 入生命周期——A 表增 `stash`（`repo / machine` 双源、身份 `<machine>:stash@{<n>}`、`drop（经授权）`）；B 表增 `drop-stash`（discard、executor = aind-feature-discard 经 git、证据 = 丢件清单 + drop 回执）；§4.5 对象面由「会话对象」泛化为「本轮纳入的对象行」（change `add-stash-lifecycle-object` / F-70）。

- 2026-12-06：在途放弃入生命周期——phase 闭集增 `abandon`（5→6）；B 表增 `abandon`（executor = aind-feature-abandon、证据 = 废弃报告 + 丢件清单 + 授权记录）；A 表 `active-change` / `local-worktree` / `feature-branch` 的 `close_disposition` 增 `abandon（经授权，未合并且在途）`；§五 增 abandon 阶段 owner 行；§六 增不变量 9（change `add-iteration-abandon-skill` / D-22）。

- 2026-12-06：子会话收敛通道裁决——父行缺席仅当 `blocked = blocked-host` 时合法（§4.1 / §4.5 例外 + 记因要求）；§三 `cascade` 注记补「子会话 [禁止] 单独调用归档工具，`archived` 随父继承」（change `tidy-child-session-channel` / F-138）。

**最后更新**：2026-12-10
**版本**：0.12
**相关文件**：`./safety-redlines.md`（§三 删除判据）、`./inventory-contract.md`（宿主能力）、`./reclaim-contract.md`（四态投影）、`./skills/aind-feature-qualify/SKILL.md`、`./skills/aind-feature-admit/SKILL.md`、`./skills/aind-env-tidy/SKILL.md`、`./skills/aind-feature-discard/SKILL.md`
