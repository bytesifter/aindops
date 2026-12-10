# AGENTS-workbench.md 变更工作台规范

> 归属：**流程层**（AINDops 内置流程，可调整与扩充，机制另立）；加载条件：变更工作台作业（propose / apply / 准出 / 准入 / 归档 / worktree 操作，见 `../AGENTS.md` §二）。
> 类型：**规范正文**

## 一、变更工作台与引擎的边界

openspec 与 AGENTS-*.md 是「引擎与规则层」的关系，本小节是边界表述的唯一权威源（§六.7 主题单一权威）：

- **定位**：openspec 是变更加工的**执行引擎**；AGENTS-*.md 是**规则层**，定义引擎的团队约定（worktree 门禁 / 钩子检查 / tasks 组织 / 调用纪律）；openspec 工具原生强制的部分（schema 校验 / artifact 结构）不写进规范（§六.10 引用化原则）。本规范（及整个 AGENTS-*.md）的修改同样走 openspec 加工——修宪走修宪程序。
- **适用场景**：openspec change 承载**迭代交付类工作**——有实现物、有验证物的工作单元（能力 / 规范 / 文档 / 工具的演进皆属之，即业务实现与业务测试）；[禁止] 承载流程编排（收口 / 归档 / 推送指派，判据见 §二）与纯探索（探索走会话探索模式，结论落 design.md 或另立 change）
- **准入负向面**：下列改动不构成迭代交付类工作，[禁止] 为此开 change——纯措辞修订（错别字 / 标点 / 排版）、单文件文档事实性小修（无结构变化）、配置值调整（`../agents-defaults.yaml` 取值面）、代码注释与格式。上述改动**不论规模**（即使文件数 / 行数超过下条阈值）均免 change。
- **规模阈值**：**其余**改动同时满足三线时属小改——① 触碰路径 ⊆ 轻量白名单；② 文件数 ≤ `admission.lightweight.max_files`；③ 改动行数 ≤ `admission.lightweight.max_changed_lines`。白名单、排除面与阈值取值见 `../agents-defaults.yaml` 的 `admission.lightweight` 段（§六.5），本节不复述取值。任一线超出即按迭代交付类工作开 change。
- **免开通道（轻量通道）**：上述小改 [推荐] 走轻量通道——免 worktree、免 change，直接在 `master` 提交，但 [必须] 三件齐备：① commit trailer 写 `Lightweight-Channel: <理由>`（理由非空）；② 提交前跑 `python ../../skills/_shared/scripts/ledger/ledger.py precommit` + `check_norms.py` + `check_bom_free.py`（通道只豁免 change 工件，不豁免门禁）；③ 机械守卫 `../../skills/_shared/tests/check_lightweight_channel.py` 四项全过（trailer / 白名单 / 阈值 / 无行为契约变更），任一不符即回到 change 流程。
- 轻量通道的判据正文在本节；`../core/AGENTS-project.md` §5.3 的「开发工作」定义与本条互指——行为契约 / 部署面 / 规范正文的改动一律不适用通道。
- **成果物 vs 加工工具**：规范正文（AGENTS-*.md）与完整文档（`docs/`、`dev-notes/`）是成果物；`openspec/changes/<x>/` 下的产物（proposal / design / tasks）是加工过程，非成果物
- **规范内容变更 [必须] 走 skip_specs**（不建 spec delta；`openspec/` 不承载 specs，边界见 `../AGENTS.md` §六.9）
- **change 主题边界 [必须] 单主题**：一个 change 只承载**同一主题**（同一目标 / 同一能力面），出现跨主题内容时 [必须] 拆分为多个 change；本条是 **change** 主题判据的唯一权威（与 `../AGENTS.md` §六.7「主题单一权威」对象不同——后者针对**规范文件**主题，本条针对 change 主题）
- **关系继承**：其他项目通过 `AGENTS.md` 指针继承本边界；项目内 openspec 加工项目代码，同样遵守指针指向的 AGENTS-*.md
- **下游本地 spec 去重（关系继承的落地判据）**：「openspec/ 不承载 specs」（`../AGENTS.md` §六.9）经关系继承对下游项目同等适用——①规范已覆盖的条文，下游 [禁止] 复制为本地 spec requirement，只可指针引用（双事实源在漂移时无从判定何者为准）；②本地 spec 只收本地增量（规范未覆盖的契约），每条增量 [必须] 标注所补缺口；③规范补齐某缺口后，下游对应的复制条文 [必须] 删除，真增量按 `../AGENTS.md` §六.8 Q1 判定归属（项目私有的转该项目 `openspec/config.yaml` 的 context）
- **回收钩子**：规范侧补齐缺口的变更，[必须] 在 proposal 的下游承接项中声明随之失效的下游条文（哪些下游 spec 条目因本次立法失去存在依据），使下游删除有据可依；「本仓只立法不清偿」不豁免本声明义务

