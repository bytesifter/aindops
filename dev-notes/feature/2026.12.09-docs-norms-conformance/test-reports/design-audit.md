# 设计文档体系审计报告

## 一、元信息

| 项 | 值 |
|---|---|
| 审计时间 | 2026-12-10 09:23（+08:00） |
| 审计能力 | `aind-design-audit`（profile=`audit`，线=知识，路径 observe→assess，终态=报告） |
| entry_fingerprint | worktree：`D:\code\andops\.agents\worktrees\docs-norms-conformance`；分支：`feature/docs-norms-conformance`；host：N/A（子代理会话，宿主未暴露）；session：N/A（子代理会话，宿主未暴露） |
| 判定标准 | 全部于执行时从规范文本抽取；本 skill 内部权威为 `.dsh/skills/aind-design-audit/references/audit-standards.md`，报告结构权威为 `.dsh/skills/_shared/templates/design-audit-report.md` |
| 只读声明 | 除本报告文件外未修改任何文件；未执行任何 git 写动作（不 add / commit / push / merge / archive / rm） |

## 二、一行结论

设计文档体系成立——文档模型抽取完备、未命中「冲突 / 空缺」门禁，位置关与结构关无不合规；内容关有 5 条不合规（1 条本轮新增上游锚与上层设计明文禁令冲突、1 条上游锚括注失准、3 条页脚 `版本` 非产品版本）与 5 条待人工确认；本轮 6 篇的两项写作义务（决策摘要、上游章节锚）已落实，但**不能以「全绿」结论提交准入**。

## 三、审计对象与范围

### 3.1 适用性结论

**命中**——本轮改动触碰 docs 面：`docs/architecture/compatibility.md` 与 `docs/technical/{assessment,mode-system,norm-ownership,report-renderer,shared-engine}/README.md` 共 6 篇有实质改动。迭代页脚声明 `**内容面**：mixed`，其 `design` 面按 `norms/core/closeout-orchestration.md` §三「内容面审计路由」[必须] 调用本审计能力。

### 3.2 审计对象

- 项目根 = 当前工作目录（worktree）。项目类型判定：根目录无 `.pd-config` / `.pd-notebook` 标志文件，无构建配置文件；子目录扫描命中 `cli/package.json`（唯一子项目，`dev-notes/analysis/20261201-skill-injection-benchmark/fixture/taskq/pyproject.toml` 为测试夹具不计）→ 程序项目 / 多项目仓库（`norms/core/AGENTS-project.md` §1.1）。程序项目条件文件 `AGENTS-docs.md` 加载（`AGENTS.md` §二.2）。
- 审计对象：本 worktree 的设计文档体系——细化链产物（愿景 / 架构 / 技术方案）、文档落点体系（`docs/` 各层、`dev-notes/` 迭代层、`openspec/` 落地层）与本轮命中的 6 篇。
- 本轮改动命中范围（`git merge-base master HEAD`..`HEAD`）：上述 6 篇（`docs/` 面全部改动）。
- 范围边界：不审 openspec change 对上游设计的满足度（`aind-upstream-audit`）、不审代码实现与设计声明的自洽（`aind-implementation-audit`）、不校验技术文章（`aind-article-validate`）。

## 四、规范引导发现与文档模型抽取（Step 0-1）

### 4.1 规范引导发现

项目根 `AGENTS.md` 即规范体系路由表与体系宪法（指针式入口，符合 `AGENTS.md` §三）；按 §二.2 加载程序项目条件文件 `norms/core/AGENTS-project.md`、`norms/core/AGENTS-docs.md`、`norms/core/AGENTS-test.md`，并按触发加载 `norms/flow/AGENTS-docs-flow.md`（文档编写 / 变更映射判定）、`norms/flow/AGENTS-workbench.md`（变更工作台作业）、`norms/team/AGENTS-docs-style.md` + `norms/team/AGENTS-writing-style.md`（文风）、`norms/core/AGENTS-writing.md`（语言，横切）。项目放置规则权威 = `openspec/config.yaml` 的 `context`。

### 4.2 抽取的文档模型

