<!-- andops:snapshot from norms/core/host-boundary.md @ 9395a2885a83 -->
﻿# 宿主边界表（host-boundary）
> 类型：**契约**

> **定位与三权威分工**：本表是环境环治理语义与宿主原生能力的**归属边界唯一权威**——只裁「谁管什么」（对象 × 动作 × 机械执行归属）。
> - **能不能做**（宿主能力槽位）权威：`./inventory-contract.md` §能力登记表——本表消费其槽位，[禁止] 复述槽位清单；
> - **对象语义**（类型 / 寿命 / 归属 / 动作闭集）权威：`./lifecycle-object-contract.md` §二 / §三 / §四；
> - **策略参数**（`idle_days` 口径、触发器选型、子会话三型细分等）归各 change 自身 design，[禁止] 进本表——本表只管「谁管什么」，防退化成配置文件。

## 一、动作级划线原则

每个对象每类动作拆两层：

- **机械层（怎么做）**：让渡宿主原生通道，或由 AINDops 面（skill / entry / git）执行——格值承载；
- **裁决层（何时做 / 凭何证据 / 是否允许）**：恒为 AINDops 坚守（表头法默认，不出格）；
- **事实面**：凡宿主有该事实面，宿主 = 权威事实源；AINDops 引擎派生只是缓存，失配以宿主为准 + 逐对象记因（消费方：归属对拍、盘点记因，如 F-95）。

## 二、三件套表头法默认值（一次声明，全表生效）

| 默认项 | 值 | 说明 |
|---|---|---|
| 判定权 | AINDops | 全表默认：何时做 / 凭何证据 / 是否允许，由 skill 与门承担（裁决层坚守） |
| 执行权 | 按格值 | `宿主通道` / `双轨` → 宿主原生能力；`AINDops面` → skill / entry / git |
| 事实权威 | 宿主 | 凡宿主有该事实面（会话目录、归档状态、调度清单等）；引擎派生失配以宿主为准 + 逐对象记因 |
| 失败态 | 按格值 | 宿主通道不可用 → `blocked-host`（能力协商语义，`./docs/architecture/compatibility.md` §5）；AINDops 面失败 → `blocked`（带原因） |

**格值闭集**（机械执行归属，checker 校验）：`宿主通道` · `AINDops面` · `双轨`（两通道并存，例外注记 [必须] 指明纪律或收敛方向）· `N/A（理由）`（该动作类别对此行不存在，理由 [必须] 内联）。

## 三、触达区（宿主能力可触达，逐格推敲）

| 行 | 种类 | 供给/创建 | 观测/盘点 | 固化裁决 | 归档/回收执行 | 时机触发 | 授权 | 例外注记 |
|---|---|---|---|---|---|---|---|---|
| local-worktree | 对象 | 双轨 | AINDops面 | AINDops面 | AINDops面 | N/A（随 admit / tidy 链触发） | AINDops面 | 供给双轨：入口 `supply-worktree`（git）与宿主 `create_worktree` 并存，双轨期裁决恒在 qualify / admit；观测归属判定 [必须] 对拍宿主会话事实（F-95 消费点） |
| feature-branch | 对象 | 双轨 | AINDops面 | AINDops面 | AINDops面 | N/A（随 qualify 链） | AINDops面 | 供给双轨：git 派生（`norms/flow/AGENTS-deploy.md` §分支派生）与宿主 `create_worktree -b` 并存；分支生命周期语义权仍在 git 面 |
| session | 对象 | N/A（宿主生成，AINDops 不建模创建） | 宿主通道 | AINDops面 | 宿主通道 | AINDops面 | AINDops面 | 观测：会话目录 + 归档状态为宿主权威事实源；归档执行：经 `archive_session` 工具直驱，工具缺失 / 语义不符回退宿主 UI（能力登记表 `session_archive=tool/host-ui`）；固化：游离态固化归 aind-feature-qualify（F-95 对拍口径）；时机触发：现无独立触发面，D-19 立项后此格裁决升级 |
| child-session | 对象 | N/A（宿主生成，随父编排） | 宿主通道 | AINDops面 | N/A（宿主无子会话归档通道；随父级联，F-138 口径） | N/A（随父） | AINDops面 | 对象行（F-151 落地）：三型细分归 F-138 design；级联语义见 `./lifecycle-object-contract.md` §三 `cascade`；通道补齐后按能力协商升「宿主通道」 |
| stash | 对象 | N/A（git 原生） | AINDops面 | N/A（git 原生，无固化面） | AINDops面 | N/A（随盘点） | AINDops面 | 对象行（F-70 落地）：本地 master 树 ∪ 目标机 bare 仓双源，身份 `<machine>:stash@{<n>}`；回收 = `git stash drop`（逐对象授权、丢件清单）；可还原判据指针 `./safety-redlines.md` §三；目标机 drop 通道归 discard 后续细化 |
| scheduled-trigger | 设施 | 宿主通道 | AINDops面 | AINDops面 | N/A（宿主生命周期自管） | 宿主通道 | AINDops面 | 设施行（非 A 表对象）：rrule 定时投递为宿主原生能力；触发后「跑什么 / 是否跑」裁决恒在 AINDops；D-19 立项时裁决是否升格为 A 表对象 |
| subagent-orchestration | 设施 | 宿主通道 | 宿主通道 | N/A（产物入 git 归 commit / session 面） | N/A（宿主无子会话独立归档通道） | N/A（随编排生命周期） | N/A（编排受宿主语义约束） | 设施行（非 A 表对象）：编排树 / 消息 / fork 为宿主原生；子代理无独立归档通道——随父级联（F-138 / F-151 消费） |

