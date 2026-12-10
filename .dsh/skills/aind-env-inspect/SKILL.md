---
name: aind-env-inspect
version: 0.1.4
description: "项目级环境巡检（只读，执行入口=master worktree）：以项目（宿主源链解析的 projectID）为锚盘点 openspec change / 本地 worktree / 功能分支 / 会话，复核对账集群侧派生残留（ns / 镜像）与应用制品占用，产出治理报告与回收候选清单；不动手——不固化 / 不清理 / 不回收 / 不归档。当用户要求盘点环境、看清在途与残留、出回收候选清单时使用。反触发：执行看管与游离态固化（走 aind-env-tidy）、受控废弃与删除（走 aind-feature-discard）、feature 侧准出（走 aind-feature-qualify）、合并收口（走 aind-feature-admit）。"
metadata:
  requires:
    bins: [git, python, opencode, openspec]
---

# aind-env-inspect 环境巡检（只读 · 执行入口=master）

本 skill 是**环境盘点的只读半边**：盘点项目关联的四类对象（change / worktree / 分支 / 会话）与目标机派生残留（ns / 镜像），产出治理报告与候选清单，供 `aind-env-tidy`（执行看管）与 `aind-feature-discard`（受控废弃）消费。它**不动手**：不固化、不清理、不回收、不归档。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = 项目全部本地工作树 / 分支 / 会话（只读，`git -C <目录>` 定向）与目标机分支派生对象（只读；形态判据 `./norms/flow/AGENTS-deploy.md` §四）。

