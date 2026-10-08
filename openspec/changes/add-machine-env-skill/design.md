# Design

> 重基说明：本 design 已按 **`AGENTS-deploy.md` v2.0**（change `deploy-target-local-git-supply` 于 2026-10-08 合入）重写，并落 **B 裁决**（环境初始化归 `and-machine`）。原 v1.x 口径的两入口 / `provision` 模型已作废。

## Context

见 `proposal.md - Why`。现状约束（已核实，**以 v2.0 为基点**）：

- **规范基点 = `AGENTS-deploy.md` v2.0**：划分轴为**操作类型**——**git 归 skill**（base clone / `fetch` / worktree 建删 / 清单）、**runtime 归入口**（`build` / `up` / ns / 镜像 tag / 就绪·冒烟 / `recycle`）。入口**在目标机本地执行**（迭代分支 worktree 内）；入口动词终集 = `build / up / check / smoke / recycle`；`provision` 退场；安全红线 v1.3 允许 skill 直驱目标机 **git**、仍禁**非 git 文件 / 容器 / 集群**。
- **v2.0 未分离的一处**：**环境初始化**（机器供给：runtime/registry/k8s/监控/buildkit/基础镜像）在 v2.0 被顺笔归入"runtime 归入口"（`§二`/`§六` + 安全红线 `§二`），但该 change 的 **design D1 并未把它列进 runtime**——故属**未裁**而非定论。本 change 落 **B**：把它划给 `and-machine`。
- 机器域实现两处：`myagent/deploy/env-prep + env-config` 与 `ops-tools/k8s`（前者是后者的 fork 修订版）。
- `#1 rename-seed-to-branch` 已在 **v2.0 上重放**（把手统一为"分支"）。
- skill 行为契约 spec 为指针式；`andops-cli` 契约以 `skills/` 为唯一权威、对全部 `and-*` 生成 command 并拷贝副本。

## Goals / Non-Goals

**Goals:**

- 把**机器供给（环境初始化）/ 修复 / 回收**提为**公共层专属**能力（一个 skill），回收**显式、用户输入驱动**。
- 在 v2.0 的 git/runtime 轴之上，明确**机器供给**这一段的归属与协调顺序。
- 让"机器清单与供给参数"有唯一声明落点（项目无关）。
- 支持 CLI 的"仅本仓 skill"。

**Non-Goals:**

- 不改 `myagent/deploy`（外仓，另 change）。
- 不设计生产部署、多机编排。
- 不在本 change 迁移 `ops-tools/k8s`（其去重记 Open Questions）。
- 不实现自动化回收；不改 v2.0 的 git/runtime 轴本身（只在 §二/§六/红线 §二 补机器供给一段）。

## Decisions

### D1 承载 = 公共层专属 skill（实现体）

机器域能力落一个 `and-*` skill（暂定名 `and-machine`），**脚本随 skill 目录**（`SKILL.md` 薄 ≤500 行；脚本为 L3 文件）。该 skill **仅 andops 安装/使用**，其他项目不可用。这使机器域有唯一物理家，且不与 v2.0 的"git 归 skill / runtime 归入口"冲突——本 skill 承担的是**第三段：机器供给与回收**。

### D2 能力面（机器供给 / 修复 / 回收）

- **机器供给（环境初始化）**：runtime + registry → k8s 集群 → 集群验证 → 监控 → buildkit → age → 基础镜像 seed。
- **修复**：制品归位补齐 → 集群重建 → 自启保证（`kubelet enable`）→ 就绪判定。
- **回收**（显式）：集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收。

### D3 三段分工与协调顺序

```
目标机上的东西                              归谁                     来源
----------------------------------------   ----------------------   ---------------
git（base clone / fetch / worktree 建删）    项目侧 skill（三件套）     v2.0 已定
应用 runtime（build/up/ns/tag/check/smoke/
              recycle ns+tag）              项目入口 deploy/deploy.sh  v2.0 已定
机器供给（runtime/registry/k8s/监控/
          buildkit/基础镜像 = 环境初始化）    andops `and-machine`      ★本 change（B）
机器回收（集群重置/软拆/制品/脏机器/孤儿）      andops `and-machine`      ★本 change（B）
```

协调顺序：**机器就绪（本 skill，人工触发）→ 目标机 git worktree（项目侧 skill）→ 应用 runtime（入口）**。

项目侧**拿不到本 skill**（仅 andops）→ 机器未就绪 = **人工前置**：项目侧经 `check`（只读）见到未就绪**只报告、不自愈**。

### D4 项目侧收敛（对齐 v2.0）

入口动词 = `build / up / check / smoke / recycle`（v2.0 已定）；项目侧**不再承担机器供给/回收**。红线据此重述：**只读访问自由；git 写归项目侧 skill；应用 runtime 写归入口；机器供给/回收归 `and-machine`**。

