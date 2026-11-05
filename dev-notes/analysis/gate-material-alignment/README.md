# 审计报告：qualify/admit 材料链口径一致性

> 主题目录：gate-material-alignment。审计对象为材料链五方的口径一致性：`norms/AGENTS-*.md`（规范语义权威）↔ `skills/_shared/worktree_merge_check.py`（共享引擎）↔ `skills/and-feature-{qualify,admit}/`（skill 标准）↔ `skills/_shared/templates/`（报告模板）↔ `openspec/changes/archive/`（归档裁定）。
> 本报告为只读审计产物（迭代层 `analysis/`，`norms/AGENTS-docs.md` §1.8）：全程不修改任何实现或规范，修复以种子清单移交后续 change。
> 承载 change：openspec change `audit-qualify-admit-materials`（需求 `../requirements/audit-qualify-admit-materials/README.md`，技术方案 `../proposals/audit-qualify-admit-materials/README.md`）。
> 最后更新：2026-11-05

## 一、审计基线与范围

| 项 | 值 |
|----|----|
| 审计基线（master） | `e6df1b0d8a392aec2fbe08f5ad67e7c5091c47f6`（2026-11-05T20:41:40+08:00 提交） |
| 基线记录时刻 | 2026-11-05T23:06:14+08:00（apply 开工） |
| 执行分支 | `feature/audit-qualify-admit-materials`（专属 worktree，基线之上仅本 change 产物） |
| 证据锚定 | 全部证据相对基线 commit，双锚（提交号 + 符号名）；审计期间 master 前进不回溯重审 |
| 写入面 | 仅 `dev-notes/` 三方案 + 本报告目录 + change 自身产物；`skills/`、`norms/`、引擎脚本零改动 |

范围锚定：材料链现状（含 `4eed2ab` 合并事故链），不追查无关历史合并；五维协议见 change design.md D2。

## 二、假设与方法

假设：材料链五方对同一语义应给出一致陈述；规范是语义唯一权威（`norms/AGENTS.md` §六.7），引擎、标准、模板、裁定从属。凡从属面与规范冲突、或从属面互相对同一语义陈述不一，记为不一致候选。

方法：

1. 机器比对优先：规范文本的括注清单、枚举值与引擎常量逐字比对；以合法 / 畸形样例喂引擎解析器核对行为。
2. 声明面逐条核对：skill 标准与模板的每条声明 → 引擎 JSON 字段 / CLI 参数 / 函数签名核对。
3. 三方字段比对：模板 ↔ 标准体例 ↔ 实际产物。
4. 悬空引用扫描：被引用而无定义读点 / 生产者的条款，逐条附引用原文。
5. 裁定 ↔ 树核对：「已落地」声称逐条对实际树核对。

判定态三选一：证实（不一致实锤）、证伪（口径实际一致，候选误报）、无法判定（证据不足，入残留疑点）。每条 finding 附 `<file>:<行号>` + 提交号 + 符号名证据。

## 三、种子证据复核（任务 2.2）

提案阶段三个种子 finding 在 apply 期逐条复核，行号以基线树重核，全部证实；其中两处提案表述经复核细化修正，详见 F2 / F1 修正记录。

### 3.1 F1 指纹排除口径：规范 vs 引擎 vs 裁定

| 侧 | 证据 | 内容 |
|----|------|------|
| 规范 | `norms/AGENTS-test.md:130`（§3.2「代码指纹」条；引入提交 `a810f6d`） | 「排除证据目录自身、测试计划目录与治理报告目录等非被测产物」 |
| 引擎 | `skills/_shared/worktree_merge_check.py:118`（`FINGERPRINT_EXCLUDES`；master 侧 `5a8a8ab`） | `("dev-notes/test-reports/", "dev-notes/governance/")`——无 `test-plans/` |
| wire 意图 | `git show a810f6d:skills/_shared/worktree_merge_check.py` | 同名常量为三剔除（含 `"dev-notes/test-plans/"`），被合并丢弃 |
| 裁定 | `openspec/changes/archive/2026-11-05-wire-test-plan-gate/archive-ruling.md:8` | 「wire 分支引擎增量（指纹三剔除）与 master 较新立法冲突，经用户确认取 master 侧（保留 docs_triad 与『证据指纹必须覆盖含计划的树』立法）」 |
| 引擎注释立法 | `skills/_shared/worktree_merge_check.py:116`（`FINGERPRINT_EXCLUDES` 上方注释） | 「它们是被验证对象的一部分，证据指纹必须覆盖含计划的树」 |

复核结论：证实。矛盾结构为二对一——引擎常量与归档裁定互相一致（计划留在指纹内），规范 §3.2 唯一权威语义（排除测试计划目录）孤立在外。

根因细化（半截合并）：合并 `4eed2ab`（Merge branch 'feature/wire-test-plan-gate'，亲本 `5bbe048` × `59ab025`）在冲突消解时**声明层取 wire 侧、可执行层取 master 侧**——`norms/AGENTS-test.md` 保留 wire 新文本（§3.2 排除测试计划目录），而配套的引擎常量与 qualify 读面增量被丢弃。声明与实现自此失配。

修正记录：提案阶段「三方互相矛盾」的表述不精确——引擎与裁定一致，矛盾集中于规范 ↔ （引擎 + 裁定）。另发现：`5a8a8ab` 时刻规范文本（「排除证据目录自身」）与引擎（已排除 `governance/`）在治理报告上已有漂移，wire 的规范行本可一并修复该漂移；合并后恰好只剩 `test-plans/` 一处失配。

### 3.2 F2 表态消费条款悬空

消费面（悬空引用三处，均引「计划表态段显式豁免（`stance: not_needed`）不产生证据义务」的消费语义）：

- `skills/and-feature-qualify/references/verify-standards.md:58`（§三 闭环流程「不适用」行）
- `skills/and-feature-qualify/references/verify-standards.md:117`（§六 覆盖义务）
- `skills/and-feature-qualify/references/verify-standards.md:165`（档位表「分层测试」行）

