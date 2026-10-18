# 测试计划 —— align-prepare-configure-contract

> 对象：机器域 `prepare-*` 的**失败语义**（fail-open → **fail-closed**）、`prepare-monitor` 的"已具备"豁免判据、`configure-monitor` 的**稳定性校验前置 + 先取后拆**（先解），以及 `machine-standards.md` §4.8「prepare↔configure 契约」不变量与防回归守卫。
> 目标机：`101`（Ubuntu 26.04 / k8s v1.37.0）。编排机：Windows（POSIX shell = Git for Windows bash）。
> 目的：让既有的**缓存契约**（prepare 保证制品缓存就绪；configure 硬依赖缓存）在**实现上成立**——准备失败即令能力单元 FAIL、由「单步失败即停」阻断其后的 configure，使幂等不再从「收敛到基线」退化为「**能力倒退**」。

## 分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| 单元 | **契约守卫**：准备段 `am_dl` 失败不得被吞（[必须] die）/ 清单缺条目即 die / `prepare-monitor` 具备「已具备」豁免 / configure 段**稳定性校验行序先于破坏性动作** + **负向**（注入"吞失败"、"校验后置"须被拒）；既有守卫（地板 / 不变量 / DAG / 镜像名 / 四闭合）无回归；全量脚本语法；契约与规范一致性 | `tests/prepare-configure-contract.test.sh`、既有 `tests/*.test.sh`、`bash -n`（全量）、`openspec validate`、`skills/_shared/tests/check_norms.py` |
| 系统内 | **受控故障注入**（不触碰仓内声明面、不真删缓存）：以**夹具机器配置**（`--repo` 指向夹具，`CACHE_DIR` 指向不可创建路径）跑 `provision`，断言准备段 **FAIL 即停**、其后能力 **0 次执行**、机器状态**与运行前一致**（集群未重置 / 监控状态不变） | 夹具 + `provision --repo <夹具>` |
| 端到端 | 制品可得时跑通 `provision` → `ensure-monitor` PASS、监控三件套 `active`；二次执行**收敛且不重下**（`已缓存，跳过下载`）、监控保持 `active` | 对 `101` 实跑 `provision` |

## 判定

各层失败=0，且：① 系统内故障注入下**无任何能力越过失败点**（尤其无 `ensure-k8s` / `ensure-monitor`）；② 端到端 `ensure-monitor` PASS 且监控三件套 `active`；③ 二次执行的准备段报「已缓存，跳过下载」而不再重下。方为通过。
报告落 `dev-notes/test-reports/align-prepare-configure-contract/{unit,integration,e2e}-report.md`。

> 边界（本 change 非目标）：`provision` 的**集群重置**语义（`configure-k8s` 的 `mt_reset_k8s`）属另一主题（护栏一致性），不在本计划判定内；本计划的端到端判定**只看与本次主题同域的监控面**，不以集群对象为准。
> 环境事实：`101` 的监控在本次迭代开始时已因历史事故处于 `inactive`；端到端以「收敛为 `active`」为判定，而非以「保持原状」为判定。

**最后更新**：2026-10-17 ｜ **版本**：1.0
