# 需求总览：目标机工作面落点与寻址

> **change**：`define-machine-addressing-and-transient-workspace`
> **状态**：实施中（产物见 `openspec/changes/define-machine-addressing-and-transient-workspace/`）
> **规则正文**：`norms/AGENTS-deploy.md`（不在此复述）；行为正文：各 skill 的 `references/`

## 一、需求清单

| 需求 | 内容 | 判据摘要 | 优先级 |
|------|------|----------|--------|
| R1 工作面落点 | 一次性工作产物（验证日志 / 脚本 / 临时 env）有固定落点、用后即清 | `AGENTS-deploy.md` §五 含一次性域与其生命周期；`and-feature-qualify/references/verify-standards.md` §五 含「先归档、后清理」 | P0 |
| R2 `ns` 归一 | `ns` 归一为合法 DNS-1123 名（保留 `feature-` 段；超长补哈希，[禁止] 硬裁尾部） | `check_ns_normalization.py` exit 0（真实分支名 + 超长样例） | P0 |
| R3 外部入口 host | `host = <ns>.<基域名>`（单层）；基域名归**机器面**、由消费方传入 | `AGENTS-deploy.md` §四.1；机器面键 `BASE_DOMAIN`（缺声明即不就绪） | P0 |
| R4 泛解析供给 | `*.<基域名>` → 本机地址，由机器供给承担 | `addressing.test.sh` exit 0；机器就绪读面可判「泛解析可用 / 基域名缺失」 | P0 |
| R5 读面 | 入口 `check --json` 暴露 host | `AGENTS-deploy.md` §三 条款 | P1 |
| R6 看管兜底 | 声明落点之外的副本 / 产物入只读清单并标「落点违规」 | `and-env-tidy/references/governance-standards.md` §四 条款 | P1 |

## 二、外仓承接项（不在本仓实现）

> 以下属**其他仓库**的实现范围，供其自身 change 承接；本仓只定义规则与机器侧供给，**无跨仓硬门控**。

### 2.1 `myagent`（`D:\code\myagent`）

| # | 改动点 | 判据 |
|---|--------|------|
| 1 | 入口 host 后缀由项目名后缀（`myagent.lo`，实测 NXDOMAIN）改为**机器面基域名**，并支持运行时参数覆盖 | 入口派生 host = `<ns>.<基域名>`；不再出现项目名重复段（如 `myagent-x.myagent.lo`） |
| 2 | 就绪读面 `check --json` 暴露派生出的 host | 读面含 host 字段 |
| 3 | 验证用工作副本复用分支工作树（不另建副本）；一次性产物落 `~/.andops/tmp/<project>/` | 目标机上无 home 根游离物 |

### 2.2 `mynewapi`（`D:\code\mynewapi`）

| # | 改动点 | 判据 |
|---|--------|------|
| 1 | `ns` 补归一（当前 `NS="${PROJECT_NS}-${b}"` 直接拼接，分支含 `/` 即失败） | 分支 `feature/x` → ns `mynewapi-feature-x`（合法 DNS-1123、≤63） |
| 2 | `INGRESS_DOMAIN` 由项目声明面（`deploy/envs/*.env`，现值为机器 IP）迁至**机器面**，入口支持运行时覆盖 | 项目 env 不再含机器作用域值；host 仍可派生 |
| 3 | `check --json` 补 host 暴露 | 读面含 host 字段 |
| 4 | 目标机上现有 `/root/probe-mynewapi`（游离克隆）改为分支工作树或删除 | 声明落点外无该克隆；`mynewapi-master` 环境可被看管看见 |

## 三、判据与校验

- 规范 / 声明 / 副本：`check_norms.py`、`check_declaration_keys.py`、`check_skill_copy_sync.py`
- 归一规则：`check_ns_normalization.py`（真实分支名 × 2 前缀；超长补哈希不得撞名）
- 机器域泛解析：`skills/and-machine-manage/tests/addressing.test.sh`（缺声明不回落 / 就绪判定 / 幂等）
- change 自洽：`openspec validate define-machine-addressing-and-transient-workspace`

## 四、关联

- 同域 in-progress：`align-machine-domain-value-flow`（机器面键集 + 两个转发点；本 change 的 `BASE_DOMAIN` 须落在其键集之上，**不硬门控**）
- 同域 in-progress：`align-machine-image-reclaim-guard`（floor 路径归属；一次性域编码须与其用例不重叠）
- 同形不同域：`align-deploy-config-attribution`（部署声明面归属）