## 二、tasks.md 组织规则

每个 OpenSpec 变更的 tasks.md [必须]以功能点为单位，按 TDD 循环顺序排列任务：

| 任务模式 | 说明 | 示例 |
|---------|------|------|
| `编写测试` -> `实现代码` | 同一功能点的测试先于实现 | 登录编写测试 -> 登录实现代码 |
| 测试与源同目录或按单位分层 | 测试是持久资产，不经过临时目录；落点按 `./norms/core/AGENTS-test.md` §二 三级优先序 | `src/auth/user-auth.test.ts` |

★ 测试执行时机（「实现代码」完成后、归档前）：见 `./norms/flow/AGENTS-test-flow.md` §二.2。

**任务内容边界**：tasks.md 只装**本迭代任务**——功能点 TDD 对（`编写测试` → `实现代码`）与实现 / 测试 / 文档任务。

- [禁止] 把**收口指派**写成任务：`准出` / `收口` / `归档` / `推送分支` / `合并主干` 等。判据为语义——「是否在指派一个收口动作」，**不**以是否点名具体 skill 为准绳（点名与否皆禁）。
- 正例：`实现登录接口`、`编写登录单元测试`、`更新 deploy/README.md`；反例：`经 <skill> 固化为可合并分支`、`归档本 change`、`推送分支`。
- **闭环触发归上层状态驱动**：change 完成后由上层治理能力从 `openspec list` 的 `complete` 状态发现并执行准出 / 归档；[禁止] 以 tasks 任务行承载该触发。历史「归档本 change」任务行自本规则起**前向失效**，不回改。
- **测试下限**：凡含「实现代码」任务的 change，[必须] 至少含一个「测试编写」任务（与功能点 TDD 配对互为兜底：配对管顺序，本条管下限）；不含实现任务的 change（纯文档 / 纯规范等）本条不适用，无需豁免声明。

## 三、Skill 协作规范

以下钩子点定义各 openspec skill 阶段必须执行的检查。执行 openspec skill 时必须在对应阶段完成检查；检查所依据的规则正文见「依据」列所指文件，本节不复述。阶段清单随工具版本演进，本节只附着团队检查；工具新增或改名阶段由后续变更补齐。

### openspec-propose 阶段

| 触发时机 | 检查 | 依据 |
|----------|------|------|
| 开始前 | worktree 迁移检查（三段式：原地 / 迁入 / 新建+迁入） | `./norms/flow/AGENTS-workbench.md` §六 |
| tasks.md 创建后 | tasks.md 按功能点配对（编写测试 → 实现代码） | 本文件 §二 |
| tasks.md 创建后 | 文档影响分析，生成文档任务或豁免声明 | `./norms/core/AGENTS-docs.md` §三 |
| tasks.md 创建后 | 含「实现代码」任务的 change 至少含一个「测试编写」任务（无实现任务则不适用） | 本文件 §二 |
| tasks.md 创建后 | tasks.md 无收口/归档指派任务（只装迭代任务） | 本文件 §二 |
| tasks.md 创建后 | `openspec/config.yaml` 的 `context` 含目录结构描述 | `./norms/flow/AGENTS-workbench.md` §4.1 |
| tasks.md 创建后 | 上游引用完整性（愿景/架构/技术方案，缺层显式标注） | `./norms/core/AGENTS-project.md` §6.3 |

### openspec-apply-change 阶段

| 触发时机 | 检查 | 依据 |
|----------|------|------|
| 开始实施前 | worktree 迁移检查（三段式，见 §六） | `./norms/flow/AGENTS-workbench.md` §六 |
| 开始实施前 | 含「实现代码」任务的 change 至少含一个「测试编写」任务（无实现任务则不适用） | 本文件 §二 |
| 每项「实现代码」完成后 | 运行对应测试并确认新增测试通过 | `./norms/flow/AGENTS-test-flow.md` §二.2 |
| 所有任务完成后 | 测试下限义务已满足（含实现任务的 change 已有测试任务） | 本文件 §二 |

### openspec-update-change 阶段

| 触发时机 | 检查 | 依据 |
|----------|------|------|
| 开始更新前 | worktree 迁移检查（三段式，见 §六） | `./norms/flow/AGENTS-workbench.md` §六 |

### openspec-archive-change 阶段

| 触发时机 | 检查 | 依据 |
|----------|------|------|
| 归档前 | 当前 worktree 处于 master 分支（feature worktree 不执行归档） | `./norms/flow/AGENTS-workbench.md` §六 |

## 四、引擎契约

字段 schema、注入时机与遗留 `project.md` 的迁移以 openspec 官方文档为准；本节只收团队增量（工具已强制的规则不入规范，§六.10）。

### 4.1 必须配置

