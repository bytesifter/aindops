# 规范归属契约

## 1. 定位与读者

- **本文**：规范归属契约的**文档投影**；权威正文在 [`../../../norms/core/norm-ownership-contract.md`](../../../norms/core/norm-ownership-contract.md)，层成员与偏离权权威在 [`../../../AGENTS.md`](../../../AGENTS.md) §二。
- **读者**：项目接入者、规范作者、CLI 维护者。
- **不覆盖**：规范正文归各 `norms/` 文件；分发命令细节归 `cli/README.md`。

## 2. 四层

| 层 | 主体 | 偏离权 | 基址 |
|---|---|---|---|
| core | AINDops（原则 / 契约 / 安全） | 无 | AINDops 仓 `norms/core/`（单源指针 + 契约快照） |
| flow | AINDops（内置流程） | 可调整与扩充（机制另立） | AINDops 仓 `norms/flow/` + skill 随包标准 |
| team | 团队（团队约定） | 团队整份改；项目可声明特例 | AINDops 仓 `norms/team/`（单源指针） |
| project | 项目（项目特例） | 项目自定 | `<项目>/norms/project/` |

- 层定义与成员只在根 `AGENTS.md` §二 维护；本表不复述成员清单。
- 已退役的层名：`business`（旧团队层）、`默认值层`（现为团队层的送达机制与取值面）。

## 3. 基址与送达

```text
core / flow / team：AINDops 仓 → 项目根 AGENTS.md 单源指针（[禁止] 复制进项目）
project：项目内 norms/project/（aind update 不写）
取值：norms/agents-defaults.yaml + 项目声明面覆盖
快照：core 契约在 skills/_shared/references/ 为生成物（[禁止] 手改）
```

## 4. 偏离与冲突

- 层是四个域，互不重叠，[禁止] 按层排序做冲突裁决：同层同主题两份正文 = 配置错误（检查器报红）；项目特例与团队约定冲突以特例为准，但 [必须] 在 `norms/project/` 显式声明；用户明确指令最高。
- 团队约定 [禁止] 重定义 core 主题。

## 5. 组合根

项目根 `AGENTS.md` = core / flow / team 指针 + `norms/project/` 指针 + 声明面（config context / aindops.yaml / machines / deploy/project.yaml）。旧版纯指针与旧副本布局视为 3.x BREAKING，由 `aind update` 迁移。

## 6. 边界

- 本契约不定义规范正文；正文归 `norms/`。
- 本契约不定义层成员；成员归根 `AGENTS.md` §二。
- 本契约不定义 skill 行为；行为归 `skills/`。

**最后更新**：2026-11-30
**版本**：1.3.0
**相关文件**：[README.md](README.md)（契约族导航）、[../../architecture/system-model.md](../../architecture/system-model.md)（系统模型）、[../../../AGENTS.md](../../../AGENTS.md) §二
