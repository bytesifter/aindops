# 机器配置声明面（`.opencode/machines/`）

本目录是**机器域**（`and-machine` skill）的**机器声明面**：每台被本仓治理的机器一个 `<machine>.env`。

> 归属：机器域能力仅 andops 安装 / 使用；本声明面是**标准声明面**（`and init` 创建 / `and update` backfill，见 `.andops-manifest.json`）。

## 约定

- **机器名**由 `.opencode/andops.yaml` 的 `active` 指定；skill 读 `machines/<active>.env`。
- `<machine>.env`：**非密**机器参数（shell-sourceable `KEY=VALUE`），**入库**。
- `<machine>.secrets.env.age`：机器级**密钥**（age 加密），**入库**；部署时于**目标机**解密。密钥 [禁止] 以明文入库。
- `<machine>.local.env`：per-person 覆盖（如 `NS_PREFIX`），**gitignored**，不入库。

## 键（机器层面 · 非密）

`CARRIER` / `HOST` / `SSH_USER` / `REGISTRY` / `REGISTRY_REPO` / `K8S_VERSION` / `HELM_VERSION` / `BUILD_HOST` / `PROXY_ENABLE` / `PROXY` / `DNS_SERVERS` / `MONITOR` / `CACHE_DIR` / `REGISTRY_DATA_DIR`

> **出网（DNS / 代理）**：`DNS_SERVERS`（非密，默认 `223.5.5.5 114.114.114.114`，空格分隔多值）声明机器可达的 DNS 解析器；`PROXY_ENABLE` / `PROXY` 声明是否经代理出网。二者是**机器出网事实**（判据"换机器即变"），其**应用**（DNS 持久化自愈、出网代理注入）归 andops `and-machine`，本声明面只声明。

> **项目特有项不属本声明面**：目标机仓库目录（`REPO_DIR_ON_TARGET`）、业务 / seed 配置等留在项目自身配置（`deploy/envs/`）。
> 同一台机器可在多个项目各填一份（按用途）——各项目内部闭环、互不依赖。

## 现有机器

| 机器 | 文件 | 用途 |
|------|------|------|
| `101` | `101.env` | 共享测试机（机器层面 + 未来本仓自测） |

## 密钥

本目录当前**无** `<machine>.secrets.env.age`：`101` 的机器层面参数**不含密钥**（ssh 走密钥认证，非密码）。
未来若出现机器级密钥，用 `age -r <recipient> -o <machine>.secrets.env.age` 生成并入库。