每个程序项目的 `openspec/config.yaml` [必须]包含 `context`，且 `context` [必须]含目录结构描述（顶层目录职责、放置规则、禁止区）。

[推荐] 在 config 的 `apply` guidance 中写入两句放置自检（新建文件前按 `context` 定位目标目录、写入后自检路径并修正），字段形态以工具文档为准。

## 五、工具用法

OpenSpec 工具用法与 skill 清单以 openspec **自带 skills** 与 `openspec --help` 为准；本仓库不固化具体 skill 名与子命令（随工具版本变化）。

## 六、worktree 分治

### 生成与实施（feature worktree）

- [禁止] 在 master worktree 执行 `openspec new change` / `openspec propose` / `openspec apply-change` / `openspec-update-change`
- [必须] 新 change 的生成与实施在 change 专属 feature worktree 执行；执行 /opsx-propose、/opsx-apply、/opsx-update 前 [必须] 执行 worktree 迁移检查：

| 判定 | 动作 |
|------|------|
| 会话已在 change 专属 worktree | 通过，原地继续 |
| 专属 worktree 存在，会话不在 | [必须] 迁入该 worktree；[禁止] 新建 |
| 专属 worktree 不存在 | propose：[必须] 新建 + 迁入；apply / update：[禁止] 新建，拒绝并提示该 change 无存活 worktree（未创建或已被治理回收），先确认产物落点，再由 propose 重建环境 |

- **迭代与 change 的关系**：worktree / 分支与 change **无绑定**——一条分支可承载 0..N 个 change，一个 change 可分多处开发；worktree 只是执行场地。迭代身份由**声明**承载（`./norms/core/AGENTS-docs.md` §1.8：页脚 `**批次**` + `**change 清单**`），worktree / 分支与迭代是多对多。准出 / 准入门禁校验的是**内容关系**，由合并门禁机械断言（`skills/_shared/worktree_merge_check.py` 的 `iteration_binding` 判定块，判据指针 `skills/aind-feature-admit/references/integration-standards.md` §三）：① 携带的 change [必须] 被被触碰迭代的清单声明，否则「孤儿 change」fail-closed；② 清单成员 [必须] 都在携带集内，否则「声明了没做」fail-closed；旧格式迭代（无清单）记「清单缺失（旧格式）」不阻断。验收档 `delivery` / `smoke` / `removal` 见 `skills/aind-feature-qualify/references/verify-standards.md` §三。
- **分支兜底**：迁入后 [必须] 确认脱离 detached HEAD（`git branch --show-current` 非空）。宿主建树口径：
  - **DSH 宿主**：`create_worktree` 的 name [必须] 传 **change 名**（目录名形成身份锚点），建后 [必须] `git switch -c feature/<change>`；`git branch --show-current` 为空（仍 detached）→ 失败，**停并报告**，[禁止] 在 detached 上生成 / 实施。
  - **批次派发例外（`aind-workitem-dispatch` 场景）**：一次派发把 ≥1 条台账项锁进同一迭代时，树名 = `<feat_dir>`、分支 = `feature/<feat_dir>`，[禁止] 以单 change 名建树；change 与分支的对应由迭代页脚 `**change 清单**` 承载（见下条「迭代与 change 的关系」）。判据三条 [必须] 同时成立才算批次：① `feat_dir` 与任一台账项拟立 change 名不等；② 台账存在指向该树的 `承接:` 已派发行；③ 该批次承载 change 数 ≥1。流程判据（六步 / 承接格式 / 锁定先于建树）见 `./skills/aind-workitem-register/references/ledger-standards.md` §八——本节只写适用例外，不复述流程。
  - **其他宿主**：`git switch -c feature/<迭代>`（分支名以 `feature/` 前缀参与身份链）。
- **产物落盘**：propose 产物 [推荐] 落地即提交（worktree 之间只共享已提交历史，不提交则跨会话不可见）
- **触碰路径声明（批次并行判据的声明面）**：`proposal.md` [推荐] 含 `## 触碰路径` 小节——小节内 fenced 代码块，每行一个仓库根相对路径（`dir/` 前缀表示目录，`*` 作单段通配）；该小节是「这条 change 动哪些文件」的单一声明位，批次派发的并行判定优先读它（判据指针 `./skills/aind-workitem-register/references/ledger-standards.md` §八；引擎实现不复述）。缺该小节时判定回退台账证据列派生，结论标 `derived` 并降级为参考。
- **降级（可执行判据）**：仅下列检查不可执行时降级；每次降级 [必须] 记录「检查项 / 结果态 / 处置」三字段（对话结论 + 产物落点说明），[禁止] 以「环境不支持」笼统带过、[禁止] 静默跳过：
  | 检查项 | 触发条件 | 结果态 | 处置 |
  |--------|----------|--------|------|
  | worktree 迁移检查 | 非 opencode 宿主 / 迁移动作无法完成 | `degraded:worktree-check` | **skip**（改为人工确认落点），其余检查继续 |
  | 分支身份确认 | `git branch --show-current` 为空 | `fail:detached-head` | **fail**（停，不进入生成 / 实施） |
  | 宿主探测 | 装配面无 `aindops.yaml` / 宿主 CLI 不可用 | `degraded:host-probe` | **skip** 宿主侧动作；git 侧检查仍 [必须] 执行 |
  | openspec 可用性 | CLI 缺失或不可执行 | `fail:openspec-missing` | **fail**（不进入生成 / 实施） |

