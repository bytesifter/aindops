# Design

## Context

团队政策已拍板（见 proposal.md Why）：执行机只跑 agent、一切执行远端、测试先于构建、测试路径零镜像构建、单元层执行载体保持 ns 内 Job。现行规范的冲突点集中于三处文本：`AGENTS-test.md` §1.4、`AGENTS-deploy.md` §三 `test` 动词行、以及"执行机工具链"无约束状态。术语基准沿用 `AGENTS-deploy.md` §二：**执行机** = 编排侧机器（就绪三态③语境），**目标机** = 开发 / 测试机（五层模型的"主机"）。

## Goals / Non-Goals

**Goals:**

- 规范文本与"远端唯一执行"政策一致，且不破坏 §1.2"按替身边界定义层"的实体。
- 为下游 change（`add-deploy-domain`、myagent topology 改造）提供规范合法化基础。
- 校验器全绿：`check_norms.py` errors=0。

**Non-Goals:**

- 不改任何 skill 行为正文（`SKILL.md` / `references/`）——由 `add-deploy-domain` 承接。
- 不建 andops 部署域、不动 `deploy/`（后续 change）。
- 不改 `agents-defaults.yaml`、不建行为 spec（§六.9，已声明 `skip_specs`）。

## Decisions

1. **政策强度 = [禁止]（而非"不承诺"）**：执行机基线对本地项目工具链用禁止模态。备选"权威在目标机、本地工具链自便"被否——双权威会随时间漂移，且"禁止"才能让工作流设计天然不依赖本地。用户已拍板。
2. **unit 载体争议 = 规范弯，实现不弯**：ns 内 Job 保持为既定载体。理由："零环境前置"是开发机时代的**推论**（为了开发机即时反馈），单元层的**实体**是替身边界（§1.2 / §1.4 核心），推论随前提消亡、实体保留。备选"实现改机器面直跑（nerdctl 无 ns）"被用户否决——统一 ns Job 换取编排同构与证据管线同构。
3. **§1.4 新措辞结构**：一句实体（替身、不得触达真实中间件）+ 一句载体（由项目 topology 声明，禁止以载体回填层定义）。与 §1.2 形成"层定义不看位置"闭环，后者一字不动。
4. **执行机基线落 `AGENTS-deploy.md`**：作为 §六（目标机基线）的姊妹节。备选落 `AGENTS-project.md` 被否——机器词汇（执行机 / 目标机 / 就绪三态）已集中于 deploy 域，主题单一权威（§六.7）。基线限定语写"工作流步骤"，为只读诊断（`and-env-ready` 观测）留口，不误伤临时排查。
5. **根 `AGENTS.md` 注入一句摘要**（§六.8 Q2：违反代价高、需硬保证——工作流静默依赖本地工具链会成片断裂）：只放一句 + 指针 `./norms/AGENTS-deploy.md`，细则单一权威在 deploy 域。
6. **§4.3"测试镜像 ≠ 生产镜像"条件化而非删除**：保留"测试器与运行件分离"意图，措辞改为"若以镜像承载测试，[禁止] 与生产镜像混同"，适配零镜像构建路径；"单元先于生产镜像、失败即停"不变量原样保留。

## Risks / Trade-offs

- [规范合并后、`add-deploy-domain` 合并前，andops 自身出现"本地被禁但入口未建"的窗口] → 窗口内 andops 的收口暂停使用（无合法 unit 载体）；两 change 按序尽快合并，窗口不产生违规产物。
- [myagent 现状（ns Job + 随分支测试镜像）在 §三 改写后立即合规，测试镜像短暂残留] → 过渡态不违规（§4.3 条件式允许镜像承载测试）；myagent change 跟进退役。
- [skill 正文仍是"本地 unit"旧口径，与规范形成双权威窗口] → 同上一条，由 `add-deploy-domain` 同批收敛 skill 与流水线契约文本。

## Migration Plan

合并顺序：`amend-norms-for-remote-execution`（本 change）→ `add-deploy-domain`（andops）→ myagent 仓 topology 改造。纯规范文本变更，回滚 = 常规 git revert。

## Open Questions

无。载体、强度、落点均已拍板。
