# 声明契约

## 1. 定位与读者

- **本文**：声明契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/declaration-contract.md`](../../../skills/_shared/references/declaration-contract.md)。
- **读者**：项目接入者、skill 作者、入口维护者。
- **不覆盖**：部署域规则正文（归 `norms/flow/AGENTS-deploy.md` §九 / §十）；装配动作（归 `system-model.md` §6）。

## 2. 声明面

| 面 | 文件 / 目录 | 归属 |
|---|---|---|
| 项目声明 | `<声明面根>/andops.yaml` | 项目 |
| 机器指针 | `<声明面根>/machines/active` | 项目 / 机器 |
| 机器事实 | `<声明面根>/machines/<machine>.env` | 机器 |
| 项目身份 | `deploy/project.yaml` | 项目 |
| 环境声明 | `deploy/envs/<env>.env` | 项目 |
| 执行环境 | `<声明面根>/exec-env.local.env` | 执行机 / per-person |
| 部署清单 | `<声明面根>/.andops-manifest.json` | CLI |

## 3. 优先级与缺省

```text
本次输入 > 项目 / 机器声明 > skill 默认
```

缺项 = 未声明，[禁止] 按存在性推断。

## 4. mode 的环声明

- 每个 mode 在 `SKILL.md` 的 `**模式**` 表中声明 `环`：定义 / 实现 / 环境 / 发布 / 运营 / 全环。
- `环` 表示 mode 主要服务的活动环，不是 mode 类型；判定与放行仍按权限档位。
- 一个 skill 可服务多个环；一个 mode 只声明一个主环，跨环服务在 description / 正文说明。
- 环声明是目标字段；当前 `SKILL.md` 尚未逐条补齐时，docs 只做投影，不声称已落地。

## 5. 边界

- 不定义部署拓扑；归 `deployment.md`。
- 不定义 skill 参数；归各 `SKILL.md` 入参段。
- 不承载业务规范；归规范归属契约。
- 环声明不替代 `system-model.md` 的五环权威。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[README.md](README.md)（契约族导航）、[../../architecture/deployment.md](../../architecture/deployment.md)（部署拓扑）
