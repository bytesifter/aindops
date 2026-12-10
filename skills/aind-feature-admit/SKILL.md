---
name: aind-feature-admit
version: 0.6.9
description: "master 侧准入收口（执行入口=master worktree，唯一合并 / 归档 / 收口主干结构的 skill）：对已准出、已推送的 feature 分支执行准入闭环——合并门禁判定（消费迭代三件套（技术方案阶段产出）与迭代分层证据（aind-feature-qualify 产出），计划表态 + G3）、feature→master 合并（--no-ff）、变更归档、master 收口提交与发布（仅本次产物）、master 集成验证（部署 master + 完整测试）。当需要把已准出分支并入主干并归档 change 时使用。反触发：feature 侧准出（走 aind-feature-qualify）、环境看管与游离态固化 + 会话回收（走 aind-env-tidy）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, openspec]
---

# aind-feature-admit 准入收口（执行入口=master worktree · 门禁 → 合并 → 归档 → 收口提交与发布 → 集成验证）

本 skill 是 master 侧**准入收口**的唯一入口，也是**唯一合并 / 归档 / 收口主干结构**的 skill（**证据类产物**由各产出 skill 各自提交推送，见 `./skills/_shared/references/base-definition.md` §二）：对已准出、已推送的 feature 分支执行「合并门禁 → feature→master 合并 → 归档 → 收口提交与发布 → master 集成验证」闭环。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = feature 分支（合并）、master（收口提交）、change（归档）。