## 四、非触达区（宿主无通道，逐行零例外确认）

机械执行恒在 AINDops 面（skill / entry / git）；宿主升级触达任一行时 [必须] 先扩 `inventory-contract.md` 能力登记表槽位，再把行移入触达区。

| 行 | 供给/创建 | 观测/盘点 | 固化裁决 | 归档/回收执行 | 时机触发 | 授权 | 例外注记 |
|---|---|---|---|---|---|---|---|
| source | AINDops面 | AINDops面 | AINDops面 | N/A（随 promote） | N/A | AINDops面 | 零例外确认 |
| compiled-output | AINDops面 | AINDops面 | N/A（构建即耗） | AINDops面（reclaim） | N/A | AINDops面 | 零例外确认 |
| build-artifact | AINDops面 | AINDops面 | N/A | AINDops面 | N/A | AINDops面 | 零例外确认 |
| image | AINDops面 | AINDops面 | N/A | AINDops面（测试 reclaim / 发布 keep） | N/A | AINDops面 | 零例外确认 |
| test-evidence | AINDops面 | AINDops面 | N/A（durable keep） | N/A | N/A | AINDops面 | 零例外确认 |
| commit | AINDops面 | AINDops面 | AINDops面（qualify） | N/A（promote 经 merge） | N/A | AINDops面 | 零例外确认 |
| remote-ref | AINDops面 | AINDops面 | N/A | AINDops面（merge 后 reclaim） | N/A | AINDops面 | 零例外确认 |
| master-commit | AINDops面 | AINDops面 | N/A | N/A（keep） | N/A | AINDops面 | 零例外确认 |
| release-artifact | N/A（发布能力未实现） | AINDops面 | N/A | N/A（keep） | N/A | N/A（manual 未实现） | 零例外确认 |
| target-worktree | AINDops面 | AINDops面 | N/A | AINDops面 | N/A | AINDops面 | 零例外确认（目标机面走入口 ssh，非宿主通道） |
| k8s-ns | AINDops面 | AINDops面 | N/A | AINDops面（recycle 四态） | N/A | AINDops面 | 零例外确认 |
| pod | AINDops面 | AINDops面 | N/A | AINDops面（随 ns 连带） | N/A | AINDops面 | 零例外确认 |
| job | AINDops面 | AINDops面 | N/A | AINDops面（收证即清） | N/A | AINDops面 | 零例外确认 |
| image-tag | AINDops面 | AINDops面 | N/A | AINDops面 | N/A | AINDops面 | 零例外确认 |
| build-cache | AINDops面 | AINDops面 | N/A | AINDops面（prune） | N/A | AINDops面 | 零例外确认 |
| active-change | AINDops面 | AINDops面 | AINDops面（propose / apply） | AINDops面（archive） | N/A | AINDops面 | 零例外确认 |
| archived-change | AINDops面 | AINDops面 | N/A | N/A（keep） | N/A | AINDops面 | 零例外确认 |
| iteration-docs | AINDops面 | AINDops面 | AINDops面（三件套起草 / 表态） | N/A（keep） | N/A | AINDops面 | 零例外确认 |
| report | AINDops面 | N/A | N/A | N/A（keep） | N/A | AINDops面 | 零例外确认 |
| ledger-entry | AINDops面 | AINDops面 | AINDops面（register / dispatch 治理线单写者） | AINDops面（close） | N/A | AINDops面 | 零例外确认 |
| requirement | AINDops面 | AINDops面 | AINDops面 | AINDops面（close） | N/A | AINDops面 | 零例外确认 |
| declaration | AINDops面 | AINDops面 | AINDops面 | N/A（keep） | N/A | AINDops面 | 零例外确认 |
| generated-file | AINDops面 | AINDops面 | N/A | AINDops面（sync reclaim） | N/A | AINDops面 | 零例外确认 |

