# Proposal

## Why

`norms/flow/AGENTS-openspec.md` 名实错位：文件名是「openspec 规范」，内容约 2/3 是变更工作台治理（worktree 分治 / tasks 政策 / 钩子检查 / 调用纪律）。三类问题并存：

- **与工具重复**：§四 34 行里 31 行是 openspec 工具行为复述——`config.yaml` YAML 模板含 `operations` 段、`<project_context>` 注入时机、`project.md` 迁移提示。openspec 在运行时按工件注入 `instruction`（tasks / apply 的 `operationGuidance`），工具源每轮重新声明；规范再抄一份，是双事实源且随工具版本漂移。
- **自相矛盾**：§五 明写「不固化具体 skill 名与子命令（随工具版本变化）」，§三 却以四个 skill 名为小节标题，§四.2 固化 config schema。
- **衰减**：§二 L30 引用不存在的钩子行「三类任务各至少一项」（历史清扫已删该行，指针未跟删），同一行的「三类任务自动归类」全仓无消费者；`skills/_shared/tests/norm_keywords.yaml` 把「钩子表」映射到 §四（实为 §三）。

触发条件也写窄了：路由表写「执行 openspec 操作」，但 §六 在准出 / 准入被消费（`skills/aind-feature-qualify/references/verify-standards.md` 3 处、`skills/aind-feature-admit/references/integration-standards.md` 3 处），收口链只能靠硬指针够到规则。

为何现在：AINDops 全量更名已收口，`AGENTS-openspec.md` 只升版 2.21（仅改 §7.1 skill 族名为 `aind-*`），失配仍在。趁 D-36 加载面裁决之前先归位，避免下一轮瘦身继续在旧名字与双事实源上叠加。

## What Changes

- **改名**：`norms/flow/AGENTS-openspec.md` → `norms/flow/AGENTS-workbench.md`；H1 改为「变更工作台规范」，层级不变（流程层）。
- **保留小节编号**：§四 瘦身、§五 保留，使 §二 / §三 / §4.1 / §六 / §七 锚点全部有效（20 处带锚引用不需改锚）。
- **删工具复述**：§四 34 行压到约 6 行——只留「`context` 必含目录结构」这条团队要求 + 一句「字段与实现以工具文档为准」；删 §四.2 YAML 模板、§四.3 `project.md` 迁移。
- **删死机制**：§二 L28–L30（三类任务自动归类与指向不存在的钩子行）；§三 L78 `validate` 注；§一 命令枚举与自指闭环合并。
- **加稳定性说明**：§三 首段补「阶段清单随工具版本演进，本节只附着团队检查」。
- **指针清扫**：87 处 / 43 文件（手写源 27 件）；`.dsh` 镜像 12 件同步；`cli/src` 改注释后重建 `cli/dist`；修 `norm_keywords.yaml` 陈旧锚。
- **路由与地图**：`AGENTS.md` §二 路由行改名，触发条件由「执行 openspec 操作」改为「变更工作台作业（propose / apply / 准出 / 准入 / 归档 / worktree 操作）」；`docs/reference/norm-map.md`、`docs/reference/skill-map.md` 同步。
- **不改**：`openspec/changes/archive/**` 与 `dev-notes/**` 的历史记录（历史不可回写）；openspec 工具与自带 skill；`and-*` → `aind-*` 命名（上一轮已收口）。
- **下游承接**：无 BREAKING——下游经 `aind update` 分发刷新 norms 文本，旧路径引用随分发消失；下游若自建指针指向旧路径，需在其下次 `aind update` 后自查。

## Capabilities

无。本 change 为规范正文归位与瘦身，不改变产品行为；`.openspec.yaml` 已设 `skip_specs: true`。

## Impact

- 规范：`norms/flow/AGENTS-openspec.md` → `AGENTS-workbench.md`（改名 + 内容瘦身）。
- 路由与地图：`AGENTS.md` §二、`docs/reference/norm-map.md`、`docs/reference/skill-map.md`。
- 指针：`norms/` 9 件、`skills/` 11 件（`.dsh` 镜像 12 件）、`cli/src` 1 件 + 生成 `cli/dist`、`articles/skill-invocation-discipline.md` 1 处。
- 无代码、无接口、无行为变更。