| 文档类型 | 落点（location） | 落点模态 | 结构要求 | 内容要求 | 规范依据（文件+条款） |
|---|---|---|---|---|---|
| 根目录文件（`README.md` / `AGENTS.md` / `LICENSE` / `.gitignore`） | 项目根 | 无条件必须（[必须]） | 无 | README 项目入口：简介、特性、快速开始；AGENTS 指针式 | `norms/core/AGENTS-docs.md` §1.1；`norms/flow/AGENTS-docs-flow.md` §1.3；根 `AGENTS.md` §三 |
| 愿景 / 立项材料（charter） | `docs/charter.md` | 有条件必须（升级类迭代先更新愿景；change 开工前上游缺失须先补） | 规范未定义结构 | 上层回答「为什么 / 怎么做对」 | `norms/core/AGENTS-project.md` §6.3；`norms/flow/AGENTS-docs-flow.md` §二（立项材料变更行） |
| 架构文档 | `docs/architecture/`（按枚举分篇） | 无条件必须（细化链必需层） | 族整体覆盖系统概览 / 组件说明 / 数据流 / 部署说明；单篇按枚举类型含相应组成 | 枚举覆盖内容：业务、应用、部署、数据、技术（必备）、安全、集成与开放（可选）；枚举外类型不属架构 | `norms/core/AGENTS-docs.md` §1.2；`norms/flow/AGENTS-docs-flow.md` §1.3；`norms/core/AGENTS-project.md` §6.3 |
| 技术方案（全局） | `docs/technical/<topic>/README.md`（复杂方案按需 `<detail>.md`） | 有条件必须（升级类 change 为必需层） | README 为方案总览，含决策摘要 | 每篇 [必须] 引用其上游架构文档章节；不得以 change 的 `design.md` 临时充当 | `norms/core/AGENTS-docs.md` §1.7；`norms/core/AGENTS-project.md` §6.3 |
| 概念文档 | `docs/concepts/<topic>/` | 有条件（按有无） | 头部 [必须] 声明行 `真值锚：不朽端` / `真值锚：精确端`；按主题类型骨架（解释型 / 对比型 / 机制型）；不朽端证据入附录台账带 as-of；精确端含衰减率条款 | 出处闸门三类断言；不朽端禁状态断言入正文；[禁止] 调查过程叙述 | `norms/core/AGENTS-docs.md` §1.3 |
| 契约投影 | `docs/reference/contracts/` | 有条件（按有无） | 规范未定义结构要求 | 接口 / 证据 / 声明 schema 的文档投影；[禁止] 计入 `docs/architecture/` | `norms/core/AGENTS-docs.md` §1.2 |
| 参考 / 教程 / 入门 / 开发者指南 / API 参考 / 资源 | `docs/reference/`、`docs/user-guide/`、`docs/getting-started/`、`docs/developer-guide/`、`docs/api-reference/`、`docs/assets/` | 有条件（按有无） | 入门 5 分钟上手；教程步骤引导；参考详尽参数 | 语言与格式见 §1.4 / §1.5 | `norms/core/AGENTS-docs.md` §1.2、§1.3 |
| 迭代层（README + 三件套 + test-reports） | `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/` | 无条件必须（进入实施的迭代 [必须] 建立） | 三件套结构以 `skills/_shared/templates/dev-notes/` 为唯一权威；README 页脚身份锚（`**批次**` + `**change 清单**`[+ `**形态**`]） | 齐备（机械）+ 对齐（语义）；迭代 `design.md` 为「迭代技术方案」 | `norms/core/AGENTS-docs.md` §1.7、§1.8 |
| 落地层（openspec change 工件） | `openspec/changes/<change>/`（proposal / design / tasks） | 有条件（有 change 则必须；仅本仓工作台） | 工作台不设结构规范 | 引用迭代层 / 规划层文档而非替代 | `norms/core/AGENTS-docs.md` §1.8；根 `AGENTS.md` §六.9 |
| 宣传文章 | `articles/` | 有条件（有宣传文章则必须） | 团队层文章规范（触发加载） | 同左 | `norms/core/AGENTS-docs.md` §1.2；`norms/team/AGENTS-article.md` |

### 4.3 门禁判定

