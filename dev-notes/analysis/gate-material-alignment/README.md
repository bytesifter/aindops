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

（任务 3.2 执行后填充。）

## 六、维 3：模板 ↔ 标准 ↔ 产物

（任务 3.3 执行后填充。）

## 七、维 4：消费链完整性（悬空引用扫描）

（任务 3.4 执行后填充。）

## 八、维 5：归档裁定 ↔ 树现状

（任务 3.5 执行后填充。）

## 九、被证伪项

（任务 4.1 定稿填充。）

## 十、残留疑点

（任务 4.1 定稿填充。）

## 十一、修复种子清单（移交后续 change）

（任务 4.1 定稿填充。）

## 十二、体例自检与只读边界留痕

（任务 4.2 / 4.3 定稿填充。）

**最后更新**：2026-11-05
**版本**：0.1（审计进行中，随任务 3.x / 4.x 递增）
