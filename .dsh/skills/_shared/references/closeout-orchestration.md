<!-- andops:snapshot from norms/core/closeout-orchestration.md @ e6b8290bb1c3 -->
﻿# 收口链编排事实（closeout-orchestration）
> 类型：**契约**

本文件承载**四个收口 skill**（`aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`）共用的**编排事实**：它们检查什么、按什么顺序驱动、把结论写到哪。各 `SKILL.md` 只留一行钩子 + §锚指向本文件对应段，[禁止] 复制本文正文。

> 引用基准：AINDops 仓库根（`./norms/...` 按仓库根解析）。

**边界**：本文件只收**跨 skill 编排事实**。安全地板不在此列——永久安全约束的唯一正文仍是 `./safety-redlines.md`（本文件只留指针）；各 skill 的专属行为标准仍在各自 `references/`；判据正文仍在 `norms/` 与 `_shared/references/` 的各契约。本文件 [禁止] 出现任何「固定条数」作为判据。

## 一、门禁三件套

每个收口 skill 在动手前按本节判定「能不能往下走」，三件逐项 fail-closed：

1. **执行入口门禁**：入口不符即停，[禁止] 换入口重试。入口归属的唯一权威见 `./safety-redlines.md` §一。
2. **改动 / 对象门槛（入口资格三结局）**：判据 = 引擎 `closeout_eligibility`，结局三态——`eligible` 走原闭环；`evidence-refresh` 走轻路径（同树重取证，不重走全层、T2 不重跑，结论记 `refreshed` 并留痕原 / 新指纹）；`no-closeout-object` 停在原地（承载对象交 `aind-env-tidy`，[禁止] 本 skill 自行删除）。fail-closed 默认 = `eligible`（任一条件不可判不判成不达标），[禁止] 空跑。台账写产物（`dev-notes/issues.md` / `backlog.md` / `milestones.md`）经 feature 分支承载 = 冲突，[禁止] 打包进合并，[必须] 回 master 侧独立提交。
3. **迭代 ↔ change 双向一致 + 三件套齐备**：判据 = 携带 change 集 [必须] 被被触碰迭代的 `**change 清单**` 声明，且清单成员 [必须] 都在携带集内；三件套（`requirements.md` / `design.md` / `test-plan.md`）存在且结构 ⊇ 模板骨架、互引可检。判据指针：`./norms/flow/AGENTS-workbench.md` §六「迭代与 change 的关系」、`./norms/core/AGENTS-docs.md` §1.8「迭代三件套齐备与对齐」；机械面由 `./skills/_shared/worktree_merge_check.py` 的 `iteration_binding` / `docs_triad` 判定块承担，语义面由 `aind-feature-assess` 产出 findings。本文件不复述判据。

**豁免**：纯文档迭代（页脚声明 `**形态**：纯文档` 且引擎机械复核本轮 diff ⊆ 白名单通过）→ `docs_triad` 全 `exempt`、三件套与测试计划义务整体豁免；未声明 / 取值未知 / 复核未通过 → 从严照旧阻断。判据指针见 `./norms/core/AGENTS-docs.md` §1.8。

**失败处置**：门禁不过 → 记「未通过（原因）」并停该对象；[禁止] 以「部分通过」推进，[禁止] 把未通过对象递给下一个 skill 兜底。

## 二、长动作异步

长动作（`build` / `up` / `warm` 与预计分钟级的 `test`）[必须] 走三件顺序，缺一不可：

1. **取句柄**：入口 `--async` 形态（`test --async` / `build --async`）拿句柄；
2. **轮询**：`wait --job <句柄>`，burst 可多轮，按 `./norms/flow/AGENTS-deploy.md` 的长动作义务向会话转述存活与阶段；
3. **收证**：wait 终态后 [必须] 经 `test --collect --job <句柄>` 收证再推进——Job Failed 也要收证（失败现场证据价值最高）。

**判定口径**：阶段结论只读 `summary.json`，[禁止] 以 wait 的退出码作测试结论；[禁止] 同步阻塞等待长动作；[禁止] skill 自起后台进程（句柄与 collector 归入口）。执行顺序与前置闭包见 `./verification-pipeline.md`。

## 三、内容面审计路由

迭代页脚 `**内容面**` 决定要调哪个审计能力（缺省按 `code`）：

| 取值 | 审计能力 |
|------|----------|
| `code` | 无独立审计面（按 `norms/team/AGENTS-code.md` 的既有纪律）；本轮机器判定按「不适用（无 audit 面）」记，口径以 `./gate-rubric.md` 为准 |
| `implementation` | `aind-implementation-audit`（对照真实代码与设计声明的自洽性） |
| `upstream` | `aind-upstream-audit`（change 对上游设计的细化链完整性） |
| `article` | `aind-article-validate` |
| `norm` | `aind-norm-audit` |
| `design` | `aind-design-audit` |
| `mixed` | 按命中面逐个调用 |

