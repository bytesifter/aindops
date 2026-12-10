---
name: aind-upstream-audit
version: 0.3.2
description: "openspec change 上游引用审计：规范驱动，运行时经项目根 AGENTS.md 定位规范体系并抽取细化链（层数 / 各层定义 / 文档落点 / 缺位规则），校验新生成的 openspec change 是否沿细化链逐层细化且不超出既有设计边界。当用户要检查/审计一个 openspec change 的上游引用完整性、确认 change 没有脱离上游凭空产生或越界时使用。覆盖三层——L1 引用完整性（确定性脚本）、L2 结构质量（AI 判断四维：存在/清晰/粒度）、L3 一致性核查（AI：偏差/越界），只读报告不自动修改。反触发：审计存量 change、文档现实对齐（change↔代码）、审计设计文档体系（走 aind-design-audit）、校验技术文章（走 aind-article-validate）不在此 skill。"
metadata:
  requires:
    bins: [python3]
---

# aind-upstream-audit openspec change 上游引用审计

本 skill 沿**运行时抽取的细化链**对新生成的 openspec change 做四维审计（存在性 / 清晰度 / 粒度 / 偏差），确认 change 的产生不超出既有设计边界（避免「没设计就执行」）。

**执行入口 vs 操作对象**：执行入口 = change 生成后由用户**手动触发**；操作对象 = 用户给定的**新生成的 change 目录**。
**标准权威源**：`references/audit-standards.md`（skill 内部唯一权威，随 skill 分发）；L1 上游引用完整性由同目录 `lint.py` 确定性检查。

## 目标（终态，AI 判定）

产出一份结构化审计报告：抽取的细化链（每条附规范依据）+ 四维判定（存在性 / 清晰度 / 粒度 / 偏差，判定态见标准）+ 红线段；change 与上游的对齐事实清楚到人可决策修复方向（补引用 / 补上游 / 更新文档）。

## 执行入口

用户手动触发；审计在 change 所在项目内执行。调用 `lint.py` 时 [必须] 用本 skill 目录的**绝对路径**（运行时工作目录是用户项目，不是 skill 目录）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `audit` | 能力 | 知识 | observe→assess | — | — | report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `<change目录>` | 必填 | — | 路径 | skills/aind-upstream-audit/lint.py <change目录> | 停止并报原因 |
| `<layers.json>` | 可选 | — | 枚举(见标准驱动) | skills/aind-upstream-audit/lint.py --layers | 取声明默认 |

- `<change目录>`：待审计的新生成 change 目录
- `<layers.json>`：Step 0 抽取产出的层定义（中间产物，非用户输入）

输出为面向人的审计报告（简体中文正文；机器字段、CLI flags、JSON 字段名保留英文）。


## 安全红线（永久 · 不随档位放宽）

- **只读不自动修**：审计只报告问题与修复方向，[禁止] 自动改 change 或上游文档；修复由人决策。
- **不臆断层**：无法定位规范或抽不出层定义时 [必须] 声明缺位并提示，[禁止] 臆断层定义、[禁止] 退回内置层定义。
- **存量 change 不审计、不回填上游引用**；新规范从新 change 生效。

## 需要做的事（义务）

- **[门禁] 规范定位与细化链抽取**：读项目根 `AGENTS.md`，定位其指向的规范体系（用户级 `AGENTS.md` 路径），判定项目类型（配置/文档/程序）；从适用规范文本抽取细化链模型——层清单（每层 `id` / `label` / 文档落点模式 `patterns`）、层间顺序、哪些层对哪类 change 为必须、缺位声明规则，每条抽取**必引「规范依据（文件 + 条款）」**；配置/文档项目无对应层时按「声明缺位但已说明」处理；将层定义写入临时 `layers.json`（`[{"id","label","patterns":[...]}, ...]`）。
- **[门禁] 自检**：文件树/架构文档/技术方案等落点在规范中说法冲突或空缺时，中断并只输出「规范问题清单」，不审计 change（见停止）。
- **[义务] L1 上游引用完整性（确定性）**：运行本目录 `lint.py`（绝对路径）传 `layers.json`，解析输出 JSON（`findings[]` 含 `layer/rule/severity/issue`，`summary` 含 errors/warnings）；逐层检查 proposal 的 Why/Impact 是否引用对应上游文档锚点（锚点须在仓库中真实存在）；缺失层若 proposal 已显式标注「该层不存在」→ warning（声明缺位），未标注 → error（存在性缺失）。
- **[义务] L2 结构质量（AI 判断：存在性 / 清晰度 / 粒度）**：按 `references/audit-standards.md` 的判定标准，对照抽取的细化链评估——存在性（各上游层是否有对应、必须层缺失是否硬性缺失）、清晰度（每层是否比上层更具体、proposal 是否重复上游而非细化、design 是否给出上游未定的实现形态）、粒度（细化粒度是否递增无跳级）；每项输出 `维度 / 判断(通过/部分/缺失) / 依据(引用具体文档位置) / 修复建议`，给依据而非纯打分，允许人工覆核。
- **[义务] L3 一致性核查（AI 判断：偏差）**：抽取 change 的实质变更（proposal 的 What Changes、design 的 Decisions、tasks 的条目），逐条对照上游：**越界**（change 改了上游未说过的，引入上游未设计的行为/能力）与**未对齐**（上游说了 change 未兑现的）两类各列出，每条输出 `变更点 / 上游对应位置 / 判断(一致/越界/未对齐) / 依据`。
- **[义务] 汇总报告**：按四维输出结构化报告——细化链（附规范依据）、L1 逐层结论、L2 三子维判断、L3 偏差清单、红线段（命中任一红线即判偏差，需人决策修复方向）；报告体例见 `references/audit-standards.md`。

## 停止（目标塌）

- Step 0 门禁命中（规范落点说法冲突或空缺）→ 只输出「规范问题清单」即终止，不审计 change、不替规范拍板。
- 无法定位规范或抽不出层定义 → 声明缺位并提示即停，[禁止] 臆断后继续。

## 标准驱动

- 细化链抽取方法论、四维判定标准、红线框架（凭空产生 / 越界 / 未对齐 / 必须层缺失）、报告口径 [必须] 运行时引用 `references/audit-standards.md`（skill 内部唯一权威）。
- L1 可机械查的（上游锚点存在性、缺失层声明）由 `lint.py` 检测，层定义经 `--layers` 传入（运行时抽取）；缺失未声明 severity 设 error，声明缺位设 warning。

## 反触发

- **存量 change** 审计 / 回填上游引用 → 不触发本 skill（新规范从新 change 生效）。
- **文档现实对齐**（change ↔ 代码是否一致）→ 不在本 skill 范围（openspec 流程职责）。
- **设计文档体系本身** 合理性审计 → `aind-design-audit`。
- **技术文章**格式校验 → `aind-article-validate`。

## 与共享模块的协作边界

- 本 skill 不依赖 `./skills/_shared/` 运行时模块；`lint.py` 为 skill 私有确定性脚本（非共享机制）。
- 规范一致性检查器与契约守卫（`skills/_shared/tests/`）属收口套件，非本 skill 运行时依赖。
