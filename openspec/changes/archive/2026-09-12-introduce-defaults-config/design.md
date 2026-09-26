## Context

动机见 `proposal.md` - Why。承接 B1/B2：层归属与引用已收敛，本 change 处理「默认值 vs 规范」的分离。当前 `openspec/` 有活动 change（`introduce-defaults-config`、`extract-shared-code-norm`），本 change 不触碰后者范围。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 建立 `agents-defaults.yaml` 作为默认值唯一来源
- 语言规范去内联版本号、目录结构默认化
- 修 `ts.md` 内部矛盾与 TS/Vue 结构冲突
- 白名单放行配置、路由登记

**Non-Goals:**
- 不做共享规范提炼 / 语言文件瘦身（属 `extract-shared-code-norm`）
- 不引入「父规范默认 + 专项显式覆盖」的通用条款（除 TS/Vue 个案外的其余父子边界，后续处理）
- 不改任何规范的实际规则语义（仅把默认值搬出正文）

## Decisions

### 决策1：新增 `agents-defaults.yaml` 承载默认值

**选择**：仓库根新增 YAML 配置文件，含 `toolchain`（各语言版本）与 `layout`（各类型默认结构）两组。

**理由**：默认值会迭代（版本升级、结构偏好变化），规范应稳定。分离后改默认值不动规范。

**替代方案**：把默认值放根 `AGENTS.md`——否决，仍是规范正文，且每次迭代都要改一个被全量加载的规范文件。

### 决策2：版本默认取各语言「最新稳定版」

**选择**：`toolchain` 取各语言当前最新稳定版（apply 阶段以官方发布核实后写入）。

**理由**：用户明确取最新稳定版；低版本默认会把新项目锚在旧版本上（如 Go 1.21 已 EOL）。

**替代方案**：取 LTS/保守值——否决，用户要最新。

### 决策3：目录结构默认化，TS/Vue 统一由默认表达

**选择**：结构从「所有项目统一 X / 必须 X」改为「默认 X，项目可调整」；`layout.typescript` 给出默认，Vue 等框架项目在其基础上按框架特征组织；`ts.md` 与 `ts-vue.md` 均指向配置，不再各写死一套。

**理由**：结构随项目/框架而异，正是「默认值」性质。父说扁平、子说嵌套的矛盾由此消失。

### 决策4：修 `ts.md` 内部矛盾

**选择**：`ts.md:11`「无需嵌套包目录」与 `:27`「或按功能子目录组织」统一为「默认结构见 `agents-defaults.yaml`；可按功能组织子目录」。

**理由**：同文件自相矛盾，AI 无所适从。

### 决策5：白名单放行配置

**选择**：`.gitignore` 与 `.githooks/pre-commit` 的 `ALLOWED_PATTERNS` 增加 `agents-defaults.yaml`。

**理由**：仓库当前只放行 `AGENTS-*.md` 等，配置需显式放行才能提交。

## Risks / Trade-offs

- [opencode 只自动加载 `.md`，YAML 不会被自动注入] → 规范显式写「默认值见 `./agents-defaults.yaml`」，AI 按需 Read；随规范一起部署
- [「最新稳定版」本身会变] → 正是移到配置的目的；迭代只改配置
- [版本值写错] → apply 阶段以官方发布核实；配置可后续修订
- [白名单改动破坏 hook] → 改后运行 `test-check-spec-consistency.sh` 验证

## Migration Plan

- apply：新建 `agents-defaults.yaml`；改 5 个语言规范 + `AGENTS.md`；改白名单；运行一致性脚本
- 回滚：规范文件与白名单可 git 还原；删除 `agents-defaults.yaml`
- 归档：sync `norm-layer-model`（新增 1 条）

## Open Questions

- 各语言「最新稳定版」的确切版本号——apply 时核实，不作为规划阻塞
