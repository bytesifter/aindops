# 集成收口报告模板（aind-feature-admit）

本模板是**集成收口报告结构的唯一权威**（`aind-feature-admit` 的 `references/integration-standards.md` §八 只定义规则，结构以本文件为准）。报告写入 `<master worktree>/dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（时间戳子目录 + 固定文件名，判据 AGENTS-docs.md §1.8）。

**受众面**（三面定义见 `norms/core/AGENTS-writing.md` §11.1）：**人读面** = 要点 + 各动作小节 + 各节尾说明段（可自由重排）；**交接面** = 各动作小节表格的固定列语义（供下游 AI 逐列复判）；机器读面 = 无。固定列 [禁止] 改名或改列语义，交接面落点 [禁止] 随人读面重排而改动。

**写入时机**：T1（合并 + 归档 + 结构提交之后、推送之前）落报告骨架——门禁与合并、变更归档、收口提交与发布三节填实，集成验证四行记 `未执行(待 T2)`；T2 只填空与追加，[禁止] 改写 T1 已记录的判定。

```markdown
# 集成收口报告 <时间戳>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 应用：<projectID>
- 执行入口：<master worktree 目录>
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery / smoke
- 集成标准版本：<references/integration-standards.md 版本>

## 要点（先看这里）

- 本轮合并：<N> 个分支（<change 列表>）；未合并：<M> 个
- 归档：<N> 个 change；收口提交 / 发布：<已提交 / 已推送 | 无>
- 需要你处理 / 异常：<无 / 摘要>

<示例：「本轮合并 2 个分支（converge-a / converge-b），无未合并；归档 2 个 change，收口提交并推送完成；无异常」>

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| <branch> | <迭代目录名> | <change> | <needed 层列表 / 全 not_needed> | <迭代=ok / R=ok / D=ok / T=ok / 互引=ok> | 过 / 未过(<reasons>) | 已合并(--no-ff, <merge_sha>，形态 ok) / 未合并 / 冲突停 / 形态异常(<reason>) | 成功 / 失败(原因) |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块，判据见 AGENTS-workbench.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断（未表态 = 未豁免）。**唯一例外**：纯文档豁免成立（页脚声明 `**形态**：纯文档` + 机械复核本轮 diff ⊆ 白名单通过，判据 AGENTS-docs.md §1.8「纯文档迭代豁免」）→ G3 判 `not_applicable`（计划表态列记「纯文档豁免」，声明与复核结论 `pure_doc` 留痕本行）。
- 三件套列取值与 `docs_triad` 输出字段一一对应（`ok` / `missing` / `unfilled` / `structure` / `template-broken` / `broken` / `exempt`（纯文档豁免成立，全字段同值）；R=requirements / D=design / T=test-plan / 互引=cross_refs），任一非 `ok` / `exempt` 即门禁未过。
- 证据寻址：按 `summary.json` 的 `code_fingerprint` 在迭代内 `dev-notes/feature/<迭代>/test-reports/latest/**` 定位，目录名只是组织标签；采信来源见判定输出的 `evidence_source`。
- 门禁未过 → 不合并，原因记入「未合并（原因）」。
- 合并结果列 [必须] 来自 `../_shared/worktree_merge_form.py` 输出：`形态 ok` 记 `merge_sha`；`形态异常(<reason>)` 记判定器 reason；[禁止] 无判定器输出直接填「已合并」。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| <迭代目录名> | <全覆盖 / 缺口：R-<n> 未落技术决策 / 未落通过标准> | 对齐 / 不对齐 | <AI 判定依据> |

- 机械齐备（`docs_triad` 全 `ok`）通过后由 AI 逐迭代判定并留痕（语义判据见 AGENTS-docs.md §1.8），与门禁同刻填实；不对齐即门禁未过，不合并。纯文档豁免迭代（三件套全 `exempt`）无三件套可对齐，本表结论记「豁免」。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| <change 名> | 过(<计划表态摘要>) / 未过(<未过项>) | 已归档 / 失败(<错误>) | 已合并进主 spec | 是 / 否(原因) |

- 归档先于收口提交执行；归档产物随收口提交（**仅本次产物路径**）入库。`openspec archive` 报错 → 记「异常」，停下。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| <M 或 master worktree> | `integrate: <关联 change 主题> master 收口` | 成功 / 失败(原因) | T1 结构提交：归档产物随此提交入库；hash 由 git log 提供，不写入报告 |
| <M 或 master worktree> | `docs(admit): 集成收口报告骨架 <时间戳>` | 成功 / 失败(原因) | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 报告骨架）；HEAD 领先 `origin/master` → 发布；两者解耦，in-progress change 不门控。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 / 未执行(不适用) / 未执行(待 T2) | <结果 / 原因> |
| unit | 已执行 / 未执行(不适用) / 未执行(待 T2) | <N passed / N failed / 原因> |
| integration（系统内） | 已执行 / 未执行(不适用) / 未执行(待 T2) | <结果 / 原因> |
| e2e | 已执行 / 未执行(不适用) / 未执行(待 T2) | <结果 / 原因> |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认，[禁止] 继承计划 `not_needed`（判据 = `../../_shared/references/gate-rubric.md` 的 `waiver` 行）。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| <unit / systest / e2e> | <一句话可复核理由> | <人> | <YYYY-mm-dd HH:MM> |

### T2 证据门禁