[必须] 结论（findings / 判定板摘要 + 报告路径）写入本轮报告「内容面审计」小节，[禁止] 调而不记。**本表是 `**内容面**` 取值闭集与审计路由的唯一权威**；迭代页脚的声明义务与审计编排前置见 `./norms/core/AGENTS-docs.md` §1.8（该处只声明「要写」与调用时机，不复述本表取值）。

**排除留痕**：上表任一取值若经评审决定**不纳入**路由，[必须] 在本节写明排除理由与可判定的复议触发点；[禁止] 以沉默（表中无该行）表达「不需要」——缺项与本轮尚未接线的状态无法区分，等于让审计义务落空。

## 四、标准驱动

受控文档按职责分工，**同一主题只有一个正文权威**：

| 文档层 | 管什么 | 判据样例 |
|--------|--------|----------|
| 各 `SKILL.md` | **编排**：执行入口、入参、停止纪律、反触发、本 skill 独有红线 | 本文件各 § |
| `<skill>/references/<标准>.md` | 该 skill 的**专属行为标准** | 各 skill 的 standards 文件 |
| `_shared/references/*-contract.md` | **跨 skill 契约**（盘点 / 门禁 / 处置 / 回收 / 生命周期） | `inventory-contract` / `reclaim-contract` / `lifecycle-object-contract` |
| `norms/AGENTS-*.md` | **团队规范**（跨项目，随包分发） | 语言 / 项目类型 / 代码 / 测试 / 文档 / 部署 |
| `_shared/*.py` | **判定引擎**（只读、确定性） | `worktree_inventory` / `worktree_merge_check` / `worktree_classify` |

**纪律**：
- skill 标准 [禁止] 复述规范正文（判据 `./norms/core/AGENTS-skill.md` §四），只写编排与指针；
- 引用其他规范用相对路径 + `§x.y` 锚（`./norms/core/AGENTS-writing.md`）；
- 引用基准恒为 AINDops 仓库根（`norms/...` 按仓库根解析）；
- 可迭代默认值走 `./norms/agents-defaults.yaml`，[禁止] 在标准里写死。

## 五、与共享模块的协作边界

四个 skill 与 `_shared/` 的分工是不变量：**引擎只判定，skill 编排与执行写操作**，互不越界。

| 组件 | 职责 | 边界 |
|------|------|------|
| `./skills/_shared/worktree_inventory.py` | 盘点采集（四类对象 + 关联 + 扩展字段） | 唯一数据面；[禁止] 另写采集 |
| `./skills/_shared/worktree_gate.py` | 执行入口门禁（G1） | 只读判定；拒绝时不绕行 |
| `./skills/_shared/worktree_classify.py` | 处置分类（solidify / cleanup / recycle / keep / stuck） | 只出状态与归属；[禁止] 引擎内动作 |
| `./skills/_shared/worktree_merge_check.py` | 准入准出机械判定（三件套 / 门禁 / 证据） | 机械结论 AI 不覆盖；存疑上送人 |
| `./skills/_shared/worktree_branch_changes.py` | change ↔ 分支携带集 | 口径单一权威 |
| `./*-contract.md` | 契约正文 | 消费方只指针，不复述 |

**跨 skill 分工**（对象归属的唯一权威见 `./lifecycle-object-contract.md` §二 / §三）：
- `aind-feature-qualify`：feature 侧执行 `qualify` 阶段动作（commit / build / test / collect / push），[禁止] 回收；
- `aind-feature-admit`：master 侧执行 `admit` 阶段动作（gate / merge / archive / promote / reclaim / handoff），[禁止] 把本轮对象推给别人；
- `aind-env-tidy`：`tidy` 阶段 `audit` 与 `archive-session`，只读代码对象，[禁止] 发起 git 写动作或入口回收动词；
- `aind-feature-discard`：`discard` 阶段 `delete`（经人授权），[禁止] 碰 `durable` / `released`。

同一对象同一时刻只有一个 owner；上游 skill 未收口的对象记「未收口（原因）」，[禁止] 接管。

**最后更新**：2026-12-10
**版本**：0.4
**相关文件**：`./safety-redlines.md`（安全地板，唯一正文）、`./base-definition.md`（运行时裁决基础）、`./lifecycle-object-contract.md`（对象 / 动作 / 阶段 owner）、`./verification-pipeline.md`（测试执行偏序）、`./inventory-contract.md`（盘点契约）