读点缺失取证：verify-standards 全文无「读取测试计划表态段」的步骤定义（§六 L106 起只有消费语义）；`skills/_shared/references/verification-pipeline.md` 对「表态 / 计划 / test-stances」零命中（Select-String 全文扫描）。

谱系（修正提案表述）：

1. 消费引用生于 `182e84f`（declare-test-activation-and-carrier，2026-11-01）——悬空自该提交起即存在。
2. wire `a810f6d` 首次落地读面：verify-standards §二 计划读面 + 优先级链（「显式输入 > 计划表态 > skill 默认」）+ `SKILL.md` layers 默认改「按测试计划表态段装配」（v2.2 → v2.3，2026-11-04）。
3. 合并 `4eed2ab` 丢弃读面，悬空态复发：`git diff 5a8a8ab HEAD -- skills/and-feature-qualify/` 为空，当前树 qualify 面与合并前 master 侧逐字节一致。
4. 版本号撞车：当前 verify-standards 页脚 v2.3（2026-11-05）与 wire 版 v2.3（2026-11-04）同号异内容——两侧各自升版，合并取 master 侧后版本号未反映内容回退。

附带活体证据：本审计测试计划（`dev-notes/test-plans/audit-qualify-admit-materials/README.md`）三层 `not_needed` 已被引擎 `extract_declared_stances`（`worktree_merge_check.py:174`）正确解析（返回三态、error 为 None），且引擎 `docs_triad`（`worktree_merge_check.py:779`）对本 change 三方案判定全 ok——机械消费面（合并门禁）健在；悬空的是 qualify 流程的验证层装配读面。

复核结论：证实。

### 3.3 F3 裁定书与树不符

- 声称：`archive-ruling.md:7`「qualify 侧计划读面与指纹口径：qualify SKILL/verify-standards 及引擎 FINGERPRINT_EXCLUDES」。
- 树现状：qualify SKILL / verify-standards 无任何计划读面（F2 已证）；指纹排除面的常量在引擎 L118、规范语义在 `norms/AGENTS-test.md:130`，均不在声称位置。
- 同文件对照：L6 声称（计划表态门禁 = 引擎 `plan_text_of` / `extract_declared_stances` / `plan_source` + 规范 §1.3）与树相符（引擎 L154 / L174 处两函数在位，本审计已实测调用）。
- 复核结论：证实——L7 声称与树不符，L6 相符；裁定书内部一半实一半虚。裁定书随归档冻结，勘误路径是开放问题（design.md Open Questions，移交种子清单）。

## 四、维 1：规范 ↔ 引擎常量

### 4.1 比对一：§3.2 括注排除清单 vs `FINGERPRINT_EXCLUDES`

规范文本解析（`norms/AGENTS-test.md:130`）：排除对象列举 = 「证据目录自身、测试计划目录与治理报告目录」，映射到目录集合 = `{"dev-notes/test-reports/", "dev-notes/test-plans/", "dev-notes/governance/"}`。引擎常量（`worktree_merge_check.py:118`）= `("dev-notes/test-reports/", "dev-notes/governance/")`。

```text
差集 = 规范集合 - 引擎集合 = {"dev-notes/test-plans/"}
```

判定：证实（F1.1，即种子 F1 的机器比对口径；severity 高——指纹口径直接影响证据失效判定与门禁放行）。

### 4.2 比对二：§1.3 三态语义 vs `extract_declared_stances` 行为

以八组样例喂解析器（探针脚本，读仓库内引擎源码，样例不入库）：

| 样例 | 规范预期（§1.3） | 引擎实测 | 判定 |
|------|------------------|----------|------|
| 合法段三层全 `needed` | 三层激活 | `{'unit': 'needed', 'systest': 'needed', 'e2e': 'needed'}`，error None | 一致 |
| `not_needed` 无 `reason` 行 | 空 reason 视同 `needed` | 归一为 `needed` | 一致 |
| `not_needed` + `reason:` 空白 | 视同 `needed` | 归一为 `needed` | 一致 |
| `not_needed` + `reason: ""`（模板引号风格空串） | 空内容 [禁止] 豁免 | 保持 `not_needed`（引号不剥离，`'""'` 视为非空内容） | 不一致（F1.2，低危） |
| fence 未闭合 | 畸形 fail-closed | 返回 error「fence 未闭合」 | 一致 |
| 未知层名 `smoke` | 从严 | 返回 error「layer 取值非法」 | 一致 |
| 无 fence / 空文本 | 段缺失视同全层 `needed` | 返回空 dict，由 `judge()`（`worktree_merge_check.py:833`，L856-857 注释）装配全层 `needed` | 一致 |
| 段内仅声明部分层 | 缺失层视同 `needed` | 解析器仅返回显式层，`judge()` 装配缺失层为 `needed` | 一致 |

判定：七组一致（证伪「解析器整体偏离 §1.3」的候选——解析行为与规范语义全面吻合）；一组不一致（F1.2：规范 §1.3 模板自身以引号风格书写 `reason: "<不需要的理由>"`，解析器不剥离引号，模板合规的空引号输入可获内容为空的豁免）。

### 4.3 比对三：层清单与载体常量

| 规范陈述 | 引擎常量 | 判定 |
|----------|----------|------|
| 层 = unit / systest / e2e（`norms/AGENTS-test.md` §1.2 层表、§1.3 fence） | `LAYERS = ("unit", "systest", "e2e")`（`worktree_merge_check.py:85`） | 一致 |
| 被测单位层义务取值 unit / systest（`norms/AGENTS-deploy.md:288`） | `UNIT_LAYERS = ("unit", "systest")`（`worktree_merge_check.py:99`） | 一致 |
| carrier 取值 local / in-image / shared-runner（`norms/AGENTS-deploy.md:288`） | `CARRIER_VALUES = ("local", "in-image", "shared-runner")`（`worktree_merge_check.py:103`） | 一致 |

