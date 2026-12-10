<!-- andops:snapshot from norms/core/verification-pipeline.md @ 4610d9d606f7 -->
﻿# 验证执行流水线契约（收口 / 准入共享）
> 类型：**契约**

本文件是 AINDops 收口与准入 skill 的**验证执行顺序约束**唯一权威：`aind-feature-qualify` 与 `aind-feature-admit` 以指针引用本文件。本文件只定义**步骤身份、偏序、前置闭包、失败即停与证据产出点**，并划清门 / 可选钩子与步骤身份的边界；层定义、义务范围、证据形状、入口动词 / 退出码、就绪三态（`./norms/flow/AGENTS-deploy.md` §七）、安全红线全部由下列权威持有，**本文件不复述**：

| 语义 | 权威 |
|------|------|
| 层定义、义务、证据形状、状态语义 | `./norms/core/AGENTS-test.md` §1.1 / §1.2。证据与执行见 `./norms/flow/AGENTS-test-flow.md` §1.2 / §2.3 |
| 入口动词、退出码、`--app`、`test --layer` | `./norms/flow/AGENTS-deploy.md` §三 |
| 就绪三态 | `./norms/flow/AGENTS-deploy.md` §七 |
| 不可逆动作 / 目标机写权 | `./safety-redlines.md` |

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。
> 本文件是**约束**，不是脚本：不要求每轮跑满全部步骤；档位（profile）由各 skill 映射为步骤子集，子集必须对本契约的前置关系封闭。

## 一、步骤与偏序

步骤身份固定为五个：

| 步 | 身份 | 说明 |
|----|------|------|
| `unit` | 单元测试 | 目标机 ns 内 Job、先于 build；经入口 `test --layer unit`（执行载体随项目 topology） |
| `build` | 构建生产镜像 | 目标机构建；经入口 `build` |
| `up` | 部署 / 升级 | 目标机入口 `up` |
| `systest` | 系统内测试 | 目标环境、构建产物上；经入口 `test --layer systest` |
| `e2e` | 端到端测试 | 目标环境；经入口 `test --layer e2e` |

[必须] 偏序为 `unit < build < up < systest < e2e`：任一后续步执行前，其全部前置步必须已满足（见 §二）。`unit` 经入口在目标机执行（先于构建；目标机 / runner 未就绪 → 记 `not_executed`，见 §五 G0）；`build` / `up` 是环境步。

[必须] 三个测试步（`unit` / `systest` / `e2e`）一律经入口 `test --layer` 执行；[禁止] 在 skill 内自跑任何层的测试（动词、退出码与 `--app` 见 `./norms/flow/AGENTS-deploy.md` §三）。

## 二、前置闭包

[必须] 选中步骤集合 `S` 必须对偏序**前缀封闭**：若 `x ∈ S`，则 `x` 的全部前置也在 `S` 中，或被声明为 `not_applicable`（含理由）。

[必须] 前置步的「满足」只有三种：

1. 本轮已执行且 `status=pass`；
2. 有**有效既有证据**：`status=pass` 且 `code_fingerprint` 与当前待验证代码一致（指纹语义与失效规则见 `./norms/flow/AGENTS-test-flow.md` §1.2）；
3. 该步被声明为 `not_applicable`（含理由；适用于该层对本次变更确实无对象）。

[禁止] 以 `fail` / `not_executed` / 缺省证据作为前置满足；[禁止] 用「之前跑过」替代指纹一致。

## 三、失败即停

[必须] 任一选中步骤 `status=fail` → 立即停止：后续选中步骤不执行，证据记 `not_executed` 并写原因；[禁止] 继续 `build` / `up` / 环境层测试。

[必须] `unit` 失败时 [禁止] 构建任何生产镜像；`build` 失败时 [禁止] `up`；`up` 未就绪 / 失败时环境层证据记 `not_executed`，按 `./norms/flow/AGENTS-deploy.md` §七 处置。

[必须] 「可记账的失败」不改变本停止点：停止点是**顺序约束**，不是「整个收口失败」；报告与已产出证据仍须落盘（产物必达见 `./base-definition.md` §二）。

## 四、证据产出点

[必须] 证据只由 `unit` / `systest` / `e2e` 三个测试步产出；每步按 `./norms/flow/AGENTS-test-flow.md` §1.2 产出机器读面 + 人读面，落点与字段以该节为准。

- `unit`：按 `./norms/core/AGENTS-test.md` §1.1 的被测单位口径（声明面 `test_units`）产出；执行环境按声明面 `test_units` 的 `carrier`（执行载体）声明装配（`./norms/flow/AGENTS-deploy.md` §10.1），证据携带该 `carrier`；收集方（入口侧）派生。
- `systest`：按同一被测单位口径产出；构建产物上产出，执行环境同按声明面 `carrier`（执行载体）装配并随证据携带。
- `e2e`：按 `./norms/core/AGENTS-test.md` §1.1 的项目口径产出；目标环境产出（无 `carrier` 声明，即无执行载体，证据不携带该字段）。

[禁止] 把 `build` / `up` / 入口 `smoke` 的输出当作测试证据（`smoke` 的定位见 `./norms/flow/AGENTS-deploy.md` §三）。[禁止] 手写证据；收集方判定规则见 `./norms/flow/AGENTS-test-flow.md` §1.2。

## 五、门与可选钩子

- **就绪门（G0）**：`unit` / `up` / `systest` / `e2e` 前 [必须] 探目标机与 runner 就绪（经入口就绪读面 `check --json`；目标机不可达 → 该步记 `not_executed` 并写原因，[禁止] 回退执行机本地执行——执行机薄基线见 `./norms/flow/AGENTS-deploy.md` §六.2）；三态处置见 `./norms/flow/AGENTS-deploy.md` §七。G0 是门，不是步骤，不改变 §一 的偏序。
- **预热钩子**：`warm` 是 `build` 前的可选钩子，不计入步骤身份；入口暴露时的驱动义务与归属见 `./norms/flow/AGENTS-deploy.md` §二 与各 skill 标准，未暴露记「不适用」，[禁止] 臆断方式。
- **档位**：`delivery` / `unit-only` / `layers` 等档位名由各 skill 持有；本契约只认五个步骤身份，不认档位名。档位到步骤状态的映射见 `./skills/aind-feature-qualify/references/verify-standards.md` 与 `./skills/aind-feature-admit/references/integration-standards.md`。

**最后更新**：2026-12-10
**版本**：1.5
**相关文件**：`./base-definition.md`（运行时基础定义）、`./safety-redlines.md`（安全地板）、`./skills/aind-feature-qualify/references/verify-standards.md`、`./skills/aind-feature-admit/references/integration-standards.md`
