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
  - 例：`and-norm-audit`（对象 `norm` + 动作 `audit`）、`and-feature-qualify`（对象 `feature` + 动作 `qualify`）、`and-machine-manage`（对象 `machine` + 动作 `manage`）。
- **分发**：`and-*` skill 由 AndOps CLI 部署为**副本**到目标项目 `.opencode/skills/`。**例外**：frontmatter 标记 `metadata.distribute: false`（「仅本仓」的正式标记）的 skill **不分发**、**仅 andops 安装 / 使用**（公共层能力，如机器域 `and-machine-manage`）。
- **改名 / 移动纪律**（改名或移动 `skills/<name>/` 时 [必须] 遵守）：
  - **旧名终检 [必须] 前移到 merge 之后**：覆盖「skill 目录名 = `SKILL.md` name = spec ID = command 名 = `.opencode/skills/` 副本目录名」五面的旧名终检，[必须] 在 **merge（及携带 change 归档）之后**复跑；[禁止] 只以 feature worktree 的终检为准——被忽略产物占住的空壳目录、与归档写回的旧名 spec，都只在长期 worktree / 归档**之后**出现，干净 feature worktree 结构性地看不见。
  - **在飞 change 的旧名引用 [必须] 在合并前处置**：引用被改名对象、或携带其**旧名 spec delta** 的**在飞 change**，[必须] 在合并前同步改名（或收敛其 delta 目标）；[禁止] 留到归档时按旧名写回、复活旧名能力 spec。
  - **守护**：`skills/_shared/tests/check_skill_residue.py` 报「空壳 skill 目录」（缺 `SKILL.md` 的 `and-*` 目录）与「悬空 `and-*` 能力 spec」（无对应 skill）。

## 三、`SKILL.md` 结构（团队增量）

- **frontmatter** [必须] 含：`name`、`version`、`description`；可含 `metadata.requires.bins`（运行依赖）。
- **`description`** [必须] 为**面向搜索的摘要**：说清做什么 / 输入 / 输出，并含**反触发**（「不要用于 X / 走其它 skill」）。
- **正文** [必须] 含章：执行入口、入参、安全红线、义务、停止纪律、标准驱动（指针引用 `references/`）、反触发、与共享模块协作边界。
- **篇幅**：正文 [推荐] ≤500 行（标准）；超出时把细节拆入 `references/`。

## 四、`references/` 与脚本（团队增量）

- `references/` 承载**行为标准 / 契约**（本 skill 的规则正文）；引用 [推荐] 一层深。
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

## 五、采用声明与分发（团队增量 + 指针）

- **采用声明**：skill 的 `openspec/specs/<s>/spec.md` [必须] 为**指针式**（规则见 `./norms/AGENTS-openspec.md`）。
- **对齐版本**：行为契约式 spec（requirement 数 >1）[必须] 在 Purpose 段末携带「对齐版本: <v>」，值与 `SKILL.md` frontmatter `version` 一致；行为正文变更 [必须] 提升 `version` 并同步受影响 spec 的对齐行（守护：`check_skill_contracts.py` I5；纯指针式 spec 可选携带，携带即校验）。
- **分发副本**：master 侧 `.opencode/skills/<name>/` 由 `and update` 再生（机制见 `openspec/specs/andops-cli`）；feature worktree 侧由本地镜像自举——`skills/_shared/local_copy_sync.py` 把当前 worktree `skills/` 镜像到同 worktree 副本（验证前 [必须] 同步，口径与义务见各 skill 内部验证标准），使会话运行期读到本轮改动；[禁止] 跨 worktree 取源；`.opencode/commands/` 仍归 CLI 生成。

## 六、归属与落点（团队增量）

| 产物 | 落点 |
|------|------|
| 团队规范 | `./norms/AGENTS-*.md` |
| 项目接口规范（跨项目标准，如部署） | `./norms/AGENTS-*.md`（如 `./norms/AGENTS-deploy.md`） |
| skill 策略标准 | `skills/<s>/references/*-standards.md` |
| 共享契约 | `skills/_shared/references/` |
| 共享机制 | `skills/_shared/*.py` |
| 编排 | `skills/<s>/SKILL.md` |
| 项目声明 | `.opencode/andops.yaml` |
| 项目实现 | `deploy/deploy.sh` |

> **仅本仓 skill**：个别公共层 skill（如 `and-machine-manage`）标记「仅本仓」——不随 CLI 分发、仅 andops 安装 / 使用；其余 `and-*` 默认可分发。

**最后更新**：2026-10-24
**版本**：2.8
**相关文件**：../AGENTS.md（路由表 + 元规则）、../docs/user-guide/ops-skills-manual.md（运行者手册）、./norms/AGENTS-openspec.md（openspec 边界）、./skills/_shared/references/base-definition.md（运行时基础定义 / 委托边界）
**参考规范**：Agent Skills（Anthropic；官方规范 https://skill.md/ · 最佳实践 platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices）
