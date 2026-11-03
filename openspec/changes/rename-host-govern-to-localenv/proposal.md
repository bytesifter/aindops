# Proposal

## Why

`and-host-govern` 的对象词是「主机（host）」，它把这套能力锚在「磁盘空间与布局」上；但该能力的实际定位已经演进为**本地 agent 开发环境的保养**——一边回收 OS / 包管理器 / 工具链的可再生占用，一边处理 agent 工具自身持久化的应用状态（跨项目 project 行、孤立会话、空壳 worktree、DB 备份）。继续用 `host` 在两处产生实际代价：

- **与机器族撞词**：`and-machine-manage` 管远程测试机、`and-host-govern` 管本机，同一个「机器」概念用了两个不同的英文词（machine / host），命名体系没有可依据的判据。
- **与环境族无层级**：`and-env-ready`（项目配置面）、`and-env-tidy`（项目 git 实体）都锚在「环境」，而管这层环境**地基**的能力却叫 host，读不出「本机环境 ⊃ 项目环境」的包含关系。

同时该 skill 已声明仅本仓（`metadata.distribute: false`），但**声明面一处未写**——标题、正文都没有「仅本仓」字样，只有翻 frontmatter 才看得出来；同类 `and-machine-manage` 的标题与正文首段都明写了，两者写法不一致。

另有一处必须先处置的既有漂移：`openspec/specs/and-host-govern/spec.md` 是 `2026-11-02-add-host-clean-file-sweep` 归档时未声明 `skip_specs` 产生的回归，违反 §六.9「`openspec/` 不设 specs」。改名若只改 skill，会留下一个以退役名命名的悬空 spec。

## What Changes

- **BREAKING** skill 改名 `and-host-govern` → `and-localenv-govern`：「skill 目录名 = `SKILL.md` 的 `name` = 命令名 = `.opencode/skills/` 副本目录名」四面一致（`check_skill_contracts.py` I1）。
- **BREAKING** 产物 schema 标识改名：`and-host-govern/result/1`、`/ledger/1`、`/suggestions/1` → `and-localenv-govern/result/1`、`/ledger/1`、`/suggestions/1`；**读取侧 [必须] 双向兼容旧标识**——`dev-notes/host/<hostname>/ledger.jsonl` 已有 16 次运行历史、`suggestions.json` 已落盘，历史行 [禁止] 回改。
- **BREAKING** 声明面键改名：`.opencode/andops.yaml` 的 `skills.and-host-govern.*` → `skills.and-localenv-govern.*`（旧键不再解析，属显式迁移）。
- 声明面补「仅本仓」：标题与 `SKILL.md` 正文首段明写 `metadata.distribute: false`、仅 andops 安装 / 使用，与 `and-machine-manage` 对齐。
- `norms/AGENTS-skill.md` §二 补**复合对象判据**：`localenv` 属「限定词 + 对象」的术语化连写，需明文允许并限定形态（无连字符、两段为限），避免后续长成 `and-projectenv-*` / `and-remoteenv-*`。
- `norms/retired-names.yaml` 登记 `and-host-govern` → `and-localenv-govern`。
- 文档四处同步：根 `README.md`、`docs/architecture/business.md`、`docs/technical/skill-system/entry-matrix.md`、`docs/user-guide/ops-skills-manual.md`。
- 守卫与测试同步：`docs-consistency.test.ps1`（D2–D5 硬断言四处提及）、`config.test.ps1`（硬编码声明路径）、`integration.test.ps1`、`artifacts.test.ps1`（schema 断言）、`_testlib.ps1`。
- 按 §六.9 退役 `openspec/specs/and-host-govern/`：先逐条核对 25 条 requirement 已由 `skills/and-localenv-govern/references/cleanup-standards.md` 与 `migration-standards.md` 承载，缺口补进 `references/` 后再删除目录；**不随改名迁 spec id**。
- 历史证据保持原址：`dev-notes/host/<hostname>/` 目录名与历史报告内文不回改。

## Capabilities

### New Capabilities

（无。本次只有命名与声明面变更，行为零变化，`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无。能力行为契约按 §六.9 随包维护在 `skills/and-localenv-govern/SKILL.md` + `references/`，不进 `openspec/specs/`。既有 `openspec/specs/and-host-govern/` 是误建产物，按退役处理而非修订。）

## Impact

- **skill 包**：`skills/and-host-govern/` 整目录改名（`SKILL.md` / `references/` 2 份 / `scripts/**` 14 份 / `tests/**` 9 份，其中 `@component` 注释、ledger / result / suggestions schema 字面量、`skills.and-host-govern` 声明路径全部随改）。
- **装配面**：`.opencode/skills/and-localenv-govern/`、`.opencode/commands/and-localenv-govern.md`、`.opencode/.andops-manifest.json` 由 `and update` 再生（**注意**：`and update` 在 linked worktree 结构性不可用——CLI 判「linked worktree 不是安装目标」，其 `.opencode/` 由 git 检出提供；feature worktree 内改用 `python skills/_shared/local_copy_sync.py` 镜像 + 按 `cli/templates/command.md` 渲染命令 + 手工改 manifest，merge 后由主工作树 `and update` 权威再生）；`.opencode/andops.yaml` 声明键手工改名。
- **规范**：`norms/AGENTS-skill.md` §二（命名判据）、`norms/retired-names.yaml`（旧名台账）。
- **文档**：根 `README.md`、`docs/architecture/business.md` §3 能力地图、`docs/technical/skill-system/entry-matrix.md`、`docs/user-guide/ops-skills-manual.md`。
- **openspec**：删除 `openspec/specs/and-host-govern/`（25 条 requirement 核对后退役）；`openspec/specs/` 回到空目录，§六.9 恢复成立。
- **不触及**：`cli/templates/command.md` 的跨项目措辞归 `add-localenv-app-reclaim`；`dev-notes/host/**` 历史证据不回改；**任何目标项目装配面**——该 skill `distribute: false`，改名对下游零影响。