判定：全一致（证伪「层 / 载体清单漂移」候选）。

### 4.4 维 1 小结

证实 2（F1.1 指纹排除差集，高危；F1.2 引号空串豁免，低危）、证伪 3（三态解析、层清单、载体清单均一致）、无法判定 0。

## 五、维 2：skill 标准 ↔ 引擎行为

### 5.1 G3 判据声明 vs `judge()` 输出面（integration-standards.md §三 L21-46）

| 声明（integration-standards.md） | 引擎实测（worktree_merge_check.py） | 判定 |
|----------------------------------|--------------------------------------|------|
| 数据源 = 计划（事前）+ 证据按 `code_fingerprint` 逐「层 × 被测单位」寻址（L33） | `resolve_evidence` 按 `*/latest/<层>/<单位>/summary.json` 模式寻址（L551-552），L568 指纹相等判定 | 一致 |
| 门禁只读 `summary.json` 四键 `status` / `code_fingerprint` / `carrier` / `counts.invalid_skips`，[禁止] 解析 `report.md`（L41） | `_evidence_result`（L574-597）只读 `status` / `counts` / `carrier`，指纹经 L568；引擎全文无 `report.md` 读取 | 一致 |
| 豁免矩阵：`needed` 层证据缺失 / `fail` / `not_executed` 阻断；`not_needed` 层一律放行（L38-39） | 模块 docstring L41-47 同语义；`judge()` 仅装配 `needed` 层义务（L654 起） | 一致 |
| 等价捷径：计划三层全 `not_needed` → G3 无需证据通过，其余判据照旧（L27） | 引擎 L47 同义；全 `not_needed` 时 `per_layer` 无义务、`docs_triad` 照判（本审计测试计划即活体样本） | 一致 |
| 同层多单位任一非 `pass` 即阻断；义务单位逐一对账，缺单位即缺证据；激活层无单位负义务 = 声明面矛盾阻断（L43） | L654 逐负义务单位对账 + L894「计划激活该层，但 test_units 无单位负该层义务」阻断 | 一致 |
| 代码指纹与待合并代码不一致 → 证据视同未执行（stale），[禁止]「之前跑过」放行（L45） | `_evidence_result` stale 语义（L575-580） | 一致 |
| `task_completeness` 只报数、不据此自动阻断，交人判（L29） | L846 注释明示「只报数，不据此阻断」+ L949 仅出字段，`reasons[]` 不含任务未完成 | 一致 |
| 完成度三态 `complete` / `incomplete` / `undecidable` 交人判（qualify SKILL.md L49 义务） | `completeness_verdict`（L738 起）三态；零任务集判 `undecidable` 防「零集恒真」静默绕过 | 一致 |

### 5.2 `docs_triad` 门禁声明 vs CLI 暴露面（qualify SKILL.md L51）

- 声明：机械面由 `docs_triad` 判定（任一 missing / hollow / broken 即阻断，reasons 直连补课路径）。
- 实测：`judge()` 内嵌 triad（L933），triad `reasons[]` 并入顶层 `reasons[]`（L934），JSON `docs_triad` 字段剔除 reasons 仅留状态（L950，避免重复）——「reasons 直连补课路径」经顶层 reasons 兑现。CLI（`main` L956 起）仅暴露 `--dir` / `--change` / `--changes-dir` / `--completeness-only`，无独立 triad 入口；但声明未要求独立入口，完整 `judge()` 即得 triad 判定。
- 判定：证实一致——提案阶段「CLI 无独立 triad 入口」疑点不构成声明与行为的不一致（判定面在 `judge()` 内完整可达）；triad-only 快查无入口是真实缺口，记建议项 F2.2（入种子清单）。

### 5.3 层激活语义分裂：qualify 执行面 vs admit 对账面（F2.1）

qualify 执行装配（SKILL.md L32 `layers` 默认「按 `AGENTS-test.md` §一（unit 必跑）」+ L34 默认链「本次输入 > skill 默认」）与 admit 对账（G3 按计划表态装配义务）之间无计划读面衔接：qualify 侧既可在计划声明 `not_needed` 的层上跑测试（超承诺，G3 不拦），也可在计划声明 `needed` 的层上不跑（默认链不含计划表态）——后者将确定性地在 admit G3 被拦「承诺未兑现」，材料链内无任何机制在执行前防住这一自相矛盾工作流。

根因同 F2（qualify 计划读面被合并丢弃），但本条是标准间语义分裂的独立实锤（不止引用悬空）：执行面与对账面对「哪些层激活」给出两套互不引用的答案。

判定：证实（F2.1，severity 中——确定性门禁失败的工作流存在，缓解因素是执行者可凭 verify-standards 消费条款自行读计划）。

### 5.4 维 2 小结

证实 1（F2.1）、证伪 8（5.1 表八项声明-行为对照全一致 + 5.2 调用面）、建议 1（F2.2 triad-only 入口缺失）。


## 六、维 3：模板 ↔ 标准 ↔ 产物

样本：测试证据取 master 最新（`dev-notes/test-reports/master/latest/`，指纹 `1961882`，T2 20261105-195827 回传）；治理报告取最新 env-tidy 产物（`dev-notes/governance/20261102-201657.md`）；收口报告取最新 admit 产物（`dev-notes/governance/20261105-195827.md` 与前一轮 `20261105-135617.md`）。

### 6.1 测试证据：`_shared/templates/test-report.md` ↔ `AGENTS-test.md` §3.2 ↔ 产物

