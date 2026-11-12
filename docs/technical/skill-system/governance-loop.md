# 治理环：交接契约与硬顺序

## 1. 定位与读者

- **本文**：治理四件套（`and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`）之间的**交接契约设计**与顺序约束的理由。行为正文（每步怎么执行）一律以指针指向各 skill 的 `references/`，本文不复述。
- **上游**：编排面总览见 [`../../architecture/application.md`](../../architecture/application.md) §5；业务端到端流程见 [`../../architecture/business.md`](../../architecture/business.md) §4；运行者操作视角见手册 §二 / §三。

## 2. 环路形状

```mermaid
flowchart LR
  Q["and-feature-qualify<br/>准出"] -->|"交接一：测试证据 + 已推分支"| A["and-feature-admit<br/>准入"]
  A --> M["master"]
  T["and-env-tidy<br/>看管"] -.->|"交接二：治理报告候选"| D["and-feature-discard<br/>受控废弃"]
```

## 3. 交接一：verify → integrate（qualify → admit）

- **契约**：qualify 产出迭代内 `dev-notes/feature/<迭代>/test-reports/latest/`（`summary.json` 机器读 + `report.md` 人读，见 `../../norms/AGENTS-test.md` §3.2）与已推送的 feature 分支；admit 以此为合并门禁唯一判定输入（计划表态 + G3；无计划即阻断，门禁口径见其 `references/integration-standards.md`）。
- **设计理由**：合并决策不读口头汇报、不读记忆——**证据先于决策**。测试证据的机器读面（`summary.json`）与人读面（`report.md`）按受众三面落点（`norms/AGENTS-writing.md` §11.1）并与代码指纹绑定（改任一字即失效须重跑），使「准入」成为可审计的确定性动作而非 AI 裁量。

## 4. 交接二：tidy → discard（报告即契约）

- **契约**：tidy 治理报告的三个稳定小节「候选对象（未合并）」「已合并载体残留（无主）」「派生残留（无主）」与 admit 收口报告的「未收敛项」是 discard 的候选来源；discard 报告是菜单不是通行证——删前逐条复验实时状态（状态漂移即摘出该条）。
- **设计理由**：**盘点与执行分离**。tidy 只读盘点、**代码对象无删除权**（会话闲置回收除外）；已合并对象归 admit **主回收**（生命终点），漏项与存量由 discard **兜底**（乙档批量 / 丙档经入口）；discard 无发现权（[禁止] 自主发现并删除）。两个单一归属把「看环境」与「动环境」拆开，破坏性动作被强制经过「报告候选 → 人挑选 → 逐条复验」人工关口，直接落实基础定义价值序（安全 > 可追溯 > 效率 > 便捷，`skills/_shared/references/base-definition.md` §一）。

## 5. 硬顺序的设计理由

- **tidy → discard 硬顺序**：无 tidy 报告则 discard 停。顺序守护的不变量是「破坏性动作的证据前置」——候选清单必须先由只读流程产出并落盘，人才能在完整信息下挑选。按规范三分法这属「流程」类（顺序关乎安全，`../../norms/AGENTS-skill.md` §四），写死为步骤而非交 AI 裁量。
- **qualify → admit 顺序**：由数据依赖天然约束（admit 消费 qualify 证据），无需额外顺序条款；admit 是唯一合并/归档/收口主干结构的 skill（安全红线「只写自己该写的对象」）。

## 6. 报告归属（产物必达）

各 skill 运行末以显式路径提交并推送本轮自己产出的报告：qualify 推送前随分支提交；tidy / discard 提交并（领先则）push master；admit 收口分两段提交（T1 结构与报告骨架 → 集成验证 → T2 追加证据）。设计理由：失败也是证据，产物必达（`skills/_shared/references/base-definition.md` §二 不变量）；报告落盘位置以迭代层为权威（`../../norms/AGENTS-docs.md` §1.8）。

**最后更新**：2026-11-08
**版本**：1.2
**相关文件**：../../architecture/application.md（编排面）、../../user-guide/ops-skills-manual.md（操作视角）、../../skills/_shared/references/base-definition.md（价值序与不变量）
