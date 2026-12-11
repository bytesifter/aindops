<!-- andops:snapshot from norms/core/report-contract.md @ 6a2ff7cebd5c -->
# 报告契约（Report Contract）
> 类型：**契约**

本文件是 AINDops 2.x **报告 envelope / 生命周期 / 校验**的唯一权威。报告类型 schema 在 `./skills/_shared/templates/reports/<type>.md`；报告正文的事实与判断归各流程；受众三面定义引用 `./norms/core/AGENTS-writing.md` §11.1，产物必达引用 `./base-definition.md` §二。本文件不复述上述正文。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、报告是什么

报告 = **证据 / 交接物**，不是动作。它由五部分构成：

```text
Report = Envelope（共享） + Schema（按缝） + Content（流程）
         + Renderer/Validator（脚本） + Lifecycle（本契约）
```

- **Envelope**：时间 / 应用 / 入口 / 档位 / 标准版本 / 受众三面 / 状态；本契约统一。
- **Schema**：小节 / 表格列 / 必填字段 / 状态闭集；按报告类型（缝）定义。
- **Content**：事实、判定、理由、取舍；归流程 / 能力，不归报告契约。
- **Renderer/Validator**：`./skills/_shared/report.py` 只做机械渲染与结构校验，不做判断。
- **Lifecycle**：单次 / T1 骨架 → T2 追加；提交推送；归档冻结；失败即证据。

## 二、报告族（按缝）

| 类型 | 缝 / 线 | 生产者 | 消费者 | 生命周期 | schema |
|---|---|---|---|---|---|
| qualify | 交付内部 | `aind-feature-qualify` | `aind-feature-admit` / 人 | 单次 + 随分支提交 | `reports/qualify.md` |
| integration | 交付 ↔ 环境 | `aind-feature-admit` | 人 / 审计 | T1 骨架 → T2 追加 | `reports/integration.md` |
| test | 交付 ↔ 环境 | 入口 `test` | admit 门禁 | 每次运行 | `reports/test.md` |
| governance | 环境内部 | `aind-env-tidy` | `aind-feature-discard` | 总览先落 → 结果补落 | `reports/governance.md` |
| discard | 环境内部 | `aind-feature-discard` | 人 | 总览 + 结果 | `reports/discard.md` |
| audit | 知识线 | 项目审计（`aind-project-audit`） | 人 / 流程 | 单次 | `reports/audit.md` |
| machine | 环境 ↔ 机器 | `aind-machine-provision` | `aind-env-diagnose` / 人 | 单次 | `reports/machine.md` |
| readiness | 环境 ↔ 项目 | `aind-env-diagnose` | 人 | 单次 | `reports/readiness.md` |

- 一类报告一个 schema；[禁止] 一个流程自造第二套 envelope。
- 既有完整模板（`./skills/_shared/templates/qualify-report.md` 等）是该类 schema 的**正文骨架**；`reports/<type>.md` 只声明 envelope / 必填节 / 路径 / 生命周期，不复制正文。

## 三、Envelope（必填）

| 字段 | 语义 | 例 |
|---|---|---|
| `time` | 报告生成时刻 | `2026-11-13 12:00:00` |
| `app` | 应用 / projectID | `aindops` |
| `entry` | 执行入口 | `master worktree` / `feature worktree` / `目标机` |
| `entry_fingerprint` | **执行指纹**（四字段对象，判据 `./safety-redlines.md` §一 + change `align-skill-entry-anchors` D5） | `{"branch":"master","worktree":"D:/code/andops","host":"dsh","session":"N/A（宿主不支持会话映射）"}` |
| `profile` | 档位 | `delivery` / `unit-only` / `smoke` / `apply` / `report-only` |
| `standard_version` | 消费的标准版本 | `integration-standards 2.9` |
| `audience_faces` | 人读 / 交接 / 机器读三面落点 | `人读=要点；交接=表格列；机器读=无` |
| `status` | 报告状态 | `draft` / `complete` / `partial` / `not_executed` |
| `subject` | 报告对象 | 分支 / 迭代 / 机器名 / 变更名 |

- `status=not_executed` 也 [必须] 有报告；失败与未执行都是证据。
- 缺任一必填字段 → validator 报错，报告不得入库。
- `entry_fingerprint` 四字段（`branch` / `worktree` / `host` / `session`）：`branch` 取 `git branch --show-current`（detached 记 `detached`）；`worktree` 取入口目录 + `git rev-parse --show-toplevel`；`host` 取宿主 profile id；`session` 可用则记会话 id，缺映射能力 [必须] 记 `N/A（<原因>）`（降级记法 `./base-definition.md` §七），[禁止] 留空。说明：`entry` 是入口**类别**，`entry_fingerprint` 是**具体位置**（同一 `entry` 值可落在不同 checkout / 机器上）。存量旧报告不再重跑校验（不回溯失败）；**新报告 [必须] 带**。

