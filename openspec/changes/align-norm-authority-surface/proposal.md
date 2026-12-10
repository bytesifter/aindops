# Proposal

## Why

三处「同一规则两处维护」使规范面的单一权威失效（F-193 / F-195 / F-196）：

1. **内容面闭集互指成环**：`AGENTS-docs.md` §1.8 说「取值闭集见 closeout §三，本节不维护第二份列表」，`closeout-orchestration.md` §三 又说「判据指针见 AGENTS-docs §1.8」——读者无法判定谁是权威；host 内部结构树在 `AGENTS-docs.md` §1.8 与 `agents-defaults.yaml` 的 `layout.dev_notes.host` 双写，改一处必漏另一处。
2. **轻量通道三处声明**：白名单 / 阈值在 `AGENTS-workbench.md` §一 写死取值，`agents-defaults.yaml` 的 `admission.lightweight` 又有一份，`AGENTS-project.md` §5.3 却说「在那里维护」；同节 `:12` 把纯措辞修订列为禁开 change，`:13` 又规定超阈值必须开 change，同一改动两条互斥。
3. **trigger 归属**：`agents-defaults.yaml` 的 `triggers:` 与根 `AGENTS.md` §六.1「触发条件仅 §二 维护」存在字面张力；`AGENTS-norm-authoring.md` §四 又重复 §六.2 的「最后更新 / 版本」必填句，越 §六.7 复述边界。

## What Changes

- `closeout-orchestration.md` §三：明确**本表是 `**内容面**` 取值闭集与审计路由的唯一权威**；AGENTS-docs §1.8 只声明「要写」与调用时机，不再回指本表取值。
- `AGENTS-docs.md` §1.8：host 内部结构四类落点改为指针——单一权威 = `agents-defaults.yaml` 的 `layout.dev_notes.host`；本节只留「每次动作一个子目录」的豁免句。
- `AGENTS-workbench.md` §一：白名单 / 阈值 / 排除面取值全部改引 `admission.lightweight`，本节不复述数值；负向面补「不论规模均免 change」，与规模阈值解除互斥（阈值只作用于其余改动）。
- `AGENTS-project.md` §5.3：轻量通道指针改指「流程口径 workbench §一 + 取值 defaults admission 段」。
- `agents-defaults.yaml` `triggers:` 段补注记：本段是根 `AGENTS.md` §二 加载条件的**机械投影**，不构成第二权威（§2.3 已声明「本表仍是唯一权威」，不改正文）。
- `AGENTS-norm-authoring.md` §四：删与 §六.2 重复的必填句，改为指针 + 本节只补「文件尾细则」。
- 核心层快照再生（`closeout-orchestration.md`）+ `.dsh` 镜像同步。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；规范文本单一权威修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上。）

## Impact

- `norms/core/closeout-orchestration.md`、`norms/core/AGENTS-docs.md`、`norms/flow/AGENTS-workbench.md`、`norms/core/AGENTS-project.md`、`norms/core/AGENTS-norm-authoring.md`、`norms/agents-defaults.yaml`。
- `skills/_shared/references/closeout-orchestration.md`（生成快照）、`.dsh/` 镜像。
- 行为不变：`check_lightweight_channel.py` 的取值来源仍是 `admission.lightweight`，无代码改动。

## 触碰路径

```text
norms/core/closeout-orchestration.md
norms/core/AGENTS-docs.md
norms/flow/AGENTS-workbench.md
norms/core/AGENTS-project.md
norms/core/AGENTS-norm-authoring.md
norms/agents-defaults.yaml
skills/_shared/references/closeout-orchestration.md
```
