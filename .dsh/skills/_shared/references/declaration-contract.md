<!-- andops:snapshot from norms/core/declaration-contract.md @ 09ed192744cf -->
﻿# 声明契约（Declaration Contract）
> 类型：**契约**

本文件是 AINDops 2.x **声明面的跨 skill 契约**：定义声明面有哪些、谁拥有、优先级与缺省语义。规则正文归 `./norms/flow/AGENTS-deploy.md` §九 / §十；装配动作归 `./docs/architecture/deployment.md` §3 / §4；本文件只做跨 skill 的声明契约。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、声明面清单

| 面 | 文件 / 目录 | 归属 | 消费者 |
|---|---|---|---|
| 项目声明 | `<声明面根>/aindops.yaml` | 项目 | 全部 skill / 入口 |
| 机器指针 | `<声明面根>/machines/active` | 项目 / 机器 | 全部 skill / 入口 |
| 机器事实 | `<声明面根>/machines/<machine>.env` | 机器 | machine-manage / 入口 |
| 项目身份 | `deploy/project.yaml` | 项目 | 入口 |
| 环境声明 | `deploy/envs/<env>.env` | 项目 | 入口 |
| 执行环境 | `<声明面根>/exec-env.local.env` | 执行机 / per-person | 需要 POSIX shell 的 skill |
| 部署清单 | `<声明面根>/.aindops-manifest.json` | CLI | `aind update` |
| 安装登记 | `~/.aindops/installs.json` | 用户级 | `aind update --all` |

## 二、优先级

```text
本次输入 > 项目 / 机器声明 > skill 默认
```

- 声明面是**唯一事实源**；skill [禁止] 自行拼路径、[禁止] 读其他项目仓。
- 缺项 = **未声明**，[禁止] 按存在性推断；未声明按「未声明」处置（见 `./norms/flow/AGENTS-deploy.md` §七）。
- 机器与环境是两个输入；不要求同名或同数。

## 三、单一归属

- 每个键只在一个声明面维护；[禁止] 同名键两处声明。
- 机器事实只落 `machines/<machine>.env`；项目身份只落 `deploy/project.yaml`；环境相关只落 `deploy/envs/<env>.env`。
- 跨面一致性由 `check_declaration_keys.py` 校验；本契约不复述 schema。

## 四、校验

| 检查 | 权威 |
|---|---|
| 声明键 / 跨面一致 | `./skills/_shared/tests/check_declaration_keys.py` |
| 声明面根 / 分裂 | `./declaration_root.py` / `./declaration_root.sh` |
| 入口就绪读面 | `check --json`（`AGENTS-deploy.md` §三） |

## 五、边界

- 本契约不定义部署拓扑；拓扑归 `./docs/architecture/deployment.md`。
- 本契约不定义 skill 参数；参数默认来源归各 skill 的入参段。
- 本契约不承载业务规范；规范归属归 `./norm-ownership-contract.md`。

**最后更新**：2026-12-10
**版本**：2.1
**相关文件**：`./norms/flow/AGENTS-deploy.md` §九 / §十、`./docs/architecture/deployment.md` §3 / §4、`./declaration_root.py`、`./skills/_shared/tests/check_declaration_keys.py`