| 检查 | 事实 | 结论 |
|---|---|---|
| 冲突（同一文档类型落点在 ≥2 规范中说法不一） | 逐类型交叉比对：架构 → `AGENTS-docs.md` §1.2 与 `AGENTS-docs-flow.md` §1.3 同指 `docs/architecture/`；技术方案 → §1.7、§1.8、`AGENTS-project.md` §6.3 同指 `docs/technical/<topic>/`；概念文档 → §1.3 与 `AGENTS-project.md` §6.3 同指 `docs/concepts/<topic>/`；愿景 → `AGENTS-project.md` §6.3 与 `AGENTS-docs-flow.md` §二 同指 `docs/charter.md`；契约投影、迭代层、落地层均单点定义 | 未命中 |
| 空缺（某文档类型无明确落点定义） | 上表每类均可指认落点；`docs/charter.md` 的类型定位未列入 `AGENTS-docs.md` §1.3 类型定位表（`docs/README.md` §2 自记「待裁决」），但落点已由 §6.3 与 `AGENTS-docs-flow.md` §二 定义，不构成落点空缺 | 未命中 |

门禁未命中 → 进入三关，报告形态为**文档审计报告**。

## 五、三关判定板

### 5.1 位置关

| 项 | 文档类型 / 对象 | 判断 | 规范依据 | 现状 |
|---|---|---|---|---|
| P1 | 根目录必备文件 | 通过 | `AGENTS-docs.md` §1.1 | `README.md` / `AGENTS.md` / `LICENSE` / `.gitignore` 齐备；[推荐] 项 `CONTRIBUTING.md` / `CODE_OF_CONDUCT.md` / `CHANGELOG.md` / `.editorconfig` 缺，不判不合规 |
| P2 | `docs/` 与 `getting-started/` | 通过 | `AGENTS-docs.md` §1.2 | 两目录均存在（无条件必建） |
| P3 | 条件子目录 | 通过 | `AGENTS-docs.md` §1.2 | `docs/` 下 `reference/` `concepts/` `user-guide/` 有；仓根 `articles/`（宣传文章目录）有；`api-reference/` `developer-guide/` `assets/` 无——项目零工作负载、无应用接口清单（`openspec/config.yaml`「接口清单…记不适用」），条件不满足 |
| P4 | 架构文档 | 通过（落点） | `AGENTS-docs.md` §1.2；`AGENTS-project.md` §6.3 | `docs/architecture/` 5 篇 + 导航 README，均在落点内 |
| P5 | 技术方案 | 通过 | `AGENTS-docs.md` §1.7 | 5 个 topic 各有 `README.md`，均在 `docs/technical/<topic>/` |
| P6 | 契约投影 | 通过 | `AGENTS-docs.md` §1.2 | `docs/reference/contracts/` 有导航 README + 8 页；无契约类文档混入 `docs/architecture/` |
| P7 | 概念文档 | 通过 | `AGENTS-docs.md` §1.3 | `docs/concepts/product-philosophy/README.md` |
| P8 | 愿景 | 通过 | `AGENTS-project.md` §6.3 | `docs/charter.md` 存在 |
| P9 | 迭代层 | 通过 | `AGENTS-docs.md` §1.8 | `dev-notes/feature/2026.12.09-docs-norms-conformance/` 含 README + 三件套 + `test-reports/` |
| P10 | 落地层 | 通过 | `AGENTS-docs.md` §1.8；根 `AGENTS.md` §六.9 | 5 个 change 目录各含 `proposal.md` / `design.md` / `tasks.md` / `.openspec.yaml` |
| P11 | 架构类型枚举归属 | 待确认 | `AGENTS-docs.md` §1.2（枚举 + 未定义文档类型规则） | 仅 `data-model.md` 声明「数据」类；`compatibility.md`（扩展与兼容）、「业务」必备类均无枚举内归属（见 T1 / T2） |

### 5.2 结构关

