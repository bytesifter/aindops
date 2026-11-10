# AGENTS-skill.md Skill 产物规范

> 本文件是 AndOps skill **产物形态**的规则正文**唯一权威**（`../AGENTS.md` §六.7）。归属：触发层（开发 / 修改 `skills/` 下 skill 时加载，见 `../AGENTS.md` §二）。
> 主体遵循 **Agent Skills 标准**（Anthropic 2025-10 发布；2025-12-18 起为跨平台开放标准）；只收 AndOps 团队增量，标准正文不复述（§六.10）。
> **读者**：skill 作者。运行者视角（怎么用 / 何时用 / 交接什么）见 `../docs/user-guide/ops-skills-manual.md`。

## 一、产物形态（引用标准）

- 一个 skill = 一个**文件夹**，内含 `SKILL.md`；`SKILL.md` [必须] 以 YAML frontmatter 起。
- **渐进披露**：agent 启动只加载每个 skill 的 `name` 与 `description`（L1）；命中后读 `SKILL.md` 正文（L2）；正文引用的 `references/` 与脚本按需加载（L3）。
- 标准正文（`SKILL.md` 规范 / 渐进披露 / 脚本与推理边界）见 **Agent Skills 官方规范**：<https://skill.md/>；**最佳实践**（`SKILL.md` 正文 ≤500 行等）见 <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices>。本规范不复述。

## 二、目录与命名（团队增量）

- **目录**：skill 放 `skills/<name>/`，含 `SKILL.md` + `references/`；共享代码与契约放 `skills/_shared/`。
- **命名**：`and-<对象>-<动作>`（`and-` 为 AndOps 保留前缀）：
  - **段2 = 作用对象**（对谁做）；**段3 = 施动动作**（做什么）。
  - **两段 [必须] 都在**，**段序固定**（对象在前、动作在后）；禁止段序倒置、禁止缺段。
  - 对象词取该 skill **真正作用的对象 / 域**（不硬求全仓一词）；动作词取该 skill 的**施动动作**（多动作能力取其伞动词）。
  - **对象段 [必须] 为单个词**：[禁止] 对象段内连字符复合出多词对象（如 design-system）；对象概念多层时取最贴切上位词，细节由 description 承载。
  - **复合对象判据**：[必须] 仅在「限定词 + 对象」构成**稳定术语**、且无单字上位词时才用复合对象；形态为**无连字符两段连写**（如 `localenv` = `local` + `env`），[禁止] 三段以上，[禁止] 以复合对象规避分层设计——分层归属由 `../AGENTS.md` §二 与入口矩阵判定，不靠命名拼接解决。
  - 例：`and-norm-audit`（对象 `norm` + 动作 `audit`）、`and-feature-qualify`（对象 `feature` + 动作 `qualify`）、`and-machine-manage`（对象 `machine` + 动作 `manage`）。
- **分发**：`and-*` skill 由 AndOps CLI 部署为**副本**到目标项目 `<宿主装配面>/skills/`。**例外**：frontmatter 标记 `metadata.distribute: false`（「仅本仓」的正式标记）的 skill **不分发**、**仅 andops 安装 / 使用**（公共层能力，如机器域 `and-machine-manage`）。
- **改名 / 移动纪律**（改名或移动 `skills/<name>/` 时 [必须] 遵守）：
  - **旧名终检 [必须] 前移到 merge 之后**：覆盖「skill 目录名 = `SKILL.md` name = command 名 = `<宿主装配面>/skills/` 副本目录名」四面的旧名终检，[必须] 在 **merge（及携带 change 归档）之后**复跑；[禁止] 只以 feature worktree 的终检为准——被忽略产物占住的空壳目录只在长期 worktree**之后**出现，干净 feature worktree 结构性地看不见。
  - **在飞 change 的旧名引用 [必须] 在合并前处置**：引用被改名对象的**在飞 change**，[必须] 在合并前同步改名。
  - **守护**：`skills/_shared/tests/check_skill_residue.py` 报「空壳 skill 目录」（缺 `SKILL.md` 的 `and-*` 目录）。

## 三、`SKILL.md` 结构（团队增量）

- **frontmatter** [必须] 含：`name`、`version`、`description`；可含 `metadata.requires.bins`（运行依赖）。
- **`description`** [必须] 为**面向搜索的摘要**：说清做什么 / 输入 / 输出，并含**反触发**（「不要用于 X / 走其它 skill」）。
- **正文** [必须] 含章：执行入口、入参、安全红线、义务、停止纪律、标准驱动（指针引用 `references/`）、反触发、与共享模块协作边界。
- **篇幅**：正文 [推荐] ≤500 行（标准）；超出时把细节拆入 `references/`。

## 四、`references/` 与脚本（团队增量）

- `references/` 承载**操作面与 skill 私有标准**（怎么执行 + 作者集判定随包的规则正文，归属判据见 `../AGENTS.md` §六.8 Q1）+ **规范指针**；norms 规则正文 [禁止] 复述进 skill 产物，判据 [必须] 一律指针 / 活读引用（引用 [推荐] 一层深）。
- **脚本 vs LLM 边界**：机械层（取数 / 格式化 / 校验）交脚本；推理层（判断 / 边缘情况）留 LLM 指令。
- **不变量 / 流程 / 手段三分**（[必须]）——skill 每处规定按此归类：
  - **不变量**：永远成立、AI 无裁量权 → 写为 `[必须]` / `[禁止]`，并配**确定性校验**（脚本 / 显式命令）。
  - **替代守护**：不变量守护对象为 LLM 自身裁量行为、无动作路径可卡时（如审计类 skill 的「只读不自动修」），以「显式 `[禁止]` + 判定标准进 `references/` + 报告留痕供人工覆核」替代确定性校验；技术上可配校验的不变量仍 [必须] 配校验。
  - **流程**：顺序关乎安全 / 正确 → 写为步骤。
  - **手段**：无对应不变量的选择 → [禁止] 写死，交 AI 依「目标 + 共享基础定义」决定并留痕。