## 五、能力槽位消费映射（指针，不复制）

槽位权威 = `./inventory-contract.md` §能力登记表（opencode / dsh）。本表消费点：

| 本表行.列 | 消费槽位 |
|---|---|
| session.观测/盘点 | `sessions`（dsh = 读 + 写）——事实权威落宿主会话目录 |
| session.归档/回收执行 | `session_archive`（见登记表对应列） |
| local-worktree / feature-branch.供给（双轨注记） | `worktrees` / `worktree_write`（建删槽位，见登记表对应列） |
| scheduled-trigger | `scheduled_trigger`（见登记表对应列） |
| subagent-orchestration | `subagent_orchestration`（见登记表对应列） |
| child-session.归档/回收执行 | `child_session_archive`——登记表该列 = N/A（能力缺失）；级联语义归 `./lifecycle-object-contract.md` §三 `cascade`，通道补齐归 F-138 |

槽位消费映射随治理轮复核：宿主升级 → 登记表收编槽位 → 本表行移动 / 格值升级，顺序不可逆（登记表先于本表）。

## 六、行集守卫义务

- 本表行集由 `skills/_shared/tests/check_host_boundary_rows.py` 守卫：对象行集 ≡ A 表 `object_type` 闭集（无预留白名单，`child-session` 已随 F-151 落为对象行）；设施行按 `种类=设施` 标注解析，不参与对象闭集比对。
- 改 A 表（增 / 删 / 改名 `object_type`）或改本表行集，[必须] 复跑守卫，红即停；`skills/` 改动后 [必须] 刷新副本并复跑 `check_skill_copy_sync.py`（副本同步见 `./docs/architecture/system-model.md` §4）。

## 变更记录

- 2026-11-23：初版（change `demarcate-host-native-boundary` / 台账 D-31，承接 `2026.11.23-session-lifecycle-boundary`）——动作级划线、三件套表头法、触达区 6 行（3 对象 + 1 预留 + 2 设施）、非触达区 23 行零例外、槽位消费映射与缺口发现（worktrees 建删 / schedule / subagent 编排未入登记表）、行集守卫义务。

- 2026-11-27：**槽位收编（4 列）**——登记表增 `worktree_write` / `scheduled_trigger` / `subagent_orchestration` / `child_session_archive` 四列，§五 两行缺口注记随之改为指向新列的指针（子会话通道单列一行，值为 N/A）；顺序按 §六「登记表先于本表」（change `declare-host-capability-slots` / F-160）。

- 2026-12-06：`child-session` 预留 → 对象行（供给 / 观测 / 固化 / 归档回收 / 时机 / 授权六列定稿，归档回收格记「N/A（随父级联）」）；§五 槽位映射行改写为 `child-session.归档/回收执行`；§六 摘除预留白名单（对象行集严格 ≡ A 表闭集）；行集守卫同步删白名单（change `model-child-session-lifecycle` / F-151）。

- 2026-12-06：`stash` 对象行落地（供给 `N/A（git 原生）` / 观测 `AINDops面` / 固化 `N/A` / 归档回收 `AINDops面` / 时机 `N/A（随盘点）` / 授权 `AINDops面`）；回收 = `git stash drop`（逐对象授权、丢件清单），可还原判据指针 `./safety-redlines.md` §三；行集严格闭集随 A 表扩到 28（change `add-stash-lifecycle-object` / F-70）。

**最后更新**：2026-12-10
**版本**：0.5
**相关文件**：`./lifecycle-object-contract.md`（对象语义权威）、`./inventory-contract.md`（能力槽位权威）、`./docs/architecture/compatibility.md` §4（人读入口）、`./skills/_shared/tests/check_host_boundary_rows.py`（行集守卫）