**标准权威源**：`references/integration-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`./skills/_shared/worktree_merge_check.py`、`./skills/_shared/worktree_inventory.py`、`./skills/_shared/worktree_gate.py`、`./skills/_shared/worktree_classify.py`。

## 目标（终态，AI 判定）

master 已含该 feature；其 change 已归档（spec 并入主 spec）；已在目标测试环境完成集成验证；产出集成收口报告；本地产物已提交、（领先则）已发布。

## 执行入口


**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `admit` | 流程 | 交付 | gate→execute→destroy | master 已集成 | merge gate | evidence, verification, reclaim |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `profile` | 可选 | `delivery` | 枚举(见标准驱动) | skills/_shared/worktree_merge_check.py --profile | 取声明默认 |
| `only` | 可选 | 全部待合并对象 | 枚举(见标准驱动) | skills/_shared/worktree_merge_check.py --change | 取声明默认 |

- `profile`：验收档：`delivery` / `unit-only`
- `only`：只处理指定 change / 分支

- 当前机器取机器声明面（判据 `./norms/flow/AGENTS-deploy.md` §九）`<声明面根>/machines/active`；部署环境另取（项目 `deploy/envs/`；机器与环境是不同输入）；其余参数默认来源：**本次输入 > skill 默认**。
- `unit-only` 只放宽「证据强度」（见 `references/integration-standards.md`），[禁止] 放宽安全红线。


## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；主干**结构**变更（合并 / 归档 / 收口结构提交）只有本 skill 可写；证据类产物由各产出 skill 各自提交推送。
- 语义冲突 [禁止] 自动决定解法；收口提交范围见 `references/integration-standards.md` §六。
- 共享安全地板（目标机写操作分属 / 不可逆动作 / 删除判据）见 `./skills/_shared/references/safety-redlines.md`（正文唯一权威，本文件不复述）；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 需要做的事（义务）

- **[义务]** 表行插入 [禁止] 带前导 / 尾随空行、[禁止] 以「表尾 + 空行 + 标题」为插入锚；台账关闭归口动作写入后 [必须] 跑 `check_issue_ledger` / `check_demand_backlog` 复核。

- **[对象资格]** 合并对象须过入口资格判定（引擎 `eligibility`，判据 `./skills/_shared/references/gate-rubric.md` §一、编排 `./skills/_shared/references/closeout-orchestration.md` §一）：`no-closeout-object` -> 停（[禁止] 空跑；承载对象交 `aind-env-tidy`）；`evidence-refresh` -> 轻路径（同树重取证，T2 不重跑）；台账写产物经 feature 分支承载 -> 冲突即停，[禁止] 打包进合并。
- **[门禁]** 门禁三件套（执行入口 / 迭代↔change 双向一致 / 三件套齐备与对齐）按 `./skills/_shared/references/closeout-orchestration.md` §一 执行；本 skill 的入口值见「执行入口」章，合并门禁的计划表态 + G3 判据见 `references/integration-standards.md`。未过 → 记「未合并（原因）」，不合并。
- **[门禁]** 迭代 ↔ change 双向一致按 `./skills/_shared/references/closeout-orchestration.md` §一 第 3 项执行（一条分支可承载多个 change，无基数限制）；携带 change 集的取数口径见 `_shared/worktree_branch_changes.py`。不一致即记「未合并（原因）」，不合并。
- **[门禁]** 三件套与语义面在**准入时刻重判**并留痕（结论写入集成收口报告）——防准出后删文档的窗口；机械面与豁免口径见 `./skills/_shared/references/closeout-orchestration.md` §一，不齐备即记「未合并（原因）」。
- **[义务]** feature→master 合并（`--no-ff`，只本地）；冲突：机械自动解 / 语义停下交人。
- **[义务]** 合并后 [必须] 删除**本次的远端分支**（`git push origin --delete feature/<迭代>`），并把尖端 SHA 记入收口报告——远端删除不可回滚，SHA 是唯一还原线索；存量远端分支不在本步处理（走分支台账 + `aind-feature-discard` 授权回收）。
- **[义务]** 合并后回收获分支 **生命周期临时对象**：[必须] 按 `./skills/_shared/references/safety-redlines.md` §三 的**通道 1 / 通道 2** 执行（取证清单 `path | blob | proof` 落报告）；含**不可还原**内容的对象记异常、交 `aind-feature-discard` 甲档；对象 / 动作 / 阶段 owner 的唯一权威 = `./skills/_shared/references/lifecycle-object-contract.md` §二 / §三，四态账与 `path` / `proof` 投影 = `./skills/_shared/references/reclaim-contract.md` §二 / §三；本 skill 的**分属与顺序**（目标机工作树 / ns + 镜像 tag / Job 与 pod / 远端分支 / 会话归档 / 本地工作树与分支）见 `references/integration-standards.md` §五，本文件不复述分属。**会话（`host` 对象）由本 skill 端到端收口**：`archive_session` 直驱（传 `wait_cleanup_ms`，有界等待宿主 checkout 清理）→ 复核 `archivedSessionIds` → `cleanup` 四态如实入报告（只陈述状态，不当作工作树已删的证据）；宿主拒绝记「宿主拒绝」，无该工具记「通道不可用」并回退宿主 UI 交人。**本地工作树删除前置**：所属会话已归档或不存在才可删。未收敛项记原因并入报告「异常」，[必须] 交 `aind-feature-discard` **兜底**（乙档 / 丙档）。
- **[义务]** 长动作（`build` / `up` / `warm` / 分钟级 `test`）按 `./skills/_shared/references/closeout-orchestration.md` §二 的三件顺序执行；本 skill 的 T2 序列见 `references/integration-standards.md` §八。
- **[义务]** 内容面审计路由按 `./skills/_shared/references/closeout-orchestration.md` §三 在准入时刻执行；结论写入集成收口报告「内容面审计」小节。
- **[义务]** 归档资格【合并后复判】+ 归档。
- **[义务][非门禁] 台账关闭归口**：归档完成后按承接反查本迭代的台账项（`承接:` 的迭代段 = 本迭代），**存在时**逐条经 `ledger.py append` 落 `close` 事件（payload = 一句话 / 关闭依据 / 关闭日；映射见 ledger-standards §十）移入索引段（依据 = change 名 + merge SHA + 归档路径 + 关闭日），幂等（无匹配行即跳过）；append 即自动提交推送（committer = ledger CLI；推送失败记 `deferred`、不阻断本步，语义见标准 §9.1-4），[禁止] 直接编辑投影 md；台账**不存在**承接行时本步不执行、也不阻断收口（台账不是准出 / 准入的必选项）。判据指针 `./skills/aind-workitem-register/references/ledger-standards.md` §五 / §九 / §十。
- **[义务]** 收口提交与发布（提交范围 / 超范围停下 / 发布判据见 `references/integration-standards.md` §七，不复述）。
- **[义务][非门禁]** 经标准入口对 master 做集成验证（T2）：在**本轮独立 detached 工作树** `~/.aindops/worktrees/<project>/master-t2-<YYYYmmdd-HHMMSS>`（@ `origin/master`）内执行，[禁止] 复用共享 master worktree——隔离、序列、`EV_ROOT` 固定与「证据入库前复跑门禁」见 `references/integration-standards.md` §8.1 / §8.2 / §8.3（执行偏序按 `./skills/_shared/references/verification-pipeline.md`）；覆盖强度按 profile，不继承 feature 计划的 `not_needed`（§3.1）。未就绪处置见 `./norms/flow/AGENTS-deploy.md` §七（提示 + 环境层证据记 `not_executed`，不阻断收口）。

## 停止（目标塌）

非 master / 语义冲突交人 / git 写失败（merge / push / commit）/ 合并形态异常（`worktree_merge_form` 判 `bypassed` / `invalid` / 退出 2）。其余失败记账 + 继续。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

- 本 skill 专属（合并门禁的计划表态 / G3、合并、归档、收口提交与发布、master 集成验证、报告）[必须] 运行时引用 `references/integration-standards.md`（skill 内部唯一权威）。
- 文档层分工见 `./skills/_shared/references/closeout-orchestration.md` §四。
- 归档钩子遵循 `./norms/flow/AGENTS-workbench.md` §三；测试证据遵循 `./norms/core/AGENTS-test.md` §三。

## 反触发

- feature 侧准出 / 固化 / 推送 → `aind-feature-qualify`，不在本 skill 范围。
- 在途迭代主动放弃 / 撤销承接（未进合并门禁）→ `aind-feature-abandon`，不在本 skill 范围。
- 环境看管 / 游离态固化 / 清理回收 / 会话回收 → `aind-env-tidy`，不在本 skill 范围。
- 普通 git 操作（改文件、rebase 等）不涉及准入收口 → 不触发本 skill。

## 与共享模块的协作边界

- 与共享模块的分工矩阵见 `./skills/_shared/references/closeout-orchestration.md` §五；本 skill 专属引擎 = `./skills/_shared/worktree_merge_check.py`（门禁机械判定）、`./skills/_shared/worktree_gate.py`（G1 入口门禁）、`./skills/_shared/worktree_inventory.py` / `worktree_classify.py`（盘点，只读）。
- 门禁判定 = 引擎确定性结论 + AI 层语义判定；本 skill 负责编排、合并、归档、收口提交与发布、报告。
