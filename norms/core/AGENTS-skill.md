# AGENTS-skill.md Skill 产物规范

> 归属：**核心层**（无偏离）；加载条件：开发 / 修改 `skills/` 下 skill（见 `./AGENTS.md` §二）。本文件是 skill 产物形态规则正文的唯一权威（`./AGENTS.md` §六.7）。
> 类型：**规范正文**
> 主体遵循 **Agent Skills 标准**（Anthropic 2025-10 发布；2026-10-22 捐入 Linux Foundation 旗下 Agentic AI Foundation（AAIF），成跨宿主事实标准）；只收 AINDops 团队增量，标准正文不复述（§六.10）。
> **读者**：skill 作者。运行者视角（怎么用 / 何时用 / 交接什么）见 `./docs/user-guide/maintainer.md`。

## 一、产物形态（引用标准）

- 一个 skill = 一个**文件夹**，内含 `SKILL.md`；`SKILL.md` [必须] 以 YAML frontmatter 起。
- **渐进披露**：agent 启动只加载每个 skill 的 `name` 与 `description`（L1）；命中后读 `SKILL.md` 正文（L2）；正文引用的 `references/` 与脚本按需加载（L3）。
- **frontmatter 兼容（D-30 裁决）**：AAIF 规范字段集 = `name` / `description` / `license` / `compatibility` / `metadata`，不含 `version`；本仓顶层 `version` 是**扩展字段**（跨宿主容忍度未逐家验证），保留为行为契约版本唯一锚；若出现宿主拒收未知字段，迁入 `metadata.version` 并同步 `check_skill_contracts`（复议触发点 = 新接入宿主报拒收）。
- 标准正文（`SKILL.md` 规范 / 渐进披露 / 脚本与推理边界）见 **Agent Skills 官方规范**：<https://agentskills.io/specification>；**最佳实践**（`SKILL.md` 正文 ≤500 行等）见 <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices>。本规范不复述。

## 二、目录与命名（团队增量）

- **目录**：skill 放 `skills/<name>/`，含 `SKILL.md` + `references/`；共享代码与契约放 `skills/_shared/`。
- **命名**：`aind-<对象>-<动作>`（`aind-` 为 AINDops 保留前缀）：
  - **段2 = 作用对象**（对谁做）；**段3 = 施动动作**（做什么）。
  - **两段 [必须] 都在**，**段序固定**（对象在前、动作在后）；禁止段序倒置、禁止缺段。
  - 对象词取该 skill **真正作用的对象 / 域**（不硬求全仓一词）；动作词取该 skill 的**施动动作**（多动作能力取其伞动词），[必须] 为**动词**，[禁止] 用名词 / 形容词（`ledger` / `report` 这类名词不作动作段）。
  - **对象段 [必须] 为单个词**：[禁止] 对象段内连字符复合出多词对象（如 design-system）；对象概念多层时取最贴切上位词，细节由 description 承载。
  - **复合对象判据**：[必须] 仅在「限定词 + 对象」构成**稳定术语**、且无单字上位词时才用复合对象；形态为**无连字符两段连写**（如 `localenv` = `local` + `env`），[禁止] 三段以上，[禁止] 以复合对象规避分层设计——分层归属由 `./AGENTS.md` §二 与入口矩阵判定，不靠命名拼接解决。
  - 例：`aind-project-audit`（对象 `norm` + 动作 `audit`）、`aind-feature-qualify`（对象 `feature` + 动作 `qualify`）、`aind-machine-provision`（对象 `machine` + 动作 `provision`）。
- **分发**：`aind-*` skill 由 AINDops CLI 部署为**副本**到目标项目 `<宿主装配面>/skills/`。**例外**：frontmatter 标记 `metadata.distribute: false`（「仅本仓」的正式标记）的 skill **不分发**、**仅 aindops 安装 / 使用**（公共层能力，如机器域 `aind-machine-provision`）。
- **改名 / 移动纪律**（改名或移动 `skills/<name>/` 时 [必须] 遵守）：
  - **旧名终检 [必须] 前移到 merge 之后**：覆盖「skill 目录名 = `SKILL.md` name = command 名 = `<宿主装配面>/skills/` 副本目录名」四面的旧名终检，[必须] 在 **merge（及携带 change 归档）之后**复跑；[禁止] 只以 feature worktree 的终检为准——被忽略产物占住的空壳目录只在长期 worktree**之后**出现，干净 feature worktree 结构性地看不见。
  - **在飞 change 的旧名引用 [必须] 在合并前处置**：引用被改名对象的**在飞 change**，[必须] 在合并前同步改名。
  - **守护**：`skills/_shared/tests/check_skill_residue.py` 报「空壳 skill 目录」（缺 `SKILL.md` 的 `aind-*` 目录）。

