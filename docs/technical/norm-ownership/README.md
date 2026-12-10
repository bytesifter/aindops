# 规范归属

## 1. 定位与读者

- **本文**：四层规范归属与送达的技术方案投影；权威契约见 [`../../../norms/core/norm-ownership-contract.md`](../../../norms/core/norm-ownership-contract.md)，层成员见 [`../../../AGENTS.md`](../../../AGENTS.md) §二。
- **读者**：规范作者、CLI 维护者、项目接入者。
- **不覆盖**：规范正文见 `norms/`；CLI 命令见 `cli/README.md`。

## 决策摘要

- **四层是四个域，不是排序层级**：同层同主题两份正文判配置错误，[禁止] 按层排序做冲突裁决 —— 按层排序会把「归属」误当「优先级」，掩盖真正的冲突；被否替代：core > flow > team > project 的优先链（§3）。
- **单源远引、不复制**：core / flow / team 经项目根指针送达，[禁止] 复制进项目 —— 复制必然漂移，且使「哪份是权威」不可判；被否替代：随 `aind init` 复制全套正文（§4、§5）。
- **两基址 + 层标签**：skill 指针 [必须] 标 `[core]` / `[team]` / `[project]` —— 同一句引用在仓根与项目目录两种基址下解析结果不同；被否替代：单一基址隐含推断（§3）。
- **成员清单不复述**：层成员只在根 `AGENTS.md` §二 维护 —— 第二份清单即第二权威；被否替代：本页维护成员表（§2）。

上游锚：`../../architecture/system-model.md` §2「坐标系」（规范归属即分布式坐标系的一维）；四层由 1.2 的 business / defaults 演化见 `../../architecture/compatibility.md` §7「版本策略」（规范层模型 3.x 迁移）。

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

**最后更新**：2026-12-10
**版本**：1.3.0
**相关文件**：[../../reference/contracts/norm-ownership.md](../../reference/contracts/norm-ownership.md)、[../../../cli/README.md](../../../cli/README.md)
