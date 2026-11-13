# 声明契约

## 1. 定位与读者

- **本文**：声明契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/declaration-contract.md`](../../../skills/_shared/references/declaration-contract.md)。
- **读者**：项目接入者、skill 作者、入口维护者。
- **不覆盖**：部署域规则正文（归 `norms/AGENTS-deploy.md` §九 / §十）；装配动作（归 `system-model.md` §6）。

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

## 4. 边界

- 不定义部署拓扑；归 `deployment.md`。
- 不定义 skill 参数；归各 `SKILL.md` 入参段。
- 不承载业务规范；归规范归属契约。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[README.md](README.md)（契约族导航）、[../deployment.md](../deployment.md)（部署拓扑）