| 项 | 文档类型 / 对象 | 判断 | 规范依据 | 现状 |
|---|---|---|---|---|
| S1 | 架构族组成 | 通过（族级） | `AGENTS-docs-flow.md` §1.3；`AGENTS-docs.md` §1.2 | 族覆盖：系统概览（system-model）、数据（data-model）、部署（deployment）、技术（technology）；单篇枚举归属问题见 P11 |
| S2 | 技术方案「含决策摘要」 | 通过 | `AGENTS-docs.md` §1.7 | 5 / 5 篇均有 `## 决策摘要`，位于 §1 之后、正文之前 |
| S3 | 技术方案上游章节锚（组成） | 通过 | `AGENTS-docs.md` §1.7 | 5 / 5 篇均有「上游锚」行（内容失准见 F1 / F5） |
| S4 | 概念文档结构 | 通过 | `AGENTS-docs.md` §1.3 | 头部 `真值锚：精确端`；机制型骨架（结构性矛盾 / 必要形态 / 代价 / 边界）；附录 A 台账带 as-of、附录 B 含衰减率条款 |
| S5 | 契约投影结构 | 通过 | `AGENTS-docs.md` §1.2 | 规范未抽取到结构要求，仅定落点 |
| S6 | 迭代三件套齐备（机械判据） | 通过 | `AGENTS-docs.md` §1.8；`skills/_shared/templates/dev-notes/` | 三文件存在；各文件二级标题集合 ⊇ 模板 fence 骨架；无 `<占位>` 残留；`requirements.md` 带 `R-1`…`R-13`，`test-plan.md` 以标识引用覆盖项 |
| S7 | 迭代身份锚 | 通过 | `AGENTS-docs.md` §1.8 | README 页脚含 `**批次**：2026.12.09`、`**change 清单**`（5 项，与分支携带 change 一致）、`**内容面**：mixed`（闭集见 `closeout-orchestration.md` §三） |
| S8 | 落地层工件 | 通过 | `AGENTS-docs.md` §1.8 | 5 个 change 三件套齐 |
| S9 | 根 README 组成 | 通过 | `AGENTS-docs-flow.md` §1.3 | 简介（开篇段）、特性、快速开始（含安装步骤与示例命令）均在 |
| S10 | 文档格式（§1.4） | 通过 | `AGENTS-docs.md` §1.4 | 全 `docs/**` 34 页扫描：无 CRLF / BOM、无 `---` 分割线行、标题层级无跳级、无未标语言的代码块开符 |
| S11 | 元数据字段存在性 | 通过 | 根 `AGENTS.md` §六.2 | 全 `docs/**` 均有 `**最后更新**` 与 `**版本**`（语义问题入内容关） |
| S12 | 根 `AGENTS.md` 角色 | 通过 | 根 `AGENTS.md` §三（「对根 AGENTS.md 的合规校验由 `aind-design-audit` skill 按本条款执行」） | 本仓根 `AGENTS.md` 类型为「规范正文（路由表 + 体系宪法）」，是 §二.2 明定的核心层路由表本体（规范源仓）；§三 的「指针式、[禁止] 复制规范体系内容」经 §二.2 送达规则（core 不复制进项目、经项目根 `AGENTS.md` 单源指针送达）适用到下游项目，本仓不自指 |

### 5.3 内容关

| 项 | 文档类型 / 对象 | 判断 | 规范依据 | 现状 |
|---|---|---|---|---|
| C1 | 细化链逐层细化、不跳级 | 通过 | `AGENTS-project.md` §6.3 | 愿景（charter）→ 架构（system-model 等）→ 技术方案（5 主题）→ openspec change → 代码链在位；技术方案五篇均以上游锚指向架构章节 |
| C2 | 技术方案上游引用内容 | 不合规 | `AGENTS-docs.md` §1.7；`AGENTS-project.md` §6.3 | 见 F1（shared-engine「引擎是 carrier 之一」）、F5（norm-ownership §10 括注） |
| C3 | 技术方案决策摘要内容 | 通过 | `AGENTS-docs.md` §1.7 | 5 篇摘要均含决策、理由与「被否替代」，与本文正文 / §N 自引一致 |
| C4 | 架构口径（产品 tag 命名） | 通过 | `AGENTS-project.md` §5.3；`AGENTS-docs.md` §1.4 | `compatibility.md` §7 产品行 `<主>.<次>.<补>` 与 §5.3 同词；历史映射表 `v1.0` / `v1.1` / `v2.0` 属 §7 明示「旧名」的旧名解析表 |
| C5 | 页脚 `版本` = 生效产品版本 | 不合规 | `AGENTS-docs.md` §1.4 | 见 F2 / F3 / F4 |
| C6 | 概念文档内容纪律 | 通过 | `AGENTS-docs.md` §1.3 | 精确端事实带 as-of / 版本戳；断言按 ①②③ 标注；附录含衰减率条款与失效顺序（符号 > 行号 > 取值） |
| C7 | 迭代三件套对齐（机械面） | 通过 | `AGENTS-docs.md` §1.8 | `R-n` → `design.md` 决策 → `test-plan.md` 覆盖层的引用链可检；语义对齐由准入侧判定，本报告不代判 |
| C8 | 文档语言与环境无关 | 通过 | `AGENTS-docs.md` §1.4 / §1.5；`AGENTS-writing.md` | 全 `docs/**` 扫描：无主机名、内网地址、个人目录绝对路径、真实会话标识；正文为简体中文，技术术语保留英文。`~/.aindops` / `~/.andops` 为产品固定的用户级落点（安装登记表 / 备份），非个人目录绝对路径，不判违例 |
| C9 | 契约投影权威指向 | 通过 | `AGENTS-docs.md` §1.2 | `contracts/README.md` §2 8 族均指 `norms/core/*-contract.md` 或 `system-model.md`，不复制正文 |
| C10 | 本轮新增文本与上层设计一致 | 不合规 | `AGENTS-docs.md` §1.7；`AGENTS-project.md` §6.3 | 见 F1；另有 T4 的权威口径歧义待确认 |

