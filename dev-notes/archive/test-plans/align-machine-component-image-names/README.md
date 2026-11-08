# 测试计划 —— align-machine-component-image-names

> 对象：`skills/and-machine/scripts/provision/configure-k8s.sh` 组件清单**镜像改名**（域级替换）+ `capabilities.tsv`（`ensure-monitor` 顺序）+ 防回归守卫。
> 目标机：`101`（Ubuntu 26.04 / k8s v1.37.0）。编排机：Windows。
> 目的：把组件清单引用名拉回既有声明（本地名 = `<REGISTRY>/<规范路径>`），使 101 在**不依赖临时别名**下收敛。

## 分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| 单元 | 改名规则静态合规 + `改写(src)==<R>/<seed 名>` 映射 + 负向；脚本语法；契约 | `tests/image-name-align.test.sh`、`bash -n`、`openspec validate` |
| 系统内 | registry 别名清理与一致性（catalog 无裸名） | 对 `101` 只读/受控 |
| 端到端 | 供给重跑 → 集群健康（无 ImagePullBackOff；KSM/calico/ingress/local-path Running）；镜像引用名正确 | 对 `101` 实跑 `provision` |

## 判定

各层失败=0 且 e2e 集群 pod 全 Running、工作负载引用名为 `<REGISTRY>/<规范路径>` 方为通过。
报告落 `dev-notes/test-reports/align-machine-component-image-names/{unit,integration,e2e}-report.md`。

**最后更新**：2026-10-16 ｜ **版本**：1.0