| 对照 | 结果 | 判定 |
|------|------|------|
| `summary.json` 机器读面：模板 shape（L21-38）↔ 渲染面 `evidence_emit`（`deploy/deploy.sh:305-307`）↔ 真实产物（unit/andops、systest/andops、e2e 三份） | 逐字段一致：layer / unit / status / code_fingerprint / timestamp / counts 六桶 / carrier / reason；e2e `unit=null` + counts 全 `null`（未采集禁写 0）、carrier 省略不写 null，三处同语义 | 一致（证伪「机器面漂移」候选） |
| `report.md` 人读面：模板结构节（L48-86：摘要表 / 用例数变化 / 明细 / 关键风险）↔ 产物（`latest/unit/andops/report.md`：扁平五桶表，无摘要节 / 变化 / 明细 / 风险） | 全面不符；但模板 L5 已预先让渡权威（「实际渲染结构以入口 `evidence_emit` 产出为准」），渲染面 `deploy.sh:312-319` 与产物逐字一致 | 形式一致（证伪「违规」候选）；模板人读面结构节实为死文本，记建议项 F3.4 |
| 字段权威声明：模板 L5「字段约定的唯一权威在 `AGENTS-test.md` §3.2」↔ 规范 §3.2 必含字段清单（L124）↔ 模板与产物携带的 `timestamp` | `timestamp` 不在规范必含清单（L124 仅 layer / unit / status / code_fingerprint / counts / carrier / reason），但模板、渲染面、产物三方均携带，且 AI 门禁消费它（integration-standards.md L124「timestamp 与 Job 时间线冲突」复核项） | 不一致（F3.1，低危——权威声明与实际字段集不符） |
| `latest/` 滞留物：`latest/e2e/andops/summary.json`（2026-10-25、键 `app`、无 `unit` 键、旧指纹 `7a5c207`） | 不符当前模板 shape 与 §3.2（unit 必含 / e2e unit=null）；引擎 e2e 寻址模式只匹配 `latest/e2e/summary.json`（`worktree_merge_check.py:551`），该文件对门禁不可见，无消费方亦无清理机制 | 不一致（F3.2，低危——latest/ 内静默滞留模板外形状证据） |

### 6.2 治理报告：`governance-report.md` 模板 ↔ `governance-standards.md` §八 ↔ 产物

- 标准 §八（L96）声明结构唯一权威 = 模板、本文件不复述结构——权责切分清晰（证伪「标准复述模板结构」候选）。
- 样本 `20261102-201657.md`：标题、元数据七项（时间 / 应用 / 执行入口 / 操作档 / 规范版本 / 会话闲置阈值）、要点、总览（会话锚）、残区、契约小节 `## 候选对象（未合并）` 与 `## 派生残留（无主）` 标题逐字命中模板，消费契约面完好（证伪「契约小节漂移」候选）。
- 观察（不入 finding）：样本「应用」字段填 projectID 哈希而非 projectID（模板占位 `<projectID>`）；前一轮收口报告（135617）因 projectID 解析失败以人判口径补记——字段语义轻微漂移，模板未定义解析失败时的填法。

### 6.3 收口报告：`integration-report.md` 模板 ↔ `integration-standards.md` §八 ↔ 产物

- 模板八节（要点 / 合并门禁与合并 / 变更归档 / master 收口提交与发布 / master 集成验证结果 / 未合并（原因）/ 异常 / 图例）在两份样本中**全部在场**（证伪「模板节缺失」候选）。
- 但两份样本各自**新增了模板外整节**：`20261105-135617.md` L60「派生对象回收（合并后）」、`20261105-195827.md` L15「宽松模式覆盖记录（决定留痕）」。模板 L5 仅授权人读层「自由重排」，未授权新增小节；而模板自称结构唯一权威（L3）。
- 上游根源：标准确有对应义务而无模板落点——integration-standards.md L13 / L57-60 赋 admit「合并后回收目标机三派生对象」义务（governance 模板 L7 亦声明该结果由收口报告记录），integration-report.md 却无对应小节；宽松模式覆盖留痕（195827 实际发生）同样无位。标准要求记录、模板不设位、产物即兴发挥——结构漂移实锤。
- 判定：不一致（F3.3，中危——真实发生的记录义务在结构权威中无落点，两份样本已各自即兴增节）。

### 6.4 维 3 小结

证实 3（F3.1 timestamp 权威错位、F3.2 latest/ 滞留物、F3.3 标准义务无模板落点）、证伪 4（summary.json 机器面三方一致、report.md 权威让渡、治理契约小节、收口八节齐备）、建议 1（F3.4 模板人读面结构节失准）、观察 2（应用字段填法漂移 ×2）。


## 七、维 4：消费链完整性（悬空引用扫描）

方法：机器可判定面（路径级引用解析、引擎符号存在性、共享脚本存在性、装配面镜像一致性、§锚目标存在性、标准版本号引用）+ 语义面（被引用而无定义读点 / 生产者的条款，AI 判定附原文留痕）。

### 7.1 机器可判定面（脚本扫描 `skills/` 全部 90 个 .md，361 条路径引用）

| 检查 | 结果 | 判定 |
|------|------|------|
| 文件级路径引用存在性 | 361 条引用，除占位符样例（`<env>`、`AGENTS-x.md`、`deploy/*` 等模板形态）外零真实缺失 | 证伪「引用指向不存在文件」候选 |
| 引擎符号引用（docs_triad / judge / extract_declared_stances / plan_text_of / plan_source / evidence_source / task_completeness / code_fingerprint / completeness_verdict / per_layer / per_check / FINGERPRINT_EXCLUDES） | 全部存在于 `worktree_merge_check.py` | 证伪「符号悬空」候选 |
| 引用的 `_shared` 脚本（7 个：local_copy_sync / worktree_branch_changes / worktree_classify / worktree_gate / worktree_inventory / worktree_merge_check / worktree_ops_gate） | 全部存在 | 一致 |
| 装配面镜像一致性（`skills/` vs `.opencode/skills/`） | 逐字节一致（唯一差异为探针运行产生的 `__pycache__`，已清除并复原） | 证伪「装配面漂移」候选 |
| §锚目标（抽查 §10.1 / §4.2 / §4.3 / §3.1 / §3.2 / §六 / §八） | 全部命中实际标题（含 `AGENTS-deploy.md` 中文章 + 阿拉伯小节混编下的 `### 10.1`） | 一致 |
| 报告引用的标准版本号（治理 v2.1、收口 v2.6） | 与两份 standards 页脚一致 | 一致 |

