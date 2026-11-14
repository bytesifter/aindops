# 迭代测试计划：fix-integration-evidence-integrity

- 分支：feature/fix-integration-evidence-integrity
- 批次：2026.11.13

## 覆盖取舍

- unit 层覆盖指纹排除面语义（纯函数，本地 pytest 最便宜且判定完全）；契约测试（systest 面）覆盖入口证据根钉目录与既有行为零回归；e2e 层沿用契约套件的全动词演练段（集群段本地 SKIP，目标机轮由 admit T2 按新契约执行）。不为排除面扩写新 shell 套件——单测已判语义，契约测试守行为面。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "指纹排除面是本 change 的核心语义，pytest 直测三态（docs/articles 不变、同轮代码变、test-plan 仍覆盖）"
  - layer: systest
    stance: needed
    reason: "入口 evidence_root 环境值优先与 fallback 语义经契约套件 (14) 组判定；既有 (1)-(13) 组守零回归"
  - layer: e2e
    stance: needed
    reason: "deploy.sh 行为变更（evidence_root）须过全动词演练；集群段在目标机 admit T2 轮复验"
```

## 通过标准

- R-1（unit）：`python -m pytest skills/_shared/tests -q` 全绿（含 1.1 新用例），退出码 0——仅改 docs/articles 指纹不变、同轮改代码指纹变、test-plan 变更仍变。
- R-2（systest）：`bash deploy/tests/entry-contract.test.sh` 全绿——(14) 组六断言 PASS、`fail=0`；integration-standards §九 写入一轮一目录义务（文档任务，随本轮提交入库）。
- R-3（unit 回归）：`python -m pytest skills/_shared/tests -q` 全绿且仓库内无第二处排除实现（grep `FINGERPRINT_EXCLUDES` 唯一权威点）。
- e2e：契约套件 e2e 演练段（集群环境）rc=0；本地无 kubectl 时按套件自身约定 SKIP（目标机轮补跑）。