- [必须] 每条 `[必须]` / `[禁止]` 能回答「它守护哪条不变量 / 安全红线」；答不出即为**手段**，[必须] 降级为 AI 裁量（或提炼出真正的不变量再写死）。
- [禁止] 为单个边缘情况追加条款（**规则增生**）；边缘情况 [必须] 落原则 / 委托边界裁决。
- **模态统一（skill 产物）**：SKILL.md 与 `references/` 的模态标记 [必须] 只用 `[必须]` / `[禁止]` / `[推荐]` 三档；[禁止] 出现 `SHALL` / `MUST`（含 `SHALL NOT` / `MUST NOT`）。守护：`skills/_shared/tests/check_skill_contracts.py`（I4）。
- **运行时裁决依据**：AI 在未写死处自主决定的依据为共享**基础定义** `./skills/_shared/references/base-definition.md`（价值序 + 不变量 + 委托边界；安全地板见其 §四所指 `./skills/_shared/references/safety-redlines.md`）。

## 五、版本与分发（团队增量）

- **版本**：`SKILL.md` frontmatter `version` 是行为契约的**唯一版本锚**；行为正文变更 [必须] 提升 `version`（分发副本一致性由 `skills/_shared/tests/check_skill_copy_sync.py` 守护）。
- **分发副本**：master 侧 `<宿主装配面>/skills/<name>/` 由 `and update` 再生（机制见 `cli/README.md`）；feature worktree 侧由本地镜像自举——`skills/_shared/local_copy_sync.py` 把当前 worktree `skills/` 镜像到同 worktree 副本（验证前 [必须] 同步，口径与义务见各 skill 内部验证标准），使会话运行期读到本轮改动；[禁止] 跨 worktree 取源；`<宿主装配面>/commands/` 仍归 CLI 生成。

## 六、归属与落点（团队增量）

> 全仓「内容 → 落点」总图见各项目 `openspec/config.yaml` 的 `context`（根 `AGENTS.md` §六.8 Q1）；本表只收 **skill 产物形态**的落点。

| 产物 | 落点 |
|------|------|
| skill 策略标准 | `skills/<s>/references/*-standards.md` |
| 共享契约 | `skills/_shared/references/` |
| 共享机制 | `skills/_shared/*.py` |
| 编排 | `skills/<s>/SKILL.md` |

> **仅本仓 skill**：个别公共层 skill（如 `and-machine-manage`）标记「仅本仓」——不随 CLI 分发、仅 andops 安装 / 使用；其余 `and-*` 默认可分发。

## skill 类型（流程类 / 能力类 / 入口层）

> 判据一句话：**会不会改变对象状态 + 有没有门禁** → 有则流程类；**输入输出是否单一** → 是则能力类。

| 类型 | 定义 | 允许 | 禁止 |
|---|---|---|---|
| **流程类** | 有终态判定 + 门禁 + 停止纪律 + 推进顺序，会改变对象状态（准入 / 准出 / 发布 / 废弃 / 看管） | 编排能力调用、门禁判定、状态推进、留痕 | 实现能力细节（构建 / 部署 / 测试执行 / 审计规则正文） |
| **能力类** | 单一输入 → 单一输出，幂等可重入（审计 / 诊断 / 盘点 / 台账 / 机器治理） | 被任意流程调用；只读或受控写自身产物 | 承担放行判定、写主干结构、推进状态机 |
| **入口层** | 能力的另一种载体（项目 `deploy/deploy.sh` 动词：`build` / `up` / `check` / `test` / `smoke` / `recycle` / `warm`） | 被流程以动词调用 | 被 skill 绕过直连底层（`kubectl` / `helm` / 集群 API） |

- 归类义务：每个 `and-*` skill [必须] 在 `SKILL.md` 的执行入口段自述其类型；[推荐] 一个 skill 只承担一种类型，混合者按类型拆分（如「盘点 + 处置」应拆为能力 + 流程）。
- 归类判据：流程类 skill 出现"如何构建 / 如何跑测试 / 审计规则正文"即越界；能力类 skill 出现"放行 / 阻断 / 推进"即越界。能力类可含**输入前置**（如「源选择」「规范自检」——不满足即停自身，不产出交付判定），但 [禁止] 判定「本交付是否可合并 / 可准入」——该判定只在流程类与 `worktree_merge_check.py`。
- 本仓归类（14 个 `and-*`）：**流程类** `and-feature-qualify` / `and-feature-admit` / `and-feature-discard` / `and-env-tidy`（处置面）/ `and-version-release`（占位）；**能力类** `and-article-validate` / `and-norm-audit` / `and-design-audit` / `and-implementation-audit` / `and-upstream-audit` / `and-worktree-audit` / `and-env-ready` / `and-machine-manage` / `and-localenv-govern`；**混合待拆**：`and-env-tidy`（盘点=能力 + 处置=流程，[推荐] 拆）。

**最后更新**：2026-11-05
**版本**：2.11
**相关文件**：../AGENTS.md（路由表 + 元规则）、../docs/user-guide/ops-skills-manual.md（运行者手册）、./norms/AGENTS-openspec.md（openspec 边界）、./skills/_shared/references/base-definition.md（运行时基础定义 / 委托边界）
**参考规范**：Agent Skills（Anthropic；官方规范 https://skill.md/ · 最佳实践 platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices）