## 三、`SKILL.md` 结构（团队增量）

- **frontmatter** [必须] 含：`name`、`version`、`description`；可含 `metadata.requires.bins`（运行依赖）。
- **`description`** [必须] 为**面向搜索的摘要**：说清做什么 / 输入 / 输出，并含**反触发**（「不要用于 X / 走其它 skill」）。
- **description 不写类型标签**：只说做什么 / 输入 / 输出 / 反触发；类型只进 mode 表；[禁止] 用「流程类 / 能力类 / 入口层」给 skill 贴标签。
- **正文** [必须] 含章：执行入口、入参、安全红线、义务、停止纪律、标准驱动（指针引用 `references/`）、反触发、与共享模块协作边界。
- **入参表**：`SKILL.md` 的「入参」章 [必须] 为结构化入参表。形态判据本地完整如下；操作面示例与迁移维护见 `./skills/_shared/references/skill-input-contract.md`（该文件不承载判据）：
  - **六列，顺序固定**：参数 / 必填 / 默认 / 类型 / 引擎绑定 / 缺席行为。表是该章第一张 Markdown 表；[禁止] 把说明混进单元格。
  - **入参说明行**：入参表**上方**的最近非空行 [必须] 是一行说明，且含「加载面零参数」（守卫 I6d）；其余散文说明放表之后。
  - **必填列闭集**：`必填` / `可选`（[禁止] `必须` / `required` / `Y`）。
  - **默认列**：文本；无默认写 `—`。
  - **缺席行为列闭集**：`停止并报原因` / `取声明默认`；`必填` 行 [禁止] 留空或写「视情况」。
  - **引擎绑定列**：`<脚本路径> <参数串>` 或 `不适用（无引擎消费面）`；[禁止] 留空（留空即漏声明，判红）。
  - **脚本路径基准**：[必须] 相对仓库根写完整路径（skill 内部脚本写 `skills/...`，入口脚本写 `deploy/...`）；[禁止] `../` 形式——守卫按 `ROOT / <首 token>` 拼接，`../` 会越出仓库根并被判「脚本不存在」。
  - **参数解析段判据**：参数须命中脚本解析面之一——`argparse` 的 `add_argument(...)`、`case "$1"` 的 `--x)` 分支、`getopts` 选项串；注释 / 文档串里的 `--x` 字样不算命中。
  - **两种绑定形态**：开关参数（每个 `--x` 均须命中）与动词族（非 `--` token 命中该脚本 `verb_<token>()` 声明，`--x` 另按解析段判定）。
- **篇幅**：正文 [推荐] ≤500 行（标准）；超出时把细节拆入 `references/`。

## 四、`references/` 与脚本（团队增量）

- `references/` 承载**操作面与 skill 私有标准**（怎么执行 + 作者集判定随包的规则正文，宿主内容边界与归属判据见 `./AGENTS.md` §六.11 / §六.8 Q1——本节为 §六.11 的 skill 侧细则）+ **规范指针**；norms 规则正文 [禁止] 复述进 skill 产物，判据 [必须] 一律指针 / 活读引用（引用 [推荐] 一层深）。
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
- **分发副本**：master 侧 `<宿主装配面>/skills/<name>/` 由 `aind update` 再生（机制见 `cli/README.md`）；feature worktree 侧由本地镜像自举——`skills/_shared/local_copy_sync.py` 把当前 worktree `skills/` 镜像到同 worktree 副本（验证前 [必须] 同步，口径与义务见各 skill 内部验证标准），使会话运行期读到本轮改动；[禁止] 跨 worktree 取源；`<宿主装配面>/commands/` 仍归 CLI 生成。

## 六、归属与落点（团队增量）

> 全仓「内容 → 落点」总图见各项目 `openspec/config.yaml` 的 `context`（根 `AGENTS.md` §六.8 Q1）；本表只收 **skill 产物形态**的落点。

