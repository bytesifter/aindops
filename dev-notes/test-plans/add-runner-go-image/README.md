# 测试计划：add-runner-go-image

> 迭代 `add-runner-go-image` 的测试计划（总览 + 决策摘要，IEEE 829 / ISO 29119 体例的团队增量）。
> 被测单位与层义务由声明面 `deploy/project.yaml` 的 `test_units` 承载（2 unit + 1 systest；e2e 项目一份），
> 本计划只做**层粒度表态**与通过标准（`norms/AGENTS-test.md` §1.2 / §1.3 / §三）。

## 分层表态（机器读）

```test-stances
layer_stances:
# R-1/R-2 的契约守卫与 norms 检查器在 unit 层（pytest 双目标）跑
- layer: unit
  stance: needed
# R-1/R-2 的 shell 套件（capability-selection / runner-images）在 systest 层跑，
# 且带机器声明面 env 注入（RUNNER_GO_* 三栈键）——本轮改动的真实宿主层
- layer: systest
  stance: needed
# runner 镜像由 ns 内 Job 消费，e2e 演练（空清单构建 / ns up / 三层 test / 入口契约测试）
# 是「镜像可用 + 装配正确」的端到端证据
- layer: e2e
  stance: needed
```

## 覆盖映射（R 项 → 层）

| 需求 | unit | systest | e2e | 静态检查 |
|------|------|---------|-----|----------|
| R-1 能力单元选择 | `_shared` pytest（契约守卫 `check_skill_contracts.py`） | `capability-selection.test.sh`（闭包 / risk 门 / `--only --plan`） | — | `shell-syntax`（bash -n） |
| R-2 runner-go 镜像 | —（无 python 侧断言） | `runner-images.test.sh`（三栈六键 / tsv 行 / 判定 tag 集合） | ns Job 实际拉取 runner 镜像执行 | `shell-syntax` |
| R-3 规范归属 | norms 检查器（`check_norms.py` 断言在 `_shared` 套件内） | — | — | — |
| R-4 用词统一 | 同上（I2 旧名扫描 0 命中断言） | — | — | — |

## 通过标准（先于实现，技术方案互锁）

- **unit**：`andops`、`cli` 两单位 junit 全绿（失败 / 错误 = 0；跳过须带理由）；`code_fingerprint` 与被测树一致。
- **systest**：pytest 全绿 **且** shell 套件逐条 `rc=0`（`suites.rc` 无非零行、套件数 > 0）；env 注入含 `RUNNER_GO_BASE` / `RUNNER_GO_IMAGE`（三栈装配的机器读前提）。
- **e2e**：整项目演练 rc=0（空清单构建幂等成功、ns `up`、三层 `test` 证据齐、宿主侧入口契约测试通过——runner 容器无 kubectl）。
- **静态检查**：`shell-syntax` 证据 `rc=0`（声明面已激活 → 证据缺失即阻断）。

## 覆盖取舍（成本 × 风险）

- 三层全 `needed`：R-1 / R-2 改的是**测试机的供给与修复路径**，误供给 / 误删除的爆炸半径是整机（k8s reset 级），unit 层的 mock 断言不足以覆盖 tsv 声明 → 闭包展开 → 目标机执行的整链，必须在 systest 以真实脚本跑；runner 镜像最终消费点在 ns Job，e2e 是唯一能证明「镜像可拉 + 装配正确」的层。
- R-3 / R-4 为文档 / 规范型需求，运行时行为零增量：由 unit 层的 norms 检查器断言覆盖（含 I2 旧名扫描），不另行设计系统内用例。
- `smoke` 档不适用（本轮按默认 `delivery` 执行）。
