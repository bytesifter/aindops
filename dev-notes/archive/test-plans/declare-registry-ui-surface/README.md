# 测试计划 —— declare-registry-ui-surface

> 对象：机器域**人面向浏览器表面**（本地 registry UI）的转正——`configure-registry-ui.sh`（**同源代理**构造 + 条件播报）、`prepare-runtime.sh`（UI 镜像本地化 + pin）、`capabilities.tsv`（新能力单元 `ensure-registry-ui`）、`check.sh`（`registry-ui` 功能性判定）、`baseline.env`（镜像清单收录）、`machine-standards.md` §三/§四.7（声明面 + 四闭合不变量）、防回归守卫。
> 目标机：`101`（Ubuntu 26.04 / k8s v1.37.0 / 本地 registry `192.168.56.101:5000`）。编排机：Windows（POSIX shell = Git for Windows bash）。
> 目的：把「被供给、被播报却不在声明面亦无判定项」的**未声明表面**收敛为**四闭合**（声明 / 构造 / 判定 / 播报），从**构造**上消除跨源缺陷类（而非补 CORS 头），并使其镜像**可复现**（pin + 本地化）。

## 分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| 单元 | **四闭合守卫**：声明面（provision 传递 + 机器 env）/ 构造（同源代理、禁直连）/ 能力单元（`ensure-registry-ui`,`pre=ensure-runtime`）/ 判定项（功能性、回环取目录）/ 播报（同一端口常量 + 条件式）/ 镜像清单（收录且非 `:latest`）+ **负向**（注入跨源、删判定项须被拒）；DAG 含新单元且序正确；组件镜像名一致性；全部脚本语法；spec/norm 一致性 | `tests/registry-ui-surface.test.sh`、`tests/provision-dag.test.sh`、`tests/image-name-align.test.sh`、`bash -n`（全量）、`openspec validate`、`skills/_shared/tests/check_norms.py` |
| 系统内 | UI 镜像**本地化**（`<REGISTRY>/joxit/docker-registry-ui:2.6.0` 入本地库，运行期零公网拉取）；容器以**同源代理**配置（UI 自身代理 `/v2/`，`index.html` 指向 UI 自身源） | 对 `101` 只读/受控 |
| 端到端 | `101` 重跑供给（全能力 PASS；**二次执行幂等**）→ `check` 的 `registry-ui` 为 **PASS** → **同源取目录**成功（`curl 127.0.0.1:5001/v2/_catalog` 返回仓库列表）；**开关**：`REGISTRY_UI=off` 时该面 no-op、不建容器、不播报、判定记 SKIP + 原因 | 对 `101` 实跑 `provision` / `check` |

## 判定

各层失败=0，且端到端满足：`registry-ui` 判定 PASS、浏览器同源面可读目录、开关 off 时无残留与无播报，方为通过。
报告落 `dev-notes/test-reports/declare-registry-ui-surface/{unit,integration,e2e}-report.md`。

> 边界（本 change 非目标）：**对端可达性**类（客户端防火墙 / 绑定面）不在覆盖内——本次只根除**正确性**类（跨源契约）；该类在监控面同样未建模，属另一主题。

**最后更新**：2026-10-17 ｜ **版本**：1.0