### 7.2 语义面一：相对深度约定混用（F4.1，证实）

`references/` 内文件引用共享资产时混用两种相对基准，且仓库无任何规范声明基准约定（`AGENTS-skill.md` §四 只定义目录与指针义务，未定义路径基准；`AGENTS.md` §六.4 与 `AGENTS-skill.md` L48 的引用示例均为仓库根相对风格 `./norms/...` / `./skills/_shared/...`）：

- `skills/and-env-tidy/references/governance-standards.md` **同文件两种深度**：L19 / L44 / L121 用 skill 根相对（`../_shared/references/classify-contract.md`、`../worktree_classify.py`——自文件落位解析不可达），L96 / L102 / L118 用文件落位相对（`../../_shared/templates/governance-report.md`——自 skill 根解析不可达）；两者随包分发语义下仅后者在两种布局（仓内 / `.opencode/` 装配面）下均稳定。
- 同类跨文件：`skills/and-feature-qualify/references/verify-standards.md`（模板引用 `../_shared/templates/test-report.md`）、`skills/and-feature-admit/references/integration-standards.md`（`../_shared/references/base-definition.md` 等）、`skills/and-env-ready/references/readiness-standards.md` L139（`../and-machine-manage/references/machine-standards.md`）。
- 另有裸名引用（governance-standards.md L40 / L76「见其 `references/integration-standards.md`」）无路径前缀，机器不可解析（人读可意会）。

判定：证实（F4.1，低危——AI 读者可语义消解，但指针句的机器可判定性受损；目标文件全部存在，无真悬空）。机器断言落点建议见种子清单（path resolver 按「文件落位相对」基准校验）。

### 7.3 语义面二：表态消费条款悬空（即种子 F2，本维收录为消费链证据）

verify-standards.md L58 / L117 / L165 三处消费「计划表态段豁免」语义而全文无读点定义，`verification-pipeline.md` 零命中（取证见 §3.2）——本维机器面与语义面交叉确认，悬空态当前存活。

判定：证实（同 F2，不重复计数）。

### 7.4 维 4 小结

证实 2（F2 消费悬空〔种子〕、F4.1 深度约定混用）、证伪 6（文件级引用、引擎符号、共享脚本、镜像一致性、§锚、版本号引用）、残留声明：语义面穷尽性有限，未覆盖面随残留疑点节显式承载。


## 八、维 5：归档裁定 ↔ 树现状

### 8.1 样本与裁定书形态

宽松模式归档的三个 change：wire-test-plan-gate（有 `archive-ruling.md`）、add-host-liveness-probe（有）、backfill-stranded-test-plans（无）。裁定书在归档中本就稀罕（抽查 24 份 2026-08 至 09 归档全无），裁定义务仅适用于「delta 目标 capability 已退役」场景（integration-standards.md L72-74，要求「在该 change 内记」裁定并写入收口报告）。退役声明链核实：归档 change `2026-10-25-remove-specs` 在位、根 `AGENTS.md` §六.9（L122「openspec 不设 specs」）在位。

### 8.2 wire 裁定书逐条（跨引 §3.3 细化）

L3 / L4 / L6 / L8 与树相符（裁定 --skip-specs 与 `9070b5d` 归档移动一致；主 spec 不存在见 8.4；引擎 `plan_text_of` / `extract_declared_stances` / `plan_source` 在位已实测；合并冲突处置留痕与 `4eed2ab` 亲本一致）；L7 与树不符（qualify 计划读面声称，即种子 F3 / F2）。判定：部分证实。

### 8.3 liveness 裁定书逐条

| 声称 | 树现状 | 判定 |
|------|--------|------|
| L6 探针声明面（probe_roots / probe_depth / probe_budget_seconds）与孤儿候选义务 | `skills/and-localenv-govern/SKILL.md:56-58` 三参数在位 | 相符 |
| L7 清理侧契约 | `skills/and-localenv-govern/references/cleanup-standards.md` 在位 | 相符 |
| L8 实现提交 fa64c0c、cb892f9 | `git cat-file -e` 双双命中 | 相符 |

判定：声称全真。

### 8.4 F5.1 证伪：`openspec/specs`「存在」疑云

审计中 `Test-Path openspec/specs` 返回 True，疑似与裁定书「主 spec 不存在」及 AGENTS.md §六.9 冲突。取证定性：`Get-ChildItem -Force` 零子项（磁盘空壳）；`git ls-tree HEAD openspec/specs` 输出为空（git 树完全不含 specs）；`git status --porcelain openspec/` 无记录（非未跟踪变更，git 不跟踪空目录）；触及该路径的历史提交（`2bc3d21` / `1d980d9` / `777a52c` / `b9d5a5b` / `427e34b`）全部为删除面（`2bc3d21` 即 remove-specs 13 份删除，`1d980d9` 尾删 `and-host-govern/spec.md` 409 行）。

判定：证伪——裁定书「主 spec 不存在」与树现状一致；磁盘空壳目录是 git 不跟踪的文件系统残留，不构成 specs 层存在（观察项：可在后续环境治理中清空壳目录，不入 finding）。

### 8.5 F5.2 证实：195827 收口报告要点声称失真