| 产物 | 落点 |
|------|------|
| skill 策略标准 | `skills/<s>/references/*-standards.md` |
| 共享契约 | `skills/_shared/references/` |
| 共享机制 | `skills/_shared/*.py` |
| 编排 | `skills/<s>/SKILL.md` |

> **仅本仓 skill**：个别公共层 skill（如 `aind-machine-provision`）标记「仅本仓」——不随 CLI 分发、仅 aindops 安装 / 使用；其余 `aind-*` 默认可分发。

## 七、承载形态与 mode 类型

### 7.1 三层

- **承载形态**：`skill` 包（Agent Skills 文件夹 + `SKILL.md`）、`entry`（项目 `deploy/deploy.sh` 动词）、`CLI`（`aind`）。承载形态不是类型。
- **skill**：mode 的包；一个 skill 可包多个 mode；[禁止] 给 skill 赋**单一**类型标签（流程类 / 能力类 / 入口层）。
- **mode**：类型的最小单位；`flow` / `capability`。
- **flow（流程）**：同线跨格子的路径 + 终态 + 门 + 停止纪律；会改变对象状态，可编排能力与入口。
- **capability（能力）**：单格判断 / 报告 / 受控写自身产物；无终态、无门；可带内部方法（`references/` 中的步骤 / 检查表），方法不等于流程。

### 7.2 判据

| 类型 | 判据 | 终态 / 门 | 步骤 |
|---|---|---|---|
| `flow` | 改变对象状态 + 推进顺序 + 停止纪律 | 必须有终态 + 门 | 可有 |
| `capability` | 输出判断 / 报告 / 受控写自身产物；无状态机 | 无 / 无 | **可有方法**（不算 flow） |

- [必须] 每个 `aind-*` skill 在 `SKILL.md` 执行入口段写 mode 表（格式见 `./skills/_shared/references/mode-schema.md`）；类型只进 mode 表，不进 description。
- [禁止] 用 skill 级「流程类 / 能力类 / 入口层」替代 mode 表；[禁止] 以「串联步骤」判 flow——flow 判据是状态推进 + 终态 + 门。
- [必须] 一个 skill 只声明**一个 mode**；mode 的 `id` = 动作段（同一动作不重复起名）。
- 同一对象的多动作 [必须] 按动作拆成多个 skill（如台账的 register / grade / close / dispatch）；跨对象 / 域另立 skill；[禁止] 把不同动作塞进一个包。
- `mode` 层长期保留：`type / 环 / 线 / path / 终态 / 门 / 契约` 仍由 mode 声明；「skill 两类型」是唯一 mode 类型的派生属性，[禁止] 在 frontmatter 或正文给 skill 贴类型标签。
- 内部方法（`references/` 中的步骤 / 检查表）不是 mode，不因「有步骤」另立 mode 或 skill（`./docs/technical/mode-system/README.md` §4）。
- 本仓 skill × mode 清单见 `./docs/reference/mode-matrix.md`（唯一投影）；[禁止] 在本文件维护第二份清单或计数。

## 八、加载面预算（团队增量）

- [必须] `SKILL.md` 字节数与 frontmatter `description` 字数由 `./skills/_shared/tests/check_skill_budget.py` 以**基线棘轮**守卫（引用基准：仓库根）：存量 skill 不得增长（基线 `skills/_shared/tests/skill_surface_budget.json`），新增 skill 上限 `3072` 字节 / `200` 字；有意增改须 `--update` 并在 change 中说明理由。
- 长期目标（`SKILL.md` ≤3KB、`description` ≤200 字）对存量分批收敛，本条不要求一次到位；预算守卫不替代「一 mode 一 skill」与 `references/` 按需加载纪律（§三 / §四）。

**最后更新**：2026-12-10
**版本**：3.7
**相关文件**：./AGENTS.md（路由表 + 元规则）、./docs/user-guide/maintainer.md（维护者手册）、./norms/flow/AGENTS-workbench.md（openspec 边界）、./skills/_shared/references/base-definition.md（运行时基础定义 / 委托边界）
**参考规范**：Agent Skills（Anthropic；官方规范 https://skill.md/ · 最佳实践 platform.claude.com/docs/en/agents-aind-tools/agent-skills/best-practices）
