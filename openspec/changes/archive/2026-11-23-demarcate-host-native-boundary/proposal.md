# Proposal：环境环治理语义与宿主原生能力边界显式重划（宿主边界表随包契约化）

## Why

环境环的治理语义与宿主原生能力的边界只有一行「模型 / 工具：宿主所有，AndOps 不拥有」（`docs/architecture/compatibility.md:75`），无对象级边界判据。由此三类失配已有台账行在案：

- **事实权威错位**：归属判定拿引擎派生事实（worktree 注册表 / projcache 折叠）当权威，宿主会话目录才是活事实——已致「树已删、会话成幽灵」存量 5 条，删除前置「会话已归档或不存在」被失真判定满足（F-95，F-52 同族复发）。
- **通道与模型缺口**：宿主子代理会话无独立归档通道，A 表 `session` 只认 top-level，12 条闲置子会话在 C 表压成一行 `session ×12`，「一行一对象」失效（F-151；F-138 为通道侧症状）。
- **触发面悬置**：会话回收判定是 tidy 运行时单次快照，过线对象无人负责触发，积压成结构性保证（D-19）。

同时宿主已有的机械能力被重复建模：B 表 `supply-worktree`（executor=git）与宿主 `create_worktree` 并存，无一处「对象 × 动作 × 归属」总表可引用。每轮治理靠临场裁量，宿主能力每次升级都要被动重对一次。本 change 是 D-19 / F-151 / F-95 的共同前置（台账 D-31 行：回写三者前置），先行落地为其提供裁决词汇。

## What Changes

- **新增随包契约** `skills/_shared/references/host-boundary.md`：
  - **宿主边界表**：行集 ≡ `lifecycle-object-contract.md` A 表全部 `object_type`（全量覆盖，行集由守卫断言同步）；分区呈现——宿主触达区（local-worktree / feature-branch / session top-level / child-session / scheduled-trigger / subagent 编排）逐格推敲，非触达区（k8s-ns / 镜像 / job / 台账行等）逐行确认零例外。
  - **六列动作类别**：供给/创建 · 观测/盘点 · 固化裁决 · 归档/回收执行 · 时机触发 · 授权。
  - **三件套表头法默认值**（一次声明全表生效，人只写例外格）：判定权 = AndOps（何时做 / 凭何证据 / 是否允许）；执行权 = 按格子归属（宿主通道 / 协作 → 宿主，AndOps 裁决 → skill / entry / git）；事实权威 = 宿主（凡宿主有此事实面；引擎派生只是缓存，失配以宿主为准 + 逐对象记因）；失败态 = 通道类 `blocked-host`、裁决类 `blocked`（带原因）。
  - **宿主能力槽位消费映射**：以指针消费 `inventory-contract.md` 能力登记表（能不能做的唯一权威，[禁止] 复述槽位清单），映射本表消费点并登记**缺口发现**（worktrees 建删 / 定时触发 / 子代理编排 / 子会话归档通道未入登记表）；随治理轮复核收编。
- **compatibility.md §4「模型 / 工具」行展开**：指针指向边界表 + 触达区摘要（架构叙事人读入口留在原处，全量表不内嵌）。
- **lifecycle-object-contract.md 指针回写**：A 表 `authority` 列、B 表 `executor` 列增边界表 §锚引用，不复制正文（单一权威，`AGENTS.md` §六.7）。
- **分工声明入表**：边界表只裁「谁管什么」；策略参数（`idle_days` 过线即收 vs 阈值、子会话三型细分等）归各 change 自身 design，[禁止] 进表——防止边界表退化成配置文件。

## Capabilities

本仓不设 specs（`AGENTS.md` §六.9：openspec/ 仅变更工作台，能力行为归 `skills/` 随包文件）；本 change 改契约与文档面，无 spec 级行为声明，`skip_specs: true`（随包先例同款，见 `openspec/changes/archive/2026-11-22-make-fingerprint-scheme-comparable/.openspec.yaml`）。

## Impact

- **标准（新增）**：`skills/_shared/references/host-boundary.md`——权威源在根 `skills/`（随包分发源）；副本 `.dsh/skills/` 经 copy-sync 同步，`check_skill_copy_sync` 守卫须绿。
- **标准（修改）**：`skills/_shared/references/lifecycle-object-contract.md`（A 表 `authority` / B 表 `executor` 指针列）；`check_lifecycle_object_list.py` 既有断言不破坏（object_type 闭集不变，仅加指针注记）。
- **文档**：`docs/architecture/compatibility.md` §4（「模型 / 工具」行展开为指针 + 摘要）。
- **测试（待 design 裁决）**：`skills/_shared/tests/` 可增「边界表行集 ≡ A 表行集」守卫断言；若立，随本 change 实现，若裁剪则记记因。
- **下游消费**（本批后续 change，均引用本表词汇）：`fix-worktree-session-attribution`（F-95：事实权威对拍口径）、`model-child-session-lifecycle`（F-151：child-session 行模型与 blocked-host 退化）、`add-session-reclaim-trigger`（D-19：时机触发格从 N/A 变协作）。
- **台账**：D-31（本批已锁定，承接 `2026.11.23-session-lifecycle-boundary/session-lifecycle-boundary/feature/session-lifecycle-boundary`）。
- **风险**：本 change 是裁决词汇的唯一权威锚——A/B 表与下游三 change 的 design 全部引用它；若本 change 延后，下游裁决无锚。顺序约束：D-31 先行，F-95 / F-151 / D-19 依边界词汇展开。