> T2 证据入库前复跑门禁（`../aind-feature-admit/references/integration-standards.md` §六）；任一无红才可提交，[禁止] 把红树证据入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 / rc=N | <红因 / -> |
| `check_norms.py` | rc=0 / rc=N | <红因 / -> |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行，替代旧「合并后回收」/「待归档会话」分表。`object_type` / `last_action` / `next_action` [必须] 引用契约 A / B 表；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <短 id> | <A 表 object_type> | <identity> | <ephemeral / durable / released> | <repo / host / machine> | <qualify / admit> | <C 状态闭集> | <B 表 action> | <B 表 action / -> | <路径 / 输出指针> | <null / blocked-host 等> | <null / 原因> | <null / plan / gate / human / policy> |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| <branch> | <迭代目录名> | <change> | <needed 层列表 / 全 not_needed> | <测试计划/报告缺失 / 有失败 / 任务未勾完 / change 未完成（in-progress）/ 文档豁免失效 / config 不一致 / 分支绑定违规（堆叠分支）/ 迭代解析失败 / 三件套缺失 / 三件套未填 / 三件套结构不符 / 三件套互引断裂 / 纯文档豁免复核未通过（越界 / 不可复核）> |

## 内容面审计

> 按迭代页脚 `**内容面**`（缺省 `code`）调用对应审计 skill 的结论；`code` 面无需填本表。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| <迭代目录名> | article / norm / design / mixed | aind-article-validate / aind-project-audit / aind-project-audit | <findings 数 / 判定板摘要 / 豁免理由> | <路径> |

## 异常

| 停止点 | 原因 |
|--------|------|
| <门禁/合并/归档/收口提交与发布/集成验证> | <git 失败 / 合并冲突 / 归档报错 / 标准缺失 / 显式中断> |

## 图例

- 短把手：M = <master worktree 完整路径>（完整路径只在图例出现一次）。
```

## 填写规则

- **要点**：结论先行，3 条以内；汇总合并 / 归档 / 收口发布 / 待处理异常；短句一句一断言（密度对齐骨架内示例句，[禁止] 照抄示例内容）。
- **合并**：门禁通过的 `pending_merge` 对象一行，记录门禁结果与合并/推送。
- **归档**：`archives` 中 `archive_ready` 的 change 一行，如实记录；报错 → 「异常」。
- **收口提交与发布**：master 提交 / 发布结果；未执行记原因。
- **master 集成验证结果**：部署 + 三层测试（unit / 系统内 / e2e）结果；未执行记原因（三态）。
- **追加**：T2 只填空与追加；[禁止] 改写 T1 已记录的判定，确需修正时追加「更正」行并写明原因。
- **T2 豁免与证据门禁**：两表均为 T2 追加面；豁免表未落行即视为「未豁免、按 profile 全跑」；门禁表未落行即视为「未复跑、证据不得入库」。
- **未合并（原因）**：只列门禁拦下的质量类原因（`reasons` 多项）。
- **三件套列与语义对齐**：三件套列照抄 `docs_triad` 判定值；「三件套语义对齐（AI 判定）」逐迭代记链覆盖结论与理由，与门禁同刻判定、T1 填实。
- **格子锚点化**：判定依据列（如「理由」）写条款锚（`文件 §锚`）+ 短事实，[禁止] 在单元格内铺陈完整论证；完整论证移至该节尾说明段（人读区）。
- **短把手**：worktree 用 `M` = master；完整路径只在「图例」出现一次。
- 报告 [必须] 独立于被删除的会话存在。

## 版本记录

- 2026-11-16：增「T2 豁免」与「T2 证据门禁」两张追加表（计划 waiver 与 T2 覆盖分离 + 证据入库前复跑门禁）。

- 2026-10-04：初版（从 `aind-env-tidy` 的合并/归档/M 链报告小节拆出）
- 2026-10-06：迁入 `_shared/templates/`（报告结构唯一权威），补「master 集成验证结果」小节
- 2026-10-09：双面重构（结论先行「要点」节；worktree 短把手 `M` + 图例）
- 2026-10-21：T1 报告骨架（集成验证四行第三态 `未执行(待 T2)`）；收口提交表分结构 / 骨架两行；补 T2 追加规则
- 2026-11-05：补三方案槽位（门禁表「三方案」列、未合并原因枚举追加三方案值、「三方案语义对齐（AI 判定）」小节），取值与引擎 `docs_triad` 输出对齐
- 2026-11-08：随迭代键改造对齐——增「迭代」列，三方案改为三件套（R=requirements / D=design / T=test-plan），取值改为 `ok` / `missing` / `unfilled` / `structure` / `template-broken` / `broken`
- 2026-11-08：受众三面声明（人读面 / 交接面 / 机器读面落点，见 `norms/core/AGENTS-writing.md` §11.1）+ 要点示范句 + 填写规则增「格子锚点化」
- 2026-11-08：随 dev-notes 动作分类学改版——落盘路径改 `governance/<YYYYmmdd-HHMMSS>/report.md`；三件套取值枚举加 `exempt`；门禁判据补纯文档豁免唯一例外（G3 `not_applicable`）；未合并原因枚举加「纯文档豁免复核未通过」；语义对齐结论加「豁免」取值
- 2026-11-09：随分支绑定门禁——门禁判据补「分支绑定基数」（`branch_binding`，判据 AGENTS-workbench.md §六）；未合并原因枚举加「分支绑定违规（堆叠分支）」
