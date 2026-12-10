# Proposal

## Why

`.local/` 私有学习面在正规加载路径完全隐形（D-49）：

- `norms/agents-defaults.yaml` 的 `layout` 段有 java / go / typescript / typescript-vue / python / docs / test / dev_notes / notebook / monorepo 十键，**无 `local_private`**；根 `AGENTS.md` 全文 grep `.local` 0 命中；`openspec/config.yaml` context 目录总图也没有它。
- 后果已实证一次：myllm-example 的 AI 会话受托写学习计划，按正规路径查不到既有计划，另建独立计划文件于入库路径 `learning/`，当日人工修正才删掉。
- 各项目实际已在用 `.local/`（`cache/ cards/ notes/` + `learning-plan.md`），且形成「唯一计划源」约定，但该约定不在任何正规声明面。

## What Changes

- `agents-defaults.yaml` `layout:` 段增 `local_private` 条目（兜底默认，项目可经声明面覆盖或声明「无此面」）：
  - 树形按 myllm-example 实测：`.local/learning-plan.md` + `notes/` + `cards/` + `cache/`（草案里的 `learning/` 子目录实测不存在，不写入）；
  - 规则：唯一计划源 = `.local/learning-plan.md`，每项目至多一份，[禁止] 新建独立计划文件（含入库路径变体）；新专题只以模块追加进计划末尾；找不到即无计划，不强制。
- **Q2 注入方式裁决**：只加 defaults 条目 + 路由指向（低代价档）；不配套「入库路径出现独立学习计划文件」检测项（中代价档，可另案登记）。理由：检测项需要新增 checker 与白名单，且「独立计划文件」的判定依赖命名约定，误报成本高于本缺口。
- 不改各项目现有 `.local/` 内容，不强制建计划，不动根 `AGENTS.md` 路由表（§六.1）。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；取值面补条目，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，无系统可观测行为变化；只是把既有私有约定纳入默认值面。）

## Impact

- `norms/agents-defaults.yaml` `layout.local_private`。
- 项目侧：未声明时兜底生效；已声明项目可覆盖或声明无此面。无代码 / skill 改动。

## 触碰路径

```text
norms/agents-defaults.yaml
```