- 声称（`dev-notes/governance/20261105-195827.md:12`）：「归档：3 个 change（……前两者 delta 按 §五『被取代』裁定 --skip-specs，裁定留痕随 change 入 archive/）」——「前两者」含 backfill-stranded-test-plans。
- 树现状：backfill **全历史零 delta**（`git log --all -- openspec/changes/backfill-stranded-test-plans/specs` 零提交；合并提交 `4eed2ab` 树中该 change 仅 5 个文件、无 specs/）；其 `.openspec.yaml` 的 `skip_specs: true` 为出生声明（created 2026-11-04），非归档裁定。§五 L72 裁定三态以「change 存在 delta」为前提——backfill 不落入裁定路径，**无裁定书是合规而非缺失**。
- 内部矛盾：同报告 L53 归档表格对 backfill 的记载本身精确（「skip_specs（yaml 声明，无 delta）」），L12 要点叙述与 L53 表格、与树现状双重不一致。
- 附带核实一：195827 L11「原门禁 reasons 全文留痕」为真（L87-95 四行详细 reasons，含指纹 `2def3e2` 无命中、wire 三方案缺失明细）。
- 附带核实二：L33-37 冲突裁定留痕「6 个逻辑文件取 master 侧」与树相符——L37 显式把 `AGENTS-test.md` 列为**非冲突正常并入**（wire 侧文本幸存，与 `4eed2ab` 实测一致），疑点证伪；但 L37 同段「wire 引擎增量由 master 更新版本承载」为失真声称——master 并未承载该增量（引擎常量、引擎测试、qualify 读面、指纹指针句全部丢弃，见 8.6），此为 F1 / F2 悬空态的直接叙述根源。
- 判定：证实（F5.2，中危——收口报告两处声称与树不符：L12 backfill 裁定路径误并（低）、L37 「承载」声称与丢弃事实相反（本条实质）；裁定书与收口报告随归档冻结，失真永久留痕且曾被后续审计面引用为权威）。

### 8.6 裁定核对附带发现：wire 被丢弃增量全谱（修订 F1 / F2 根因粒度）

裁定书 L8 与 195827 L11 均把合并取舍表述为「引擎增量取 master 侧」；逐文件对 `a810f6d`（wire 实现）与现行树比对后，实际丢弃面为 **5 个文件的可执行 / 消费面**，幸存面仅规范声明 1 处：

| wire 增量 | 现行树状态 |
|-----------|-----------|
| `worktree_merge_check.py` `FINGERPRINT_EXCLUDES` 三剔除 | 丢弃（L118 两剔除） |
| `test_worktree_merge_check.py` `test_code_fingerprint_ignores_plans_and_governance_dirs` | 丢弃；master 侧 `test_code_fingerprint_ignores_governance_but_not_triad`（L544）断言**相反方向**（三方案留在指纹内） |
| `and-feature-qualify/SKILL.md` layers 默认链 + 计划读面义务 | 丢弃（L32 仍「§一 unit 必跑」） |
| `verify-standards.md` §二 计划读面 + 优先级链 + 指纹指针句 | 丢弃（v2.3 撞号，见 §3.2） |
| `integration-standards.md`「指纹排除面语义唯一权威 = §3.2」指针句 | 丢弃（v2.6 撞号：wire 2026-11-04 vs master 2026-11-05） |
| `norms/AGENTS-test.md` §3.2 wire 文本 | **幸存**（L130 三剔除） |

此发现修订根因表述：`4eed2ab` 不是单文件取舍，而是「声明面全取 wire、可执行面全取 master」的系统性半截合并；若 wire 的 integration-standards 指针句幸存，当前 G3 标准至少会显式声明指纹语义权威（尽管指向的是与引擎相抵的规范条）。种子清单的修复粒度据此修订为「wire 全增量重落 + 二对一立法分叉的人定」。

### 8.7 维 5 小结

证实 1（F5.2：L12 backfill 路径误并 + L37「承载」声称失真）、证伪 1（F5.1 specs 空壳疑云）、裁定书声称核实为真 8 条（wire 4 + liveness 全部）、195827 reasons 留痕与 6 文件冲突处置留痕为真；附带产出 wire 增量全谱（8.6，并入种子清单输入）。



## 九、被证伪项

审计全程共排除 14 个不一致候选。逐项判决如下（判定均为「口径实际一致，候选误报」；证据锚见对应节）：

| # | 被证伪候选 | 判据（跨引） |
|---|-----------|--------------|
| 伪 1 | 表态解析器整体偏离规范 §1.3 三态语义 | 八组样例七组一致（§4.2）：合法段、无 reason、空白 reason、缺层、未闭合 fence、未知层、无段的行为全部与规范吻合 |
| 伪 2 | 层清单 / 载体常量漂移 | `LAYERS` / `UNIT_LAYERS` / `CARRIER_VALUES` 与规范逐字一致（§4.3） |
| 伪 3 | G3 门禁声明与引擎行为不符 | 八项声明-行为对照全一致：数据源寻址、四键只读、豁免矩阵、等价捷径、逐单位对账、stale 语义、task_completeness 只报数、三态 verdict（§5.1） |
| 伪 4 | `docs_triad` 判定面断裂 | `judge()` 内嵌 + 顶层 reasons 透出，声明可达（§5.2） |
| 伪 5 | `summary.json` 机器读面三方漂移 | 模板 ↔ `evidence_emit` 渲染面 ↔ 产物逐字段一致（§6.1） |
| 伪 6 | `report.md` 人读面渲染违规 | 模板 L5 预先让渡权威给渲染面，渲染面与产物一致（§6.1；模板结构节失准另记建议项 F3.4） |
| 伪 7 | 治理报告契约小节漂移 | `## 候选对象（未合并）` 与 `## 派生残留（无主）` 标题在最新样本逐字命中（§6.2） |
| 伪 8 | 收口报告模板节缺失 | 八节在两份样本全部在场（§6.3；模板外增节另记 F3.3） |
| 伪 9 | 文件级路径引用悬空 | 361 条引用除占位符样例外零真实缺失，目标文件全在（§7.1） |
| 伪 10 | 引擎符号 / 共享脚本悬空 | 13 个符号、7 个 `_shared` 脚本全部存在（§7.1） |
| 伪 11 | 装配面镜像漂移 | `skills/` 与 `.opencode/skills/` 逐字节一致（§7.1） |
| 伪 12 | §锚失效 / 标准版本号引用失真 | 抽查锚全命中实际标题；报告引用 v2.1 / v2.6 与页脚一致（§7.1） |
| 伪 13 | specs 层仍然存在（F5.1） | git 树零 specs、磁盘仅空壳残留、历史提交全为删除（§8.4） |
| 伪 14 | 195827「6 文件取 master 侧」与 norms wire 文本幸存矛盾 | L37 显式将 `AGENTS-test.md` 列为非冲突正常并入，与 `4eed2ab` 实测一致（§8.5 附带核实二） |

