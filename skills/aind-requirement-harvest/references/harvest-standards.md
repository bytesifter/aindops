# 需求采集标准（harvest-standards）

本文件是 `aind-requirement-harvest` 的唯一行为标准。它定义范围、三层对账方法、证据要求、候选与建议类型、只读红线；不定义报告格式（报告见 `harvest-report.md`）。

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

五轮是**推荐方法 / 检查表**，不是必须按顺序执行的流程状态机。AI 可以合并、调整轮次；义务是产出候选（含**建议**类型）+ 覆盖矩阵 + 证据。三层对账口径：**规划层**（docs 声明）→ **迭代层**（change / 三件套覆盖）→ **实现层**（code / skills 现状）。

### 第 1 轮：真实度（规划层前置）

- **输入**：`docs/README`、`docs/**` 版本 / 状态 / 链接、`check_docs.py`。
- **动作**：先确认 docs 是否可信；找版本漂移、死链、1.x 残留、状态自相矛盾。
- **输出**：doc drift 清单，标 **F**（现状不对），不直接变 D。

### 第 2 轮：意图（规划层）

- **输入**：charter §五/§六、system-model D1-D8、lines / contracts / technical。
- **动作**：抽取 docs 声明的能力、方向、边界、未建项。
- **输出**：能力清单（声明层）。

### 第 3 轮：现实（实现层）

- **输入**：code / skills / CLI / deploy / tests（自采；[禁止] 读他轮审计报告）。
- **动作**：对照能力清单，判定已建 / 部分 / 缺失。
- **输出**：现实差距（D 或 F，按判据）。

### 第 4 轮：台账（治理对账）

- **输入**：`dev-notes/issues.md`、`dev-notes/backlog.md`。
- **动作**：查重、合并、标已覆盖；不评分、不写台账。
- **输出**：D/F 候选 + 建议去向 + 台账状态。

### 第 5 轮：变更映射（迭代层）

- **输入**：`openspec/changes/**` 的 proposal / design / tasks。
- **动作**：把 D/F 候选映射到现有 change；标覆盖 / 部分 / 未覆盖。
- **输出**：覆盖矩阵 + 下一批候选。

## 三、docs 是投影，不是事实

- **真实度 pass 必须先跑**：docs 过期时，先记 F，不把 docs 旧话直接当 D。
- 每条 D/F [必须] 带 norms / code / 台账证据；`<file>:<line>` 优先，命令输出次之。
- 典型 doc drift 只记 F：`getting-started` 仍写 1.0、`docs/README` 状态与 charter 不一致、死链、章节号断裂。
- 不发明需求：docs 没声明、code 没实现、台账没登记的“应该做”，只能作为 F（现状不一致）或待确认项，不能直接升 D。

## 四、候选与建议类型

- 每条候选 [必须] 给**建议类型**，最终判型与查重归 `aind-workitem-register`（单写者）。
- **建议 D（能力 / 方向缺失）**：docs / charter 有明确方向或能力声明，但 code / skills / CLI 没有兑现；或现有 change 未覆盖。
- **建议 F（现状不一致）**：docs 自身写错 / 过期 / 死链；code 与 norm / 设计声明冲突；台账与现状矛盾。
- 每条候选只给一个建议类型；跨类型时拆条。
- 不评分、不定优先级、不写 `issues.md` / `backlog.md`；登记由 `aind-workitem-register`、评分由 `aind-workitem-grade` 做。

## 五、边界：不消费他轮报告

- [禁止] 读取 `aind-design-audit` / `aind-norm-audit` / `aind-implementation-audit` / `aind-upstream-audit` 的报告，[禁止] 调用这些 skill。
- 证据全部**自采**；审计结论若需要，由调用方另行获取，本 skill 不引用、不复述。
- 独立性优先于省事：无法自采证据时，记「证据不可得（原因）」，[禁止] 用他轮结论替代。

## 六、只读红线

- [禁止] 改 docs / skills / `norms/` / `issues.md` / `backlog.md`；
- [禁止] 运行准出 / 准入 / 合并 / 归档；
- [禁止] 自动修 docs 或台账；
- 只写 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md` 与其证据附录。

## 七、报告落点

- 报告：`dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`；
- 结构：`harvest-report.md` 七节；
- 不新增 `_shared/templates/reports/` 第 9 类报告；analysis 是动作类。

**最后更新**：2026-11-19
**版本**：0.2
