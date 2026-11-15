# Design

## Context

见 `proposal.md - Why`。当前约束：

- 16 个 `and-*` skill / 27 个 mode；单 mode 10、双 3、三 2、五 1（`machine-manage`）。
- W7 已合并：`skill = 包`、`mode = 类型单位`；`AGENTS-skill` 不再维护 skill 级计数 / 归类清单；`check_skill_contracts` 已收紧（`line` / `path` / `contracts` / 禁类型标签）。
- 2.x D3 明确“不拆 machine-manage / env-ready（拆只增命令面）”；D-06“全单 mode 化”是需求候选，不是本 change 的实施。
- docs 是投影：权威在 norms / skills；`docs/README` 已有状态漂移（charter P6 待做 vs 2.0、getting-started 1.0）。
- `dev-notes/backlog.md` 单写者：master worktree 才可写；feature 侧 [禁止] 直接改。
- 本仓 `openspec/` 不设 specs，本 change `.openspec.yaml` 已声明 `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 新增一个**可重复**的需求采集能力：docs / norms / code / 台账 / change 五轮，产出 D/F 候选。
- 单 mode、单对象、单输出：`harvest` 能力，不把 `and-design-audit` 改成多 mode。
- 把 D-06 的证据与去向固定在同一个 change 内，交 master 侧登记。
- 不改 docs 正文、不写台账、不发明需求。

**Non-Goals:**

- 不实施 D-06“所有 skill 单 mode 化”；不拆 machine-manage。
- 不新增报告类型；不新增代码脚本。
- 不替代 5 个审计 skill；只消费它们的报告 / 证据。
- 不在 feature worktree 写 `dev-notes/backlog.md`。

## Decisions

### D1 新 skill（用户选 B），不塞进 design-audit

**选择**：新增 `and-requirement-harvest`，单 mode `harvest`。

**理由**：harvest 是**新对象**（docs 声明 → 需求候选），不是 design-audit 的第二个权限格子；新 skill 保持 `and-design-audit` 单 mode，description / 反触发清晰。符合 W7「skill = 包，mode = 类型单位」的边界。

**备选**：`and-design-audit` 加 `harvest` mode（否决：design-audit 变成多 mode，且其 standards 是 docs 体系审计，不是需求采集）；一次性 analysis（否决：不可重复）。

### D2 capability，不是 flow

**选择**：`harvest` 类型能力，知识线，`observe→assess`，无终态 / 无门 / 契约 `report`。内部五轮是方法，不是流程状态机。

**理由**：不改变对象状态；输出是报告 + D/F 候选；没有 gate。若定义成 flow，就要终态 + 门，会与“只读”冲突。

### D3 五轮核对：推荐方法，不是硬流程

**选择**：`harvest-standards.md` 把五轮作为**推荐方法**（checklist），不是必须按顺序执行的流程状态机：

1. **真实度**：`check_docs.py`；`docs/README` 地图 / 版本 / 状态 / 链接；输出 doc drift（F）。
2. **意图**：`charter` §五/§六；`system-model` D1-D8 / 5 线 / 8 缝 / 6 权限；`lines/*`、`contracts/*`、`technical/*`；输出能力清单。
3. **现实**：code / skills / CLI / deploy / tests；可消费已有 `and-implementation-audit` / `and-norm-audit` / `and-design-audit` 报告；输出已建 / 部分 / 缺失。
4. **台账**：读 `issues.md` / `backlog.md`；查重、合并、标已覆盖；输出 D/F 候选（不评分、不写台账）。
5. **变更映射**：W1-W7 覆盖矩阵；输出 update / 未覆盖 / 下一批候选。

**义务**（不是五轮本身）：产出 D/F 候选 + 变更覆盖矩阵 + 证据（`<file>:<line>`）；只读；不改 docs / skills / 台账。AI 可合并、调整轮次，只要产出与证据达标。

**理由**：W7 已明确 capability 可带方法；把五轮写成义务会读成“没有 gate 的 flow”。每轮只回答一个问题，避免把“docs 写错”“docs 承诺”“code 没做”混成一条。

### D4 报告落点与结构

**选择**：报告落 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`；结构示例放 `skills/and-requirement-harvest/references/harvest-report.md`；**不**新增 `_shared/templates/reports/` 第 9 类报告。

**理由**：analysis 是动作类，不是 8 类流程报告；报告结构由 skill 内部 reference 定义，docs/reference/report-schemas 不动。

### D5 只读与台账交接

**选择**：harvest 只读 docs / norms / code / 台账；只写自己的 analysis 报告；[禁止] 改 docs / skills / `issues.md` / `backlog.md`。D/F 候选输出后交 `and-workitem-ledger` 的 master 侧 `register/grade`。

**理由**：单写者；避免“边采边改”；报告是证据，台账是决策。

### D6 第 17 个 skill 与 mode-matrix 投影

**选择**：`and-*` 从 16 变 17；`docs/reference/mode-matrix.md` 加 `and-requirement-harvest | harvest | 能力 | 知识 | —`；W7 已合并，`norms/AGENTS-skill.md` 不再维护 skill 级计数 / 归类清单，W6 不改它；`check_skill_contracts` 运行 W7 已收紧的 checker，不编辑。

**理由**：W7 已把 skill 分类与计数收口到 `mode-matrix` / mode 表；W6 只补第 17 行，不回退 W7 的「skill = 包，类型归 mode」。

### D7 D-06 只记录，不实施

**选择**：D-06 的证据（16/27、10/3/2/1、machine 5）与选项（全拆 ≈27 skill / 子对象拆 ≈17 skill / mode 预算例外）写入本 change 的 `proposal` 与 `design`；登记动作交 master 侧 `and-workitem-ledger`；本 change 不改 `backlog.md`、不拆任何现有 skill。

**理由**：D-06 是架构级需求，与 2.x D3 冲突；在 feature worktree 写台账违反单写者。固定证据与去向已足以“完成记录”这一工作；正式编号 / 评分由 master 侧完成。

### D8 不新增脚本 / 报告类型

**选择**：不新增 Python 脚本；`check_docs` / `check_norms` / `check_skill_contracts` 复用；报告结构用 skill reference 示例；无代码单测。

**理由**：五轮是 AI 语义 + 既有确定性 checker 的组合，不需要新引擎；避免为方法造脚本。

## Risks / Trade-offs

- [harvest 变成 god analysis] → 范围限定“会声明能力的 docs”（charter/architecture/technical/contracts），不逐句读 guide；五轮各出表，不写长叙事。
- [docs 过期被当事实] → 真实度 pass 强制先跑；每条结论必须带 norms / code / 台账证据。
- [第 17 个 skill 增加命令面] → 单 mode、单对象；不拆现有 skill；D-06 另行评估。
- [D-06 被误读为本 change 实施] → proposal / design 显式“只记录、不实施”；tasks 不含拆分。
- [与 W7 分类冲突] → W7 已合并；W6 不再改 `AGENTS-skill` 计数 / 清单，只加 `mode-matrix` 行。
- [台账写不进去] → D-06 只留待登记项；master 侧 `and-workitem-ledger` 执行。

## Migration Plan

1. 新增 skill 目录 / SKILL.md / references。
2. 报告结构 reference。
3. docs mode-matrix 加第 17 行（不改 `AGENTS-skill` 计数）。
4. D-06 待登记项留痕；master 侧登记。
5. 跑 `check_skill_contracts` / `check_docs` / `check_norms`；无代码测试。
6. 回滚：删除新 skill 目录与 docs 行；D-06 记录随 change 回滚；不影响现有 skill。

## Open Questions

- harvest 是否消费既有审计报告，还是每轮自跑？首版“有报告则读、无报告则按证据自跑”，不调用其他 skill（保持 capability）。
- D-06 的优先级 / 分数由 master 侧台账定；本 change 不代评。
- 报告是否需要在 `docs/README` 或 `dev-notes/README` 登记？analysis 动作已有分类，首版不新增常驻索引。
