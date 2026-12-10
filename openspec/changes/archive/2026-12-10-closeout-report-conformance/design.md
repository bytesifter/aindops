# Design

## Context

- **校验器现状**：`skills/_shared/tests/check_report_schema.py` 的 `--report` 模式只做三件事——必填节存在、必填节顺序、必填节非空；表列名断言仅用于模板骨架模式（`require_all=True`）。它读的是 H2 标题序列与各节正文，不解析头部键值，也不解析表格数据行。
- **模板现状**：`skills/_shared/templates/qualify-report.md` 头部 6 行（时间 / 分支 / 受众面 / `档位（profile）` / 验证标准版本 / 代码指纹）；「要点」区第 2 条为 `- 证据：<N> 层产出（unit / systest / e2e 明细或豁免通道）`（自由文本，无可解析语法）；「验证闭环步骤」表 11 行，结局三态 `执行 / 不适用 / 阻塞`，步骤 4 行要求记「可复核 CRITICAL 数」并指向 `consistency-report.md`。
- **schema 现状**：`skills/_shared/templates/reports/qualify.md` 声明 7 个必填节 + 3 个可选节 + 5 张表的列名。本次不改节集合，schema 不动。
- **调用点现状**：`skills/aind-feature-qualify/references/verify-standards.md` 步骤 10 记 `check_report_schema.py --type qualify <报告路径>`，但脚本无位置参数（只认 `--report`），实测以 `--report` 执行才 rc=0。
- **证据面现状**：`dev-notes/feature/<迭代>/test-reports/latest/<layer>/<unit>/summary.json`（`counts` 五桶 + `status` + 指纹）与 `latest/checks/<name>.json`（`rc` + 指纹）。报告里的数字目前靠人工转写，没有任何对拍。
- **冻结口径**：`norms/core/report-contract.md` §五 / §七——校验只对**本轮产出**报告执行，历史冻结报告不回改；更正走 T2 追加。

## Goals / Non-Goals

**Goals:**

- 让「报告体例」与「报告数字」都成为机械判据：缺 profile 行、重复节、步骤表不齐、缺可复核 CRITICAL 数、缺 `consistency-report.md`、数字与证据面不符 → 逐项给红。
- 数字对拍可指定证据根，能在一处（准出前置门）一次判死；不指定时只校验语法，不误伤存量。
- 把步骤 10 的命令口径收敛到脚本真实 CLI。

**Non-Goals:**

- 不加节、不改 schema、不动 `governance` / `discard` 类型的既有红（F-177 另批）。
- 不校验报告内容质量（判据仍交 `aind-feature-assess` 语义层）。
- 不追溯存量报告；不因存量报告不合规而回改。
- 不引入「反引号提及豁免」类的守卫放宽（本次只改报告校验器）。

## Decisions

### D1：断言集中在 `check_report_body()`，不动模板骨架模式

新增 `check_report_body(doc, report_path, evidence_root)`，仅在 `--report` 分支调用；`--type` 模板骨架路径（`require_all=True`）保持原样。理由：模板模式与真实报告模式的判据对象不同（前者比对 schema 声明，后者判报告自身合规），混在一起会让模板报错语义漂移。备选「把断言塞进 `check()`」被否——`check()` 是 schema↔骨架的通用比对核，塞报告专属断言会污染两边。

### D2：头部字段解析 —— 首个 H2 之前的 `- <键>：<值>`

取报告正文第一个 `## ` 之前的行，按 `^\s*-\s*([^：]+)：(.*)$` 解析键值。必需键 `档位（profile）`（同时容忍写法 `档位`），取值闭集 `delivery` / `smoke`。缺失 / 取值不在闭集 → 红。理由：profile 决定报告摘要粒度（`smoke` 允许省略明细节），是事后复判「为何没停下」的依据，不能缺。

### D3：必填节标题唯一

对每个必填节标题，统计其在 H2 序列中的出现次数，`≠ 1` 即红（含重复与缺失两种）。理由：既有「必填节顺序不符」检查对「两个 `## 5.`」只能给出顺序报文，看不出是重复节；`2026.11.10-add-dsh-target` 的报告正是两个 `## 5.`，报错信息必须直指重复。

### D4：步骤表 11 行 + 结局三态

定位「验证闭环步骤」节下的第一张表，要求数据行恰为 11；首列 `^\d+\.` 序号为 1..11 连续；结局列 ∈ {`执行`, `不适用`, `阻塞`}。理由：模板明文 `[禁止] 删行`，删行或漏填会让「11 步走完」不可核。

### D5：步骤 4 行「可复核 CRITICAL 数」+ 一致性报告存在性