结构性观察：被证伪项高度集中于「机械可判定面」——引擎常量、解析器行为、G3 判定、机器读证据面、路径与锚点全部健在；不一致全部落在「声明面 ↔ 可执行面的跨层衔接」与「叙述性声称 ↔ 树现状」两类。这与半截合并的事故形态（声明面幸存、可执行面丢弃）互为印证。


## 十、残留疑点

按 D4 口径，以下各项证据不足或属本审计协议未覆盖面，不判证实亦不判证伪，显式承载：

1. **语义面穷尽性边界**：维 4 语义扫描覆盖「被引用而无读点 / 生产者」类悬空；未做声明-行为对照的面包括——`_shared` 其余 6 个脚本（worktree_branch_changes / worktree_classify / worktree_gate / worktree_inventory / worktree_ops_gate / local_copy_sync）与消费其输出的 skill 声明、`deploy.sh` 渲染面除证据链主字段外的字段级契约、openspec 钩子表与引擎参数的对应。这些面存在与 F2 同构悬空的理论可能，留待后续专项审计或种子 S4 的机器断言覆盖。
2. **F1.1 修复方向的立法分叉（待人定，本审计不裁决）**：「测试计划是否计入证据指纹」存在真实立法冲突——规范 §3.2 L130（排除）vs 引擎注释 L116-117 + master 侧测试 `test_code_fingerprint_ignores_governance_but_not_triad`（L544，含计划）+ 归档裁定书 L8（含计划）的二对一结构。改任何一侧都要同时动测试与裁定叙事，方向选择属立法决策。
3. **治理报告「应用」字段填法漂移（观察级）**：模板占位 `<projectID>`，实际样本出现 projectID 哈希（20261102-201657）与人判口径（135617 解析失败补记）两种填法；模板未定义解析失败时的填法。影响面小（单字段、人读层），未构成独立 finding。
4. **冲突 6 文件中 `deploy/deploy.sh` 的 wire 侧增量未逐项复核**：195827 L35 将其列入冲突清单，但 wire 实现提交 `a810f6d` 的 stat 不含 deploy.sh（该增量应来自 wire 分支携带的其他提交）；本审计对渲染面的核对（§6.1）已确认现行渲染面与模板、产物一致，wire 侧原始增量是否全数丢失未展开。
5. **基线时效**：全部证据锚定基线 `e6df1b0`（§一）；审计在本 change 专属 feature worktree 隔离执行，期间 master 未前进；基线之后的并行合入不在本报告覆盖内。


## 十一、修复种子清单（移交后续 change）

### 11.1 证实 finding 总册（移交输入）

| 编号 | 摘要 | 严重度 | 权威锚 |
|------|------|--------|--------|
| F1.1 | 指纹排除差集：规范 §3.2 三剔除 vs 引擎 `FINGERPRINT_EXCLUDES` 两剔除（差集 `dev-notes/test-plans/`） | 高 | `norms/AGENTS-test.md:130` ↔ `worktree_merge_check.py:118` |
| F1.2 | 引号空串 `reason: ""` 不剥离，模板合规输入可获空理由豁免 | 低 | `worktree_merge_check.py:174`（`extract_declared_stances`） |
| F2 | qualify 表态消费条款悬空（L58 / L117 / L165 无读点；`verification-pipeline.md` 零命中）；v2.3 撞号 | 高 | `verify-standards.md:58,117,165` |
| F2.1 | qualify 执行装配面 vs admit G3 对账面层激活语义分裂，无读面衔接 | 中 | `SKILL.md:32` ↔ `integration-standards.md:35-39` |
| F3 | wire 裁定书 L7「qualify 读面在位」与树不符（同族见 F5.2） | 中 | `archive/2026-11-05-wire-test-plan-gate/archive-ruling.md:7` |
| F3.1 | `timestamp` 不在 §3.2 必含清单，但模板 / 渲染面 / 产物 / AI 门禁四方使用 | 低 | `norms/AGENTS-test.md:124` ↔ `test-report.md:27` ↔ `deploy.sh:277` ↔ `integration-standards.md:124` |
| F3.2 | `latest/e2e/andops/` 滞留模板外形状证据，门禁不可见、无消费方、无清理机制 | 低 | `dev-notes/test-reports/master/latest/e2e/andops/summary.json` |
| F3.3 | 标准回收义务无模板落点，两份收口报告各自即兴增节 | 中 | `integration-standards.md:57-60` ↔ `integration-report.md` ↔ `20261105-135617.md:60`、`20261105-195827.md:15` |
| F4.1 | `references/` 相对深度约定混用且无权威声明（同文件两种深度） | 低 | `governance-standards.md:19,44,121` vs `96,102,118` |
| F5.2 | 195827 收口报告 L12 backfill 裁定路径误并 + L37「wire 引擎增量由 master 承载」与丢弃事实相反 | 中 | `20261105-195827.md:12,37` |

建议项：F2.2（triad-only 无 CLI 入口）、F3.4（test-report.md 人读面结构节死文本）。

### 11.2 修复种子（候选 change 粒度）

