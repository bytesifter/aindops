# 规范归属

## 1. 定位与读者

- **本文**：四层规范归属与送达的技术方案投影；权威契约见 [`../../../norms/core/norm-ownership-contract.md`](../../../norms/core/norm-ownership-contract.md)，层成员见 [`../../../AGENTS.md`](../../../AGENTS.md) §二。
- **读者**：规范作者、CLI 维护者、项目接入者。
- **不覆盖**：规范正文见 `norms/`；CLI 命令见 `cli/README.md`。

## 2. 四层

| 层 | 谁拥有 | 偏离权 | 送达 |
|---|---|---|---|
| core | AINDops | 无 | 单源指针 + 契约快照 |
| flow | AINDops | 可调整与扩充（机制另立） | 单源指针 + skill 随包标准 |
| team | 团队 | 团队整份改、项目可声明特例 | 单源指针（不复制） |
| project | 项目 | 项目自定 | 项目内 `norms/project/` |

成员清单不复述（§六.1：只在根 `AGENTS.md` §二 维护）。

## 3. 基址与偏离

- 两基址：**AINDops 仓**（core / flow / team）、**项目目录**（project）；skill 指针 [必须] 标 `[core]` / `[team]` / `[project]`。
- 层是四个域，[禁止] 按层排序做冲突裁决；同层同主题两份正文判配置错误，项目特例 [必须] 显式声明。

## 4. 分发

- `aind init`：生成 core / flow / team 指针 + `norms/project/` 脚手架 + 声明模板。
- `aind update`：刷新指针；把旧 `norms/business/`、`norms/defaults/` 副本一次性迁移（未改动删除、已改动移入 `norms/project/`、判不了保留记因）。
- `--force-norms` 已退役（空操作）；`.andops-norms.json` 基线退役。

## 5. 边界

- 团队约定 [禁止] 重定义 core 主题；[禁止] 把 core / flow / team 复制进项目（会漂移）。
- 项目根 `AGENTS.md` 是组合根（core / flow / team 指针 + project 指针 + 声明面）。

**最后更新**：2026-11-26
**版本**：2.0.0
**相关文件**：[../../reference/contracts/norm-ownership.md](../../reference/contracts/norm-ownership.md)、[../../../cli/README.md](../../../cli/README.md)
