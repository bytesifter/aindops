# Design

## Context

治理 skill 现状：`inventory.changes` 已含 change 的 `name/status`（`openspec list --json`），`correlations.change_to_branch` 已建 change↔分支映射，分支合并状态 `merged_to_master` 已由 inventory 探测——归档判定所需数据全部现成，无需新增数据源。归档规范 `AGENTS-openspec.md` §二 定义归档前 5 项钩子检查、§五 要求归档在 master 分支执行，治理门禁 G1（master 执行入口）天然满足 §五。动机见 proposal.md - Why。

约束现状（已核实）：
- 归档是写操作：`openspec archive <change>` 将 change 目录移入 `archive/` 并合并 spec delta 进主 spec，产生 master 工作区改动
- 「master 工作区提交」M 链（master-worktree-commit change 已落地）提供收口提交能力，归档产物可自然纳入
- `openspec archive` 自身会校验任务完成度（实测：归档时提示 incomplete tasks 并需确认）——治理引用 openspec 原生流程，不重复实现任务检查

## Goals / Non-Goals

**Goals:**
- 治理在 master 执行时自动发现 complete + 分支已合并的 change 并归档，change 生命周期在治理内闭环
- 归档走 openspec 原生流程（5 项前置检查 + `openspec archive`），治理只负责发现与门控，不复制 openspec 逻辑
- 归档产物（change 移动 + spec 合并）随 master 提交链收口入库

**Non-Goals:**
- 不实现 openspec 内置 skill 的归档逻辑（任务完成检查、spec 合并算法均属 openspec 原生能力，治理引用钩子表即可）
- 不处理归档的 spec 合并细节（openspec archive 内置）
- 不改 change 状态机（in-progress/complete/archived 语义由 openspec 定义）
- 不把「change 归档」作为独立 skill，仅扩展 and-worktree-governance

## Decisions

### D1 归档判定位置：classify 增强 vs skill 编排

- **判定**（complete + 分支已合并）在 classify 输出 change 对象的归档标注（`archive_ready` 布尔 + reason），skill 据此执行
- **执行**（5 项检查 + `openspec archive`）在 skill 编排层，作为 Step 5 固化链之前的独立子步骤

**理由**：判定数据（changes/分支合并）集中在 inventory，classify 已有项目级门控逻辑（如 master 提交锚点判定），归档判定同源复用最自然；执行是 openspec 命令编排，属 skill 职责（与「skill 负责编排、共享模块只读判定」的既有边界一致）。

**备选**：判定全放 skill 层——否决，判定逻辑分散，且 classify 的 objects 是项目总览的数据源，归档标注应在总览可见。

### D2 归档与 master 提交链的时序

```
Step 4 总览（含 archive_ready 标注）
   |
Step 5a 归档（对每个 archive_ready 的 change）
   |  openspec archive <change>（先 5 项前置检查，master 项由门禁天然满足）
   |  失败 -> 停下报告，进入异常
   v
Step 5b 固化链（游离/feature 落分支，既有逻辑不变）
   |
Step 5c master 提交（M 链）：归档产物 + 治理报告随 M 链收口
   |
Step 6 清理 -> Step 7 报告
```

- 归档在 M 链**之前**执行，使归档产物（change 移入 archive、spec 合并）进入 `git add -A` 范围随 M 链提交
- 归档与 master 提交共享同一触发窗口：归档完成后重新盘点确认状态变化（复用 Step 6 的「重新盘点」机制）

### D3 归档前置 5 项检查的落点

5 项检查（三类任务完成 / 文档验证 / config.yaml 目录一致 / config.yaml 协议技术栈一致 / master 分支）全部引用 `AGENTS-openspec.md` §二 归档钩子表，治理侧不复制检查正文（§六.7 主题单一权威）。

- **master 分支项**：治理门禁 G1 天然满足（已在 master worktree 执行）
- **其余 4 项**：skill 在 `openspec archive` 前按钩子表逐项核验（读取对应规范 §x.y 的执行判据），未过即停
- `openspec archive` 自身的任务完成校验作为兜底，治理不重复实现

### D4 分支未合并 change 的处置

change complete + 关联分支未合并 → 不归档，标 `pending_merge`（与既有未合并分支处置一致），总览与报告标注「待合并（建议交审核）」。归档等待分支合入 master 后由下次治理执行。

### D5 归档失败即停（沿用停止纪律）

5 项前置检查未过或 `openspec archive` 报错 → 停下报告（记录未过项/错误），进入「异常」小节，SHALL NOT 跳过检查强行归档。与既有 git 拒绝即停语义一致。

## Risks / Trade-offs

- **[风险] 治理自动归档改变 change 状态，误归档活跃 change** → 缓解：触发条件双重门控（complete + 分支已合并/无分支），in-progress 一律不归档；归档走 openspec 原生校验（任务完成检查）作第二道防线
- **[风险] 归档在游离态 worktree 上执行**（openspec root 解析到非 master worktree）→ 缓解：治理门禁 G1 已强制 master 执行入口，非 master 会话直接拒绝；本 change 归档复用同一门禁
- **[风险] 归档产物与 master 提交链的时序耦合**（归档未提交就中断）→ 缓解：归档先于 M 链执行，中断时报告异常并保留归档现场（change 已在 archive/ 或 spec 已合并），下次治理重新盘点可见
- **[风险] 归档的 spec 合并与分支上未合入的代码产生内容分叉** → 缓解：D4 分支未合并不归档，仅已合并分支归档，杜绝「归档后分支再合入导致重复/冲突」
- **[风险] 5 项检查在治理内逐项核验增加复杂度** → 缓解：只引用钩子表不复制正文，核验以「读对应规范判据 + 判定」实现，与既有规范抽取模式（norm-extraction.md）一致

## Migration Plan

apply 顺序：spec delta → classify 增加归档标注（`archive_ready`）→ classify-contract 同步 → SKILL.md 新增 Step 5a 归档子步骤（5 项检查 + openspec archive）+ Step 5c 时序调整 → 治理规范 §三 归档口径 → report-template 归档小节。全部为既有文件增量修改，git 可回滚。

## Open Questions

- `openspec archive` 在治理自动执行时的交互确认（实测需 `-y` 跳过确认）：治理调用时是否固定 `-y`，或保留交互由调用者确认——纯执行参数，可延后定
- 归档后是否立即清理已归档 change 的关联分支（若分支已合并，归档后即满足代码终端态）——现有清理机制（cleanup）已覆盖，是否需在归档后强制触发一次重新判定，可延后
