# 证据契约

## 1. 定位与读者

- **本文**：证据契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/evidence-contract.md`](../../../skills/_shared/references/evidence-contract.md)。
- **读者**：qualify / admit 作者、审计者、报告消费者。
- **不覆盖**：层定义 / 义务 / 证据形状（归 `norms/core/AGENTS-test.md`）；执行顺序（归 `verification-pipeline.md`）。

## 2. 证据单元

```text
evidence = summary.json（机器读） + report.md（人读）
```

- 门禁只读 `summary.json`；[禁止] 解析 `report.md` 正文推断结论。
- `summary.json` 由入口 `test --collect` 派生；[禁止] 手写。

## 3. 环 → 证据

| 环 | 主证据 | 说明 |
|---|---|---|
| 定义 | 需求 / 设计文档、审计报告、评测结论、台账条目 | 定义是否可进入实现 |
| 实现 | `summary.json`、测试报告、集成报告、指纹、评估 findings | 测试是实现环证据；评估器只出建议 |
| 环境 | 就绪报告、机器结果、盘点 / 治理报告、回收四态 | 基础设施与项目环境是否就绪 / 已回收 |
| 发布 | 候选制品指纹、审批记录、生产验证、回滚记录 | 是否可发布 / 是否回滚 |
| 运营 | 监控记录、事故报告、反馈 / 复盘 | 反馈是否进入定义环 |

- **测试 ≠ 评测**：测试是实现环的门证据；能力评测是定义环的传感器。
- **审计 = 传感器**：5 审计只出 findings，不构成环，也不替代门。

## 4. 必填字段

`status` / `counts` / `carrier` / `code_fingerprint` / `fingerprint_scheme` / `timestamp` / `layer` / `unit`。缺 `fingerprint_scheme` = 旧证据，判 `missing`。

指纹比较四态（`comparable` / `incomparable` / `missing` / `stale`）的判据与实现指针见 [`../../../skills/_shared/references/evidence-contract.md`](../../../skills/_shared/references/evidence-contract.md) §二；本页只留字段名。

## 5. 路径

> 目标机运行期落点与「证据不入工作树」判据的唯一权威 = `./norms/flow/AGENTS-test-flow.md` §1.2（本节只留指针）。

迭代内 `dev-notes/feature/<迭代>/test-reports/latest/<层>/<被测单位>/`；master 证据随 admit 档案袋；非迭代执行单元走显式 `EV_ROOT` 临时面（不入库）。

## 6. 边界

- 不做门禁判定；G3 归 `worktree_merge_check.py`。
- 不定义层义务；归 `AGENTS-test.md`。
- 不定义报告正文；归报告契约。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[README.md](README.md)（契约族导航）、[../../architecture/system-model.md](../../architecture/system-model.md)（系统模型）、[../loops.md](../loops.md)（五环详情）