## 六、文档审计报告（模型完备时）

### 6.1 不合规 finding

> 下表在固定列（关 / 文档 / 判断 / 规范依据 / 现状 / 修改方向）之前增加一列「编号」，仅作本报告内部引用（F1…F5），不改固定列语义与取值。

| 编号 | 关 | 文档 | 判断 | 规范依据 | 现状 | 修改方向 |
|---|---|---|---|---|---|---|
| F1 | 内容 | `docs/technical/shared-engine/README.md` | 不合规 | `norms/core/AGENTS-docs.md` §1.7（每篇 [必须] 引用其上游架构文档章节）；`norms/core/AGENTS-project.md` §6.3（细化链逐层细化、不凭空产生）；上层依据 `docs/architecture/system-model.md` §3（[禁止] 把引擎脚本 / 声明面 / 规范 / 契约称作载体）、§7（carrier = skill / entry / CLI） | 本轮新增「上游锚」行写「§7「mode / contract / carrier」（引擎是 carrier 之一，只承载不定义判定）」。`skills/_shared/*.py` 属 §3「环的三个部分」中的「机制部分（执行面：入口 / 引擎 / 声明面）」；§3 明文 [禁止] 称其为载体，§7 列 carrier 仅 skill / entry / CLI | 按 §1.7 必须把上游锚改指 §3「环的三个部分」，把引擎表述为「机制部分（执行面）」，删去「引擎是 carrier 之一」；或改称「引擎是 §3 机制部分的承载形态」并保留「不定义判定」 |
| F2 | 内容 | `docs/technical/norm-ownership/README.md` | 不合规 | `norms/core/AGENTS-docs.md` §1.4（`docs/**` 页脚 `**版本**` [必须] 写该文档生效的**产品版本** `<主>.<次>.<补>`；打 tag 前 [必须] 把本次实际变更的文档页脚刷到该版本） | 页脚 `**版本**：2.0.0`。`openspec/config.yaml` 声明产品版本 `1.3.0`；`compatibility.md` §7「现行」`1.3.0`；`git tag -l` 只有 `1.0.0` / `1.1.0` / `1.2.0`——`2.0.0` 不是任何已发或现行产品版本（产品「主」号为代际，未发生换代） | 按 §1.4 必须写 `1.3.0`（本页本轮内容变更属 1.3.0 发布窗） |
| F3 | 内容 | `docs/reference/contracts/README.md` | 不合规 | `norms/core/AGENTS-docs.md` §1.4（同上） | 页脚 `**版本**：2.0.0`；该页 `**最后更新**` 2026-11-26，产品版本现行 `1.3.0`（与 F2 同一根因：把契约 / 文档修订号当产品版本） | 按 §1.4 必须写 `1.3.0` |
| F4 | 内容 | `docs/reference/contracts/norm-ownership.md` | 不合规 | `norms/core/AGENTS-docs.md` §1.4（同上） | 页脚 `**版本**：1.4.0`；`1.4.0` 尚未发布，产品版本现行 `1.3.0` | 按 §1.4 必须写 `1.3.0` |
| F5 | 内容 | `docs/technical/norm-ownership/README.md` | 不合规 | `norms/core/AGENTS-docs.md` §1.7（每篇 [必须] 引用其上游架构文档章节） | 上游锚第 2 个括注「§10「与上一代（1.2）的关系」（四层由 1.2 的 business / defaults 演化而来）」：`system-model.md` §10 只述「1.2 以对象线为第一轴 → 1.3 以活动环为第一轴、对象登记降为第二轴」，不含规范四层演化；该事实实际在 `compatibility.md` §7「规范层模型 3.x 迁移（BREAKING）」（business 与「默认值层」退役）；§2 也只列归属层名义、不述演化 | 按 §1.7 必须改指承载该事实的章节（`docs/architecture/compatibility.md` §7），或删去该括注、仅保留 §2（四层归属指针） |

