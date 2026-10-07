# Proposal

## Why

团队在给 AI agent 建立技能库时，缺少一份对业界 skill 开发经验的系统综述。公开资料分散在多篇官方文档、工程博客与论文里，且整个领域只有约一年（Agent Skills 于 2025-10 发布），可复用的原则与仍在分裂的分歧混在一起。没有一份可审、可引用的综述，团队与读者只能零散拼凑，也容易把单篇观点当成结论。

本次要产出一篇技术文章，把这些资料串成一条线，区分「已可放心复用」与「仍在分裂、值得观望」。

## What Changes

- 新增一篇 `articles/` 类技术文章（文件名待定，见 design），按 `AGENTS-article.md` 的「单一连贯编号正文 / 标题内容化 / 事实纪律」要求撰写。
- 文章题眼（A）：**Skill 开发是一门只有一岁的工程学科**——它复用软件工程纪律，只换了介质。
- 文章覆盖九个正文主题：业界时间线；能力型 vs 偏好型；脚本与推理的边界；粒度（一个 skill 一个动词）；渐进披露三层；description 作为触发接口；把 skill 当软件（评测 / CI / 版本 / 安全）；三处业界分歧；落地清单。
- 附带核源：对文中硬断言（arXiv 编号、发布/发布日期）逐一核源，无法核对者显式标「未验证」。
- **不改动**规范、skill、CLI 或任何代码。

## Capabilities

### New Capabilities

（无——本 change 只新增一篇文档类文章，不引入系统行为。）

### Modified Capabilities

（无——无 spec 级行为变更。）

> 本 change 无 spec 级行为变更，仅新增 `articles/` 文档产物；`.openspec.yaml` 已置 `skip_specs: true`。
> 文章正文与分章大纲属 design/tasks 描述，非 spec 行为契约。

## Impact

- 新增：一个 `articles/<文章名>.md` 文件。
- 引用：Anthropic 官方（工程博客 / 文档）、Red Hat 工程博客、arXiv 论文等外部来源，均在文中标注来源或「未验证」。
- 不改动：`norms/`、`skills/`、`cli/`、`openspec/specs/`、`docs/`。
- 无 API、依赖或运行时影响。
