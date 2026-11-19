# 需求采集标准（harvest-standards）

本文件是 `and-requirement-harvest` 的唯一行为标准。它定义范围、五轮方法、证据要求、D/F 判据与只读红线；不定义报告格式（报告见 `harvest-report.md`）。

## 一、范围

只采“**会声明能力 / 方向 / 规则**”的 docs，不逐句读 guide：

- `docs/charter.md`：立项意图、已建 / 半建 / 未建；
- `docs/architecture/**`：系统模型、5 线 / 8 缝 / 6 权限、contracts；
- `docs/technical/**`：技术方案、mode 系统、评估；
- `docs/reference/**`：mode 矩阵、报告 schema、契约索引；
- `norms/**`：规范规则（engine / team / 声明值）；
- `skills/**`：能力行为与 references；
- `dev-notes/issues.md` / `dev-notes/backlog.md`：已登记 / 已定级；
- `openspec/changes/**`：在途 change 的 proposal / design / tasks。

不采：纯教程 / 操作手册正文、历史归档、文章产物、代码注释逐行。

## 二、五轮（推荐方法）

五轮是**推荐方法 / 检查表**，不是必须按顺序执行的流程状态机。AI 可以合并、调整轮次；义务是产出 D/F 候选 + 覆盖矩阵 + 证据。

### 第 1 轮：真实度

- **输入**：`docs/README`、`docs/**` 版本 / 状态 / 链接、`check_docs.py`。
- **动作**：先确认 docs 是否可信；找版本漂移、死链、1.x 残留、状态自相矛盾。
- **输出**：doc drift 清单，标 **F**（现状不对），不直接变 D。

### 第 2 轮：意图

- **输入**：charter §五/§六、system-model D1-D8、lines / contracts / technical。
- **动作**：抽取 docs 声明的能力、方向、边界、未建项。
- **输出**：能力清单（声明层）。

### 第 3 轮：现实

- **输入**：code / skills / CLI / deploy / tests；可消费既有审计报告。
- **动作**：对照能力清单，判定已建 / 部分 / 缺失。
- **输出**：现实差距（D 或 F，按判据）。

### 第 4 轮：台账

- **输入**：`dev-notes/issues.md`、`dev-notes/backlog.md`。
- **动作**：查重、合并、标已覆盖；不评分、不写台账。
- **输出**：D/F 候选 + 建议去向 + 台账状态。

### 第 5 轮：变更映射

- **输入**：`openspec/changes/**` 的 proposal / design / tasks。
- **动作**：把 D/F 候选映射到现有 change；标覆盖 / 部分 / 未覆盖。
- **输出**：覆盖矩阵 + 下一批候选。

## 三、docs 是投影，不是事实

- **真实度 pass 必须先跑**：docs 过期时，先记 F，不把 docs 旧话直接当 D。
- 每条 D/F [必须] 带 norms / code / 台账证据；`<file>:<line>` 优先，命令输出次之。
- 典型 doc drift 只记 F：`getting-started` 仍写 1.0、`docs/README` 状态与 charter 不一致、死链、章节号断裂。
- 不发明需求：docs 没声明、code 没实现、台账没登记的“应该做”，只能作为 F（现状不一致）或待确认项，不能直接升 D。

## 四、D/F 判据

- **D（能力 / 方向缺失）**：docs / charter 有明确方向或能力声明，但 code / skills / CLI 没有兑现；或现有 change 未覆盖。
- **F（现状不一致）**：docs 自身写错 / 过期 / 死链；code 与 norm / 设计声明冲突；台账与现状矛盾。
- 每条候选只选一个类型；跨类型时拆条。
- 不评分、不定优先级、不写 `issues.md` / `backlog.md`；登记由 `and-workitem-register`、评分由 `and-workitem-grade` 做。

## 五、消费既有审计报告

- 有 `and-design-audit` / `and-norm-audit` / `and-implementation-audit` / `and-upstream-audit` 报告则读；**不调用**这些 skill（保持 capability）。
- 报告里的 finding 只作为证据；不直接复制成 D/F，需在五轮中复核。
- 报告缺失时不阻塞：按本标准的证据要求自跑。

## 六、只读红线

- [禁止] 改 docs / skills / `norms/` / `issues.md` / `backlog.md`；
- [禁止] 运行准出 / 准入 / 合并 / 归档；
- [禁止] 自动修 docs 或台账；
- 只写 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md` 与其证据附录。

## 七、报告落点

- 报告：`dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`；
- 结构：`harvest-report.md` 七节；
- 不新增 `_shared/templates/reports/` 第 9 类报告；analysis 是动作类。

**最后更新**：2026-11-15
**版本**：0.1