### 6.2 待人工确认项

> 下表同样在固定列之前增加「编号」列（T1…T5），「需确认事项」承接修改方向列位。

| 编号 | 关 | 文档 | 判断 | 规范依据 | 现状 | 需确认事项 |
|---|---|---|---|---|---|---|
| T1 | 位置 | `docs/architecture/compatibility.md` | 待确认 | `norms/core/AGENTS-docs.md` §1.2（架构类型枚举 + 「出现规范未定义的文档类型时，审计标注『需人工确认归属（归档 / 迁移 / 新增类型）』」） | 类型「扩展与兼容」（Port / Adapter / 兼容矩阵 / 一致性测试 / 版本策略）不属 业务 / 应用 / 部署 / 数据 / 技术 / 安全 / 集成与开放 任一枚举类；`docs/README.md` §2 与 `architecture/README.md` §3 将其计为架构文档 | 需人工确认归属：归入「技术」或「集成与开放」、迁 `docs/reference/`、或按规范流程新增类型（§1.2 未定义文档类型规则，审计不自行判定） |
| T2 | 位置 | `docs/architecture/` 全族 | 待确认 | `norms/core/AGENTS-docs.md` §1.2（枚举「业务」为必备，覆盖业务域、能力、业务流程） | 5 篇 + 导航 README 中，仅 `data-model.md` 显式声明「数据」类；无篇目声明或显式承载「业务」类（`system-model.md` 内容为五环 / 对象登记 / 权限 / 环间接口 / 扩展缝，未声明枚举归属） | 需人工确认：`system-model.md` 是否同时承载「业务」类（AINDops 业务流程 = 五环、能力 = skill 投影），或需另立「业务」篇目 |
| T3 | 内容 | `docs/technical/assessment/README.md`、`mode-system/README.md`、`report-renderer/README.md`、`shared-engine/README.md` | 待确认 | `norms/flow/AGENTS-docs-flow.md` §1.2「文档质量」检查项「内部和外部链接有效」（检查清单项，未标 [必须]） | 相对路径标签与页面基址不符：assessment §1 `../../skills/…`（应为 `../../../skills/…`）；mode-system §1 `../architecture/system-model.md`（应为 `../../architecture/…`）与 `../../skills/…`（应为 `../../../skills/…`）；report-renderer §1 `../../norms/…` 标签与正确链接并存、`../../skills/_shared/templates/reports/` 为纯文本指针（按基址解析到不存在的 `docs/skills/…`）；shared-engine §1 `../../skills/_shared/references/` 同上。链接 href 均可达，仅标签 / 纯文本指针失准 | 需人工确认是否按页面基址修正为 `../../../skills/…`、`../../architecture/…`（规范无 [必须] 级链接格式条款，故不作不合规判定） |
| T4 | 内容 | `docs/technical/assessment/README.md` | 待确认 | `norms/core/AGENTS-docs.md` §1.7；`norms/core/closeout-orchestration.md` §三；`norms/core/gate-rubric.md` 输入表「内容面」行 | 本轮新增决策摘要称「消费面口径单源：`content_face` / `waiver` / `profile` 以 `gate-rubric.md` 为唯一权威」；同一轮 `gate-rubric.md` 的「内容面」行已改为「闭集与审计能力路由见 `closeout-orchestration.md` §三」，闭集权威已迁移 | 需人工确认「口径」是否含闭集：若含，「唯一权威」与本轮规范化后的分工不一致，应按 §六.7 指针化表述（闭集指 closeout §三、消费语义指 gate-rubric） |
| T5 | 内容 | `dev-notes/feature/2026.12.09-docs-norms-conformance/design.md` | 待确认 | 规范未规定迭代 `design.md` 的事实刷新义务（`norms/core/AGENTS-docs.md` §1.8 只定齐备 / 对齐判据） | 「本轮改动全部**未提交**，diff 面取工作区（`git diff master` + 未跟踪）；`master...HEAD` 为空」；实际 HEAD 已有提交（`fbdf111`，2026-12-09 23:01），`master...HEAD` 非空 | 需人工确认是否在准入前刷新该事实行（不刷新则迭代技术方案的「背景与约束」与准入时快照不符） |