### 归档时机（master 分支）

- [必须] 归档在 **master 分支**上执行
- [禁止] 在 feature worktree 上执行归档；feature 合入 master 后再归档
- [必须] 归档动作在 feature 分支合并进 master **之后**执行；未合并 → 不归档

## 七、skill 调用纪律

> 本节管「一个阶段的技能正文该注入几次」；§三 的钩子表管「每个阶段开始前 [必须] 执行什么检查」。两者分工，本节不复述钩子表（见 §7.7）。

### 7.1 注入语义

- openspec 与 aind-* skill 的命令注入面 [必须] 按宿主语义理解：DSH 宿主把 skill 正文作为一条 `user/message` 追加进会话历史（`source.kind = skill-invocation`），注入后常驻历史，不随回合失效。
- [必须] 区分两类宿主语义：per-turn 宿主（本轮注入、下轮不带）与 persistent 宿主（进历史常驻）。本体系以 DSH 为准，按 persistent 语义执行；按 per-turn 直觉每轮重打，会在历史里叠加同一份正文的副本。
- 全量压缩是唯一会把正文移出历史的机制；压缩后只保留摘要，细则丢失。

### 7.2 迁移判据

[必须] 仅在状态迁移时注入。判据按三维独立判定，任一维度迁移即在该迁移处注入一次：

| 维度 | 迁移事件 | 判定依据 |
|------|----------|----------|
| 阶段 | explore → propose → apply → archive；apply 返工或 update-change | 正文语义不同，旧正文不会随阶段推进退场 |
| 位置 | worktree / cwd 变化 | 注入正文携带注入时刻的 `Base directory`，换树后其中的相对路径指向旧树 |
| 历史 | 新会话；全量压缩完成 | 新会话历史无正文；压缩后正文被摘要替换 |

[必须] 三维独立判定：一次迁移不要求同时满足其他维度；未发生迁移则不注入。

### 7.3 三类合法重注

[必须] 仅下列三类重注视为合法，且每次 [必须] 能指认其所属迁移：

| 类别 | 所属迁移 | 触发条件 |
|------|----------|----------|
| 换树重注 | 位置 | 会话 worktree / cwd 已变化，后续步骤依赖正文中的基址 |
| 压缩后重注 | 历史 | 全量压缩已完成，正文细则已从历史移除 |
| 返工重注 | 阶段 | apply 返工或 update-change 形成新的阶段迁移 |

### 7.4 同状态不重注

- [禁止] 在同一阶段内因「重申模式」「再次进入」而重复注入整份正文。
- 同一阶段内的追问、补充、方案比较与返工讨论，[禁止] 重注正文。
- 阶段正文已注入且未被压缩移除时，后续回合 [必须] 依赖既有历史推进。

### 7.5 漂移纠正

- [推荐] 察觉模型偏离当前阶段约束时，用一句话锚定（如「仍在 explore 模式：只思考不实现」），不重注整份正文。
- [禁止] 以重注整份正文作为纠偏手段：正文信息重复，代价最高而收益最低。

### 7.6 反模式

| 反模式 | 后果 |
|--------|------|
| 每轮重打同一个命令 | 副本堆积，历史体积膨胀，加速触发全量压缩 |
| 用重注整份正文纠正漂移 | 同一正文重复占位，注意力被稀释 |
| 靠注入另一个 skill 来「退出」旧模式 | 旧正文不会退场，两套阶段指令并存 |
| 在长会话上分叉续接 | 新会话整段继承父会话历史与既有副本，起步即背历史租金 |

### 7.7 与 §三 的关系

- §三 的钩子表定义每个阶段开始前 [必须] 执行的检查；本节定义阶段内的注入节奏。
- 本节 [禁止] 复制钩子表行；钩子表的增删改只在 §三 维护。

> 实测口径与复算方式见 `../../dev-notes/analysis/20261130-token-cost-anatomy/README.md`；面向使用者的说明见 `../../articles/skill-invocation-discipline.md`。

**最后更新**：2026-12-10
**版本**：2.24
**相关文件**：../AGENTS.md（主索引）、./norms/core/AGENTS-test.md（TDD、质量门禁）、./norms/core/AGENTS-docs.md（变更-文档映射）
