# Proposal

## Why

规范体系（`norms/AGENTS-*.md`）只有「层归属表」（何时加载），没有「规范准入判据」（一条规则该不该进规范、放哪、怎么写）——导致三条现实问题：

1. **归属边界不清**：跨项目通用 vs 项目特有没有可执行判据，语言规范 §7 甚至把「项目特有翻译对照」推回规范；
2. **注入时机不定**：根 `AGENTS.md` 只承载路由表（软注入），高违反代价的规则没有硬保证机制，规范仓库自己的 `openspec/config.yaml` context 都是空的；
3. **引用化执行不一致**：`§六.10` 声明「禁止复述官方标准正文」，语言规范已引用化（6c80e0d），但 `AGENTS-project.md` §5.3 分支管理仍完整复述 GitHub Flow / semver 正文。

不定义边界，AndOps 的规范就退化为「又一堆没人执行的文档」——标准（规范）与项目事实（context）的分工、注入强度与内容纯度都无法落地。

## What Changes

- **新增「规范准入三问」判据**（写入 `AGENTS.md` §六 内容纪律族，作为 §六.8 规范准入的可执行补充）：
  - **Q1 归属**：跨项目通用 → 规范；项目特有（目录/技术栈/放置规则/禁止区）→ `openspec/config.yaml` context
  - **Q2 注入**：违反代价高需硬保证 → 摘要进根 `AGENTS.md`；代价中 → openspec 钩子表 / skill 运行时；代价低 → 路由表指向
  - **Q3 引用**：官方/开源标准正文 → 一行引用 + 链接；团队增量 → 写全
- **修正语言规范边界模糊**（`AGENTS-language.md` §7）：项目特有翻译对照的扩展从「进规范」改为「走项目 context」
- **§5.3 分支管理引用化**（`AGENTS-project.md`）：GitHub Flow / semver 正文替换为一行引用 + 链接，只保留团队增量（kebab-case 动词短语、worktree 承载、禁旧版本线、只向前修复）
- **AndOps 自身 context 补填**：`openspec/config.yaml` context 填入本仓库目录结构描述（示范 Q1 落地，自身遵守自己定的规则）
- **不改**：skill 逻辑（`and-*-audit` 均运行时经根 AGENTS.md 定位抽取，不受规范文本结构影响）、cli 模板、`agents-defaults.yaml`、其他规范文件正文

## Capabilities

<!-- skip_specs: true —— 纯规范体系文档变更（新增准入判据 + 引用化 + context 补填），不改任何 skill 行为契约；规范内容变更走 skip_specs，符合 AGENTS.md §六.9 -->

### New Capabilities

<!-- 无：不引入新行为能力 -->

### Modified Capabilities

<!-- 无：skill 运行时经根 AGENTS.md 定位规范体系，不写死规范文件/章节；准入判据与引用化不影响任何 skill 契约 -->

## Impact

- 修改：`AGENTS.md` §六（新增准入三问）、`AGENTS-language.md` §7（边界修正）、`AGENTS-project.md` §5.3（引用化）、`openspec/config.yaml`（context 补填，本仓库自身）
- 不修改：`norms/AGENTS-code.md`、`AGENTS-docs.md`、`AGENTS-notebook.md`、`AGENTS-article.md`、`AGENTS-feishu.md`、`AGENTS-openspec.md`、`agents-defaults.yaml`、`cli/`、`skills/`
- 外部影响：无——所有改动为规范文本与项目配置，skill 不写死规范文件/章节路径，审计类 skill 运行时抽取天然兼容
- 行为影响：§5.3 分支管理删除复述正文后，AI 执行分支操作需按链接的 GitHub Flow 标准行事；团队增量（worktree 承载等）不变