### 6.3 现状附注（非 finding）

- `docs/user-guide/project-owner.md` 页脚 `**版本**：2.2.0` 与 F2–F4 同源（把文档修订号当产品版本），但用户指南不属设计文档面，本报告只记事实、不计入设计文档 finding。
- `docs/getting-started/installation.md`（1.1.0）、`docs/reference/norm-map.md`（1.0.0）为已发生产品版本，但仍与页脚「最后更新」（2026-11-30 / 2026-11-26）及现行 1.3.0 无法从文本判定其最后内容变更所属发布，故未判不合规。
- 本轮 6 篇内容变更后页脚「最后更新」仍为 2026-11-22 / 11-24 / 11-26；`AGENTS.md` §六.2 只要求字段存在，未规定逐次刷新义务，记为事实而非不合规（与仓库既有做法一致：`git log` 显示上述页在 11-26 / 11-30 亦被改动而「最后更新」同样未刷新）。

## 七、本轮改动复核

### 7.1 技术方案补决策摘要（5 篇）

- 事实：5 篇均在 `## 1. 定位与读者` 之后、正文（§2 及以后）之前新增 `## 决策摘要`，每条为「**决策名**：做法 —— 理由；被否替代：备选与否决原因」。
- 规范依据：`norms/core/AGENTS-docs.md` §1.7（`docs/technical/<topic>/README.md` = 方案总览（含决策摘要））。
- 机械复核：本轮新增断言 `skills/_shared/tests/check_docs.py`（`check_technical_docs()`）实跑 `python skills/_shared/tests/check_docs.py .` → `[docs] OK`，rc=0。
- 判断：**自洽 / 合规**（组成与位置满足 §1.7；内容判断见 7.5）。

### 7.2 上游章节锚逐条核验（5 篇 / 11 个锚）

| 文档 | 上游锚章节 | 章节存在 | 标题字面一致 | 判断 |
|---|---|---|---|---|
| assessment | §3「五个活动环」 | 是 | 是 | 通过 |
| assessment | §4「环间接口」 | 是 | 是 | 通过 |
| mode-system | §3「五个活动环」 | 是 | 是 | 通过 |
| mode-system | §6「6 档权限」 | 是 | 是 | 通过 |
| mode-system | §7「mode / contract / carrier」 | 是 | 是 | 通过 |
| norm-ownership | §2「坐标系」 | 是 | 是 | 通过（括注「规范归属即分布式坐标系的一维」属解释性表述，未判不合规） |
| norm-ownership | §10「与上一代（1.2）的关系」 | 是 | 是 | **不合规**：括注「四层由 1.2 的 business / defaults 演化而来」在 §10 无对应（F5） |
| report-renderer | §5「对象登记」 | 是 | 是 | 通过 |
| report-renderer | §4「环间接口」 | 是 | 是 | 通过 |
| shared-engine | §5「对象登记」 | 是 | 是 | 通过 |
| shared-engine | §7「mode / contract / carrier」 | 是 | 是 | **不合规**：括注「引擎是 carrier 之一」与 §3 禁令、§7 carrier 闭集冲突（F1） |

11 个锚全部可在 `docs/architecture/system-model.md` 解析，无失效锚；标题字面均与章节标题一致。

### 7.3 技术方案义务

- 位置 / 义务：`norms/core/AGENTS-project.md` §6.3「技术方案层对升级类 change 为必需层：升级迭代 [必须] 生成对应 `docs/technical/<topic>/` 技术文档，不得以 change 的 `design.md` 临时充当」。
- 条件判定：本迭代 5 个 change 均为对齐 / 修正类（`complete-content-face-routing`、`conform-technical-doc-obligations`、`align-host-doc-placement`、`align-priority-pick-n-wording`、`align-product-tag-naming`），不是升级类（无产品接口、行为、配置的换代性变更；规范层 3.x 迁移由 2026-11-26 的四层重构 change 完成，本批只做口径对齐）。条件不满足 → 按「有条件必须」判**通过**，不要求新增技术方案篇目。
- 写作义务：§1.7 两项义务（决策摘要、上游章节锚）本轮已落实于 5 篇（形式合规，内容失准见 F1 / F5）。
- 附带：`docs/technical/` 未新增 / 删除 topic，`docs/README.md` §4 目标目录树与 §5 清单未因本轮改动失真（5 篇均已在列）。