**标准权威源**：`references/inspection-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`./skills/_shared/`（inventory / gate / classify，均只读判定）。

## 目标（终态，AI 判定）

一份已提交的治理报告，含：总览、清理审计候选（逐条带尖端 SHA）、派生残留（无主）、应用制品 / 缓存占用建议、会话闲置清单；**无任何写动作**。

## 执行入口


**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `inspect` | 能力 | 环境 | observe→assess | — | — | report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `idle_days` | 可选 | 本次输入 > 项目声明 > 兜底 2 | 天数 | skills/_shared/worktree_classify.py --idle-days | 取声明默认 |
| `recycle_scope` | 可选 | 见 `references/inspection-standards.md` | 枚举(见标准驱动) | 不适用（无引擎消费面） | 取声明默认 |

- `idle_days`：会话闲置阈值（天）
- `recycle_scope`：巡检范围（会话 / 沙箱 / 分支 / 制品）

- 当前机器取机器声明面（判据 `./norms/flow/AGENTS-deploy.md` §九）`<声明面根>/machines/active`；其余参数默认来源：**本次输入 > 项目声明 > skill 兜底**。
- `idle_days` 解析链：**本次输入 > `<声明面根>/aindops.yaml` 的 `skills.aind-env-tidy.idle_days` > 兜底 `2`**；解析后 [必须] 以 `--idle-days` 传入 `./skills/_shared/`（classify / gate 均必传）。闲置时长按宿主源链换算（opencode `time_updated` / dsh 会话文件 mtime）。


## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；[禁止] 合并、归档、M 链收口（归 `aind-feature-admit`）。
- **只读**：[禁止] 任何 git 写动作（`branch -d` / `-D` / `worktree remove` / `--force`）、[禁止] 入口回收动词、[禁止] 会话归档 / 删除、[禁止] 直连集群执行变更。
- 报告 [必须] 在结论前先落盘（总览先于明细），运行末提交并推送（见 `references/inspection-standards.md` §八）。
- 共享安全地板（目标机只读条款 / 不可逆动作）见 `./skills/_shared/references/safety-redlines.md`（正文唯一权威，本文件不复述）。

## 需要做的事（义务）

- **[门禁]** 执行入口按 `./skills/_shared/references/safety-redlines.md` §一 全 skill 权威表执行（锚点域 `governance`；三件套 / 迭代绑定项不适用：环境巡检不判定交付完整性）。
- **[义务]** 盘点读取 [必须] 委托 `aind-worktree-audit`（**复用优先、缺失自跑并记因**）：按目录名排序取最近一份 `dev-notes/analysis/<YYYYMMDD>-worktree-audit-*/report.md`（头部标识校验，[禁止] 用 mtime）→ 命中记 `inventory_source=reuse:<路径>`；未命中则自跑 `./skills/_shared/worktree_inventory.py` 并记 `inventory_source=self-run:<原因>`。**自跑可收窄**（点名 / 过滤盘点）时 [必须] 同段记 `inventory_scope`（值 = 索引摘要的 `filter` 面），收窄结论 [禁止] 冒充全量口径（契约见 `./skills/_shared/references/inventory-contract.md`「范围过滤与分片输出」§消费侧分工）。取数口径见 `references/inspection-standards.md` §四 / §八。
- **[义务]** 报告**总览节**先落盘，再写明细。
- **[义务]** **清理审计（只读）**：核查 `aind-feature-admit` 合并后应删的本地工作树 / 分支、目标机工作树、`ns` / 镜像 tag 是否真收敛（判据与四态账的唯一权威 = `./skills/_shared/references/reclaim-contract.md` §二）；残留 [必须] 落报告稳定小节 `## 已合并载体残留（无主）`（逐条带尖端 SHA）与 `## 派生残留（无主）`。
- **[义务]** **孤儿记录对账**：处置盘点产出的 `orphan_records`（宿主注册表记录在、git 无）——只标注空且非活跃 / 当前会话落点，**不清空壳**；被引用 / 非空 → 保留标注。宿主无注册表（`worktree_source=git`）→ E3 记 `N/A`。
- **[义务]** **会话闲置清单**：按 `idle_days` 列出于阈值会话（只列不归档），标注「可归档（代码工作已入 git）/**不可归档**（有运行中工作）」。
- **[义务]** **集群侧派生残留对账**：环境层适用时（`env` 非 `skip`），[必须] 只读枚举目标机集群 ns（归属标注 × 分支台账判主），残留入报告稳定小节 `## 派生残留（无主）`；观测不可达 → 记「未观测（原因）」进「要点」。
- **[义务]** **应用制品 / 缓存占用分析**：合并机器岗 registry 占用画像与本 skill 分支台账，产出「应用制品 / 缓存占用（建议清理 · 人工确认）」报告节；本 skill **不执行清理**。
- **[义务]** 结果节补落同一报告；运行末以显式路径提交并推送。

## 停止（目标塌）

非 master（门禁）→ 停；标准未覆盖某对象 → 停、不臆断；只读取数不可达且不可降级 → 记「未观测（原因）」；调用者显式中断。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

- 本 skill 专属（盘点复用口径、清理审计、孤儿对账、会话闲置口径、派生残留、制品占用、报告要求）[必须] 运行时引用 `references/inspection-standards.md`（skill 内部唯一权威）。
- 文档层分工见 `./skills/_shared/references/closeout-orchestration.md` §四。
- 生命周期契约 [必须] 运行时引用 `./skills/_shared/references/lifecycle-object-contract.md`（A/B/C 唯一权威）：本 skill 只读 C 实例表，[禁止] 接管 owner。

## 反触发

- 执行看管 / 游离态固化 / 会话归档 / 回收 → `aind-env-tidy`，不在本 skill 范围。
- 受控废弃 / 删除 / 远端删除 → `aind-feature-discard`。
- feature 侧准出与固化 → `aind-feature-qualify`；合并 / 归档 → `aind-feature-admit`。
- 普通 git 操作不涉及环境巡检 → 不触发本 skill。

## 与共享模块的协作边界

- 与共享模块的分工矩阵见 `./skills/_shared/references/closeout-orchestration.md` §五；盘点 / 门禁 / 分类判定全部经 `./skills/_shared/` 模块执行（只读），本 skill 负责编排与报告。
- 契约文档：`./skills/_shared/references/`（inventory / gate / classify-contract / reclaim-contract）；宿主能力判据 [必须] 指针引用 `./skills/_shared/references/inventory-contract.md` 的能力登记表。