| 种子 | 候选 change 粒度 | 覆盖 finding | 方向要点（交提案拍板） | 机器可判定断言落点建议 | 置信度 |
|------|------------------|--------------|------------------------|------------------------|--------|
| S1 | `re-land-wire-execution-face`：重落 `4eed2ab` 丢弃的 5 文件可执行面增量（8.6 全谱） | F1.1、F2、F2.1 | 前置裁决立法分叉（残留疑点 2）：若裁「计划计入指纹」则重落 qualify 读面与 SKILL/verify 增量、规范 §3.2 改回含计划表述；若裁「排除计划」则引擎 + 测试同步改，注释立法一并修订 | `test_worktree_merge_check.py`（wire 原测试在 `a810f6d` 可整段取回）+ qualify 读面行为断言（计划表态装配 `needed` / 豁免 `not_needed`）；升版消除 v2.3 / v2.6 撞号 | 高 |
| S2 | `clarify-empty-reason-syntax`（小粒度，可并入 S1） | F1.2 | 三选一：规范 §1.3 明示「引号内空串视为非空」／引擎剥引号／模板示例去引号风格 | 解析器单测补引号空串样例（现行为已实测可固化） | 高 |
| S3 | `archive-report-claims-hygiene`（小粒度） | F5.2、F3（同族预防） | 勘误机制立法或明示「历史快照」语义：收口报告 / 裁定书的「承载 / 落地」类声称在写入时点对树核对（AI 门禁检查项入 integration-standards §八）；已冻结文件不回改 | 机器断言弱（历史声称无法机械重验）；语义面交 `and-norm-audit` 类报告核对清单 | 中 |
| S4 | `report-template-alignment`（模板族收口） | F3.1、F3.3、F3.4 | ① §3.2 必含清单收编 `timestamp`（推荐——四方已用且 AI 门禁消费，改动单点）；② `integration-report.md` 增「派生对象回收（合并后）」与「宽松模式覆盖记录（决定留痕）」节；③ `test-report.md` 人读面结构节标注示例属性 | 模板 ↔ 渲染面字段 diff 校验可脚本化（模板 JSON 块键集 vs `evidence_emit` 产出键集）；结构节 ↔ 实产物节标题比对 | 高 |
| S5 | `latest-evidence-shape-guard`（一次性清理 + 守卫立法） | F3.2 | 删 `latest/e2e/andops/` 滞留物；立法「`latest/` 内出现寻址模式外路径即告警」 | 引擎或独立守卫按 `worktree_merge_check.py:14-15` 寻址模式扫描 `latest/` 树形状，模式外即记 notes | 高 |
| S6 | `references-path-baseline`（立法 + 存量改写） | F4.1 | `AGENTS-skill.md` §四 立法基准（推荐「文件落位相对」，随包双布局稳定）；改写混用点（`governance-standards.md` L19 / L44 / L121 及同类跨文件、裸名引用补前缀） | `check_skill_contracts.py` 增相对引用可达性校验（按立法基准解析，不可达即 fail） | 中高 |
| S7 | `triad-quick-check-entry`（微粒度，可并入 S1） | F2.2（建议） | CLI 增 `--triad-only`（triad 快查无独立入口） | 参数存在性 + 输出形状单测 | 高（优先级低） |

移交说明：种子均为粒度与断言落点建议，修复方向、优先级与 change 拆分由后续提案拍板；S1 与 S2 / S7 可合并为单一 change 以减少立法分叉的二次裁决。观察级残留（specs 空壳目录清理、「应用」字段填法）不入种子，分别交环境治理链与 S4 顺带处置。


## 十二、体例自检与只读边界留痕

### 12.1 体例自检（定稿实测，2026-11-05）

| 检查项 | 判据 | 实测结果 |
|--------|------|----------|
| 基调结构（`AGENTS-docs.md` §1.8） | 假设 → 数据 → 判决 | §二（假设与方法）→ §三-八（五维数据）→ §九-十一（判决三节）成立 |
| 水平线禁止（§1.4） | 代码块外无 `---` | 零命中（脚本扫描） |
| 标题层级递增（§1.4） | 无跳级 | 41 个标题，跳级 0（序列 `1, 2×3, 3…` 全程合法） |
| 代码块标注语言（§1.4） | 全部标注 | 唯一代码块（§4.1 差集）标注 `text` |
| 语言与标点（`AGENTS-writing.md` §8.3） | 中文全角标点、简体中文 | 中文语境半角逗号零命中；全文简体中文，技术术语保留英文 |
| 模态标记（根 `AGENTS.md` §六.3） | 仅 `[必须]` / `[禁止]` / `[推荐]` 三档方括号标记，英文情态词形 [禁止] 出现 | 英文情态词形零命中（判据原文见 `AGENTS.md` §六.3，本报告不复制该词形） |
| 判定态三选一（D4） | 证实 / 证伪 / 无法判定 | 全部 finding 三态归位；无法判定项入 §十 |

### 12.2 只读边界留痕

- **写入面全集**：`dev-notes/requirements|proposals|test-plans/audit-qualify-admit-materials/`（迭代三方案）、`dev-notes/analysis/gate-material-alignment/README.md`（本报告）、`openspec/changes/audit-qualify-admit-materials/tasks.md`（勾选）。此外零写入。
- **`skills/`、`norms/`、`deploy/`、引擎脚本零改动**：全程 `git status --porcelain` 从未出现上述路径（探针事故除外，见下）。
- **探针事故与复原**：任务 3.1 解析器探针经 `sys.path.insert` 导入引擎时在 `skills/_shared/` 下产生 `__pycache__/`（import 副作用，非有意写入）；发现后即时删除复原，维 4 镜像一致性检查在复原后执行（逐字节一致）。
- **临时脚本清单**（全部在获批临时目录 `C:\Users\nixgn\Downloads\cache\Temp\opencode\`，不入库）：`stance_probe.py`（维 1 解析器样例）、`dangling_scan.py`（维 4 悬空扫描）、`style_check.py`（本节体例自检）。
- **收尾核验**：任务 4.3 勾选后 `git status --porcelain` 为空（工作树干净）。

**最后更新**：2026-11-05
**版本**：1.0（审计定稿）