### 7.4 compatibility.md 的产品 tag 口径改动

- 事实：§7「版本策略」产品行由 `v<主>.<次>.<补>` 改为 `<主>.<次>.<补>`，与 `norms/core/AGENTS-project.md` §5.3（本轮同步改为无前缀）同词。
- 规范依据：`AGENTS-project.md` §5.3；`AGENTS-docs.md` §1.4。
- 佐证：`git tag -l` = `1.0.0` / `1.1.0` / `1.2.0`（三枚既有 tag 无 `v` 前缀，改文本零迁移）；本轮新增 `check_docs.py` 的 tag 命名断言实跑通过；§7「历史 tag 映射」保留 `v1.0` / `v1.1` / `v2.0` 作旧名解析表，属表头明示「旧名已删，历史文本按本表解析」的有意保留；全 `docs/` 扫描无其他 `v<主>.<次>.<补>` 口径残留（仅 `deploy/v1` 等端口线与历史旧名行）。
- 判断：**与规范、上层设计自洽**。

### 7.5 与上层设计的其余自洽性

- 决策摘要中的体系断言与上层一致：`assess` 能力无 `gate` 档 = `system-model.md` §6「G gate … 流程专属」；「环不是 mode 类型」= §7「环：跨线活动组合，不是 mode 类型」；「判定（assess）与放行（gate）分离」= §6 关键区分；「四层是四个域、不是排序层级」= 根 `AGENTS.md` §二.1「偏离权取代覆盖公式」与 §五「同层同主题两份正文判配置错误」。
- 唯一实质冲突：shared-engine「引擎是 carrier 之一」（F1）；唯一锚事实失准：norm-ownership §10 括注（F5）；权威口径歧义：assessment「`gate-rubric.md` 为唯一权威」（T4）。
- 映射复核：本轮触发的变更-文档映射行（`norms/flow/AGENTS-docs-flow.md` §二）为「技术方案 / 设计决策变更」（5 篇 technical 已改）与「架构 / 模块结构调整」（`compatibility.md` 已改）；接口 / API、功能、配置、部署、破坏性变更行未命中（本批不动 `deploy/` 入口动词与依赖，tag 口径改动按迭代 `design.md` D5 判定非 BREAKING）。

### 7.6 待履行义务

- 页脚刷新：`AGENTS-docs.md` §1.4「打 tag 前 [必须] 把本次实际变更的文档页脚刷到该版本」——1.3.0 tag 未打（`compatibility.md` §7「发布事件待打」），义务尚未到履行时点；但 F2 / F3 / F4 三处页脚已是非产品版本，属当下即不合规，须在 tag 前修正。
- 「最后更新」刷新：规范未设义务，本轮未刷新，见 6.3。

## 八、附：审计轨迹（可复核要点）

- 规范侧读取：`AGENTS.md`（全文）、`norms/core/AGENTS-project.md`、`norms/core/AGENTS-docs.md`、`norms/core/AGENTS-writing.md`（引用规则抽样）、`norms/flow/AGENTS-docs-flow.md`、`norms/core/closeout-orchestration.md` §三、`norms/core/gate-rubric.md`（输入表）。
- 文档侧读取：本轮 6 篇全文；`docs/README.md`、`docs/architecture/{README,system-model}.md`、`docs/concepts/product-philosophy/README.md`、`docs/reference/contracts/README.md`（头部）、根 `README.md`、迭代 README 与三件套。
- 机械复核命令（只读）：`git merge-base master HEAD`、`git diff --name-status <mb>..HEAD`、`git log`、`git tag -l`、`python skills/_shared/tests/check_docs.py .`（rc=0）、`docs/**` 编码 / 分隔线 / 标题层级 / 代码块开符 / 环境敏感串扫描（0 违例）。
- 未做的事：未修改任何文档或规范；未审 openspec change 上游满足度、代码实现、技术文章。

**最后更新**：2026-12-10
**版本**：不适用（临时审计报告，不在 `docs/**` 页脚版本规则面内）