步骤 4 行文本 [必须] 匹配 `可复核 CRITICAL 数` 且后随 `：<数字>`；当该行结局为 `执行` 时，报告同目录（`test-reports/`）[必须] 存在 `consistency-report.md`。理由：该数字是「为何没停下」的第一判据（只对带 `<file>:<lines>` 证据的 CRITICAL 停下），没有它等于把语义判定藏起来；报告引用却无文件是「调而不记」的镜像缺陷。

### D6：要点「证据」行的固定语法（C 形态）

要点节 `- 证据：` 行 [必须] 含至少一个证据 token，token 语法闭集：

| token | 语义 |
|---|---|
| `<layer>/<unit> <n> pass` | 层证据（`layer ∈ unit, systest`；`unit` = 被测单位名） |
| `e2e <n> case pass` | 端到端（整项目一份，按整包计例） |
| `checks/<name> rc=<n>` | 声明面静态检查 |
| `<layer> exempt` | 表态段豁免通道 |

多 token 以「、」分隔。理由：历史报告本就在写 `unit/andops 29 pass` 这类形式，把事实写法固化成语法，比新增一节机器读面便宜，也比纯自由文本可对拍；新增节会让 schema / 模板 / 存量报告三面都动。

### D7：`--evidence-root` 对拍

新增可选参数 `--evidence-root <dir>`。对每个 token 逐项比对：

- `<layer>/<unit> <n> pass` → `<root>/<layer>/<unit>/summary.json`：`status=pass` 且 `counts.passed == n`；
- `e2e <n> case pass` → `<root>/e2e/summary.json`：`status=pass` 且 `counts.cases == n`；
- `checks/<name> rc=<n>` → `<root>/checks/<name>.json`：`rc == n`。

证据文件缺失或数字不符 → 红，报文给「期望 / 实际 / 文件路径」。理由：`2026.11.26` 的报告把 `unit/andops` 与 `systest/andops` 计数对调，人工转写没有拦截点；对拍把转写错误变成机械红。

### D8：冻结与降级口径

不传 `--evidence-root` → 只校验语法（D6），不因缺证据根报红；准出前置门显式传 `<test-reports>/latest`。历史冻结报告不回改、不被本 change 追溯。理由：存量报告无法保证满足新语法，追溯会制造无谓红；同时单跑体例检查仍需可用。

### D9：模板改动边界

只改两处：要点「证据」行写法（由自由文本改为固定语法 + 一行示例）、填写规则增一句「证据行按固定语法写，供对拍」。节集合与表列不变 → `templates/reports/qualify.md` 不动 → `--type qualify` 模板模式必须仍 `rc=0`。

### D10：命令口径

`verify-standards.md` 步骤 10 改为：

```text
python skills/_shared/tests/check_report_schema.py --type qualify --report <报告路径> --evidence-root <test-reports>/latest
```

`--evidence-root` 不设隐式默认（避免「报告在哪、证据在别处」的静默错配）。同时消解 2026.11.27 报告里未入台账的待登记-5。

### D11：单测

`skills/_shared/tests/test_check_report_schema.py` 增用例：缺 profile / profile 越界；重复必填节；步骤表缺行；结局非法；步骤 4 缺数字；步骤 4 执行但无 `consistency-report.md`；计数与伪造证据根不符；计数相符全绿；无 `--evidence-root` 时只有语法红。

## Risks / Trade-offs

- **[存量报告被单跑时红]** → 文档与 `--help` 写明「只对本轮产出报告；历史冻结报告不回改」，准出前置门只喂本轮报告。
- **[语法过严导致写作摩擦]** → 模板给一行示例 + 红报文给出期望语法与位置；不匹配即红，避免静默降级。
- **[与 F-177 批并行改同文件]** → 本方改动集中在 `--report` 分支（新增函数），F-177 集中在模板骨架 ↔ schema 表头对比；同步时按函数区机械解。
- **[正则脆弱]** → 语法闭集 + 单测逐 token 锁；新增 token 形态须改语法与单测（有意识变更）。
- **[profile 取值闭集过窄]** → 若未来新增档位，须同批改 checker 与模板（有意摩擦，避免档位悄悄扩充）。

## Migration Plan

1. 改模板写法（D9）→ 跑 `--type qualify` 模板模式确认仍绿；
2. 实现 checker 断言（D1–D7）→ 跑单测；
3. 改调用点命令（D10）；
4. 用本轮报告与 `latest/` 实测 `--report --evidence-root` 通过；
5. `.dsh/skills/` 副本同步 → `check_skill_copy_sync` 0 不一致。

回滚：撤 checker 新增断言即回到旧行为（模板语法保留，不阻断既有流程）。

## Open Questions

（无——`--evidence-root` 缺省行为、profile 闭集、语法 token 集均已定，留待实现按单测锁）