### D5 机器清单与供给参数落 andops 声明面

机器参数**项目无关**（`configure-runtime/k8s/monitor` 入参只有 `NODE_IP/REGISTRY/PROXY/网段/版本`，不含项目名）。故：机器清单/参数落 andops 声明面（`.opencode/andops.yaml` 引 `machines/` 或等价），密钥走 age。原 `myagent/deploy/envs/<env>.env` 拆：**机器半 → andops**；**应用半 → 留项目**（外仓承接）。

### D6 master 的派生对象常驻保留；回收用户输入驱动

`master` 无"并入主干"事件，其分支域对象默认**常驻保留**；本 skill 可回收（显式）。分支域 feature 对象仍按 v2.0 在合并时由**项目侧 skill** 拆 worktree、入口 `recycle` ns+tag。

### D7 孤儿回收口径 = 「无主」

`and-tidy` 收**有主**（分支仍在）的 feature 对象；本 skill 的孤儿回收收**无主**残留（无主 ns / PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。直接覆盖 `101` 的历史遗漏。

### D8 机器域标准的落点

按 `AGENTS-skill.md §六`：skill 策略标准 → `skills/and-machine/references/machine-standards.md`。`AGENTS-deploy.md` 仅**指针 + 一段归属**（见 D11），不复述正文。

### D9 红线对齐

对齐 `safety-redlines.md` v1.3（git 破坏性归 skill、runtime 破坏性归入口），并**只补机器供给归属**（见 D11）；延续 C3/C4 诉求：写脚本需确认、临时物只放 worktree 下 `temp/`（已 gitignore）、优先复用既有能力。

### D10 回收四档 + 孤儿

`集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收` —— 正式命名在 apply 时对齐 `myagent` 既有动词语义。

### D11 环境初始化裁决 = 归 `and-machine`；规范 v2.0 → v2.1 补刀

**决策**：把**环境初始化**从入口 runtime 划出，归 `and-machine`。连带**最小面**修订：

- `norms/AGENTS-deploy.md §二 分工`：加"机器供给归 andops `and-machine`"；从"runtime 归入口"清单**删【环境初始化】**。
- `norms/AGENTS-deploy.md §六 基线`：同步去【环境初始化】（连同"其余…自动"一句）。
- `skills/_shared/references/safety-redlines.md §二`：删【环境初始化】、补"机器供给归 `and-machine`；[禁止] 三件套管机器供给"。
- 版本 `2.0 → 2.1`。

**理由**：环境初始化服务的是被多项目共享的机器，是**公共层**能力；且 v2.0 的 design D1 本就没把它列入 runtime（顺笔），纠偏成本最小。

**备选**：沿用 v2.0（环境初始化归入口）→ 否决（与"公共层"定位矛盾，且机器 skill 失去主体）。

## Risks / Trade-offs

- **[跨仓协同]** 规范 + skill + CLI 在 andops，实现瘦身在 `myagent` 外仓 → 依赖 `#1` 与 v2.0 已落地。
- **[规范二次 BREAKING]** v2.0→v2.1 在一天内第二次改动 → 缓解：只动 §二/§六 + 红线 §二 三处。
- **[红线是共享块]** 改 `safety-redlines.md` 波及三件套 → 必须三件套回归。
- **[机器就绪=人工前置]** 项目侧不能自愈机器 → §七 三态需承认"机器未就绪只报告"。
- **[skill 体量]** 携带 ~2500 行机器脚本 → 保持 `SKILL.md` 薄、脚本为独立文件（L3）。
- **[101 存量]** 现处 `decommission` 软拆态 + 残留 → 首验含一次修复 + 清理。

## Migration Plan

1. 前置：`#1`（已在 v2.0 重放）+ v2.0 已合入。
2. 本 change：规范补刀（v2.0→v2.1）+ 新 skill（脚本/标准）+ CLI 不分发 + 声明面。
3. 外仓 `myagent`：去机器写 / 留检测 / envs 拆分 / 路径迁移（另 change，消费本 change）。
4. 验收：对 `101` 执行修复 + 清理，产出证据。
5. 回滚：纯文本 + skill/CLI 变更可 revert；`101` 侧回收不可逆，回滚以"再供给"实现。

## Open Questions

- **skill 最终名**：本 change 用 `and-machine` 为暂定（决定 spec 路径与 CLI）。
- **机器清单 schema 与 age 密钥落点**、`andops/.gitignore` 补丁。
- **"仅本仓"标记机制**（`SKILL.md` frontmatter 还是独立标记文件）。
- **`ops-tools/k8s` 去向**（收编 or 保留）。
- **`check` 拆分的具体形态**（机器层只读判定留项目 or 两侧共享读面）。
- **master 常驻部署的 `ns` 形态**。
