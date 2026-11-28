# 迭代：rebind-machine-115-entry-address（2026.11.28）

115 外部入口地址迁到 `10.126.126.1` 的最小切批：只翻机器声明 `HOST`，服务地址（`REGISTRY` / `BUILD_HOST`）与 k8s 身份留旧地址；机器侧一次 `ensure-addressing` 翻转寻址清单与泛解析；补「同一载体、地址可不同」的规范读法与 C2 机械守卫。对仓（myagent）的 Ingress 切换不在本迭代范围。

- 承载 1 条 change（见页脚清单）：18 任务全绿后收口。
- 证据寻址默认落本目录 `test-reports/`（由准出阶段产出）。
- 内容面取 `mixed`：机器声明（配置）+ `norms/flow/readiness-standards.md`（规范）+ `skills/_shared/tests/env-ready-read-face.test.sh`（测试）。

**批次**：2026.11.28
**分支**：feature/rebind-machine-115-entry-address
**change 清单**：rebind-machine-115-entry-address
**内容面**：mixed

**最后更新**：2026-11-28
**版本**：0.1