## 四、Schema

`reports/<type>.md` [必须] 声明：

- `audience`：人读面 / 交接面 / 机器读面各是什么。
- `sections`：必填小节与顺序；可选小节标 `optional`。
- `tables`：交接面表格的固定列语义；[禁止] 改名或改列语义。
- `enums`：状态 / 结论的闭集。
- `path`：落点规则。
- `lifecycle`：`single` / `t1-t2` / `overview-then-result`。
- `source_template`：若已有完整正文模板，指向它。

## 五、Lifecycle

| 形态 | 规则 |
|---|---|
| `single` | 一次写全，随本轮产物提交；后续只追加「更正」行，不改写已记录判定。 |
| `t1-t2` | T1 写骨架 + 已定判定；T2 **只填空与追加**，[禁止] 改写 T1 判定；确需修正追加「更正」行并写原因。 |
| `overview-then-result` | 动手前先落总览节（保证会话删除前已在盘），结果节后补。 |

- 报告随产物提交并推送（`./base-definition.md` §二 产物必达）；[禁止] 只留本地。
- **结果节非空是完成前置**：`overview-then-result` 报告在结果节写完后、视为「报告完成」之前，[必须] 跑 `python skills/_shared/tests/check_report_schema.py --type <governance|discard> --report <本报告>`；非零即停并补写——必填节不得只剩 HTML 注释 / 模板占位 / 纯结构键。
- 归档冻结：报告随归档成为历史快照，[禁止] 回改；更正走 T2 追加。
- 报告是菜单 / 交接，不是通行证：下游 [必须] 复验实时状态（如 discard 对候选逐条复验）。

## 六、Paths

| 报告 | 落点 |
|---|---|
| qualify | 迭代内 `dev-notes/feature/<迭代>/test-reports/` |
| integration | `dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md` |
| test | 迭代内 `test-reports/latest/<层>/<被测单位>/`；master 证据随 admit 档案袋 `evidence/` |
| governance / discard | `dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md` |
| audit | 各审计 skill 的标准落点（见其 references） |
| machine | `dev-notes/host/<hostname>/` 或机器结果落点（见 `aind-machine-provision` 标准） |
| readiness | `dev-notes/` 就绪报告落点（见 `aind-env-diagnose` 标准） |

- 落点规则以各报告 schema 为准；本表只列常用路径，不替代 schema。
- 时间戳目录按 `./norms/core/AGENTS-docs.md` §1.8；「最新报告」按最新目录名定位，[禁止] 依赖 mtime。

## 七、Validation

`./skills/_shared/report.py` 的 validator [必须] 检查：

1. Envelope 必填字段齐全且取值合法。
2. Schema 必填小节存在，顺序符合 schema（可选节可缺）。
3. 交接面表格列名与 schema 一致。
4. `t1-t2` 的 T2 内容以 T1 全文为前缀（只追加，不改写）。
5. `enums` 取值在闭集内。
6. 产物路径符合 schema 的 `path`。
7. 报告中引用的证据路径存在（或显式标 `not_executed` + 原因）。

**不检查**：判断是否正确、分数是否合理、叙述是否优美——这些归流程 / 审计，不归 validator。

**执行点（change closeout-evidence-chain）**：`./skills/_shared/report.py validate` 是 **JSON 报告**校验器；**markdown 正文骨架**（`./skills/_shared/templates/<type>-report.md`）的一致性由 `./skills/_shared/tests/check_report_schema.py --type <type>` 校验——比对「schema 声明（`./skills/_shared/templates/reports/<type>.md`）的必填节 / 节序 / 表列」与骨架实际形态。该检查已挂准出前置（`./skills/aind-feature-qualify/references/verify-standards.md` §三 第 10 门），只对**本轮产出**报告执行；历史冻结报告不回改。

## 八、边界

- 本契约**不建生成 skill**：渲染 / 校验是机械层，归 `./skills/_shared/report.py`；正文判断归流程。
- 本契约**不复述**受众三面、产物必达、路径总账；只引用。
- 报告 schema 属于**缝**，不属于某个 skill；流程只消费 schema，不私造格式。

**最后更新**：2026-12-10
**版本**：2.2
**相关文件**：`./skills/_shared/report.py`（renderer / validator）、`./skills/_shared/templates/reports/`（8 类 schema）、`./base-definition.md`（产物必达）、`./norms/core/AGENTS-writing.md` §11.1（受众三面）
