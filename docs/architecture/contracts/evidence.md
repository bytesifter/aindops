# 证据契约

## 1. 定位与读者

- **本文**：证据契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/evidence-contract.md`](../../../skills/_shared/references/evidence-contract.md)。
- **读者**：qualify / admit 作者、审计者、报告消费者。
- **不覆盖**：层定义 / 义务 / 证据形状（归 `norms/AGENTS-test.md`）；执行顺序（归 `verification-pipeline.md`）。

## 2. 证据单元

```text
evidence = summary.json（机器读） + report.md（人读）
```

- 门禁只读 `summary.json`；[禁止] 解析 `report.md` 正文推断结论。
- `summary.json` 由入口 `test --collect` 派生；[禁止] 手写。

## 3. 必填字段

`status` / `counts` / `carrier` / `code_fingerprint` / `timestamp` / `layer` / `unit`。

## 4. 路径

> 目标机运行期落点与「证据不入工作树」判据的唯一权威 = `norms/AGENTS-test.md` §3.2（本节只留指针）。

迭代内 `dev-notes/feature/<迭代>/test-reports/latest/<层>/<被测单位>/`；master 证据随 admit 档案袋；非迭代执行单元走显式 `EV_ROOT` 临时面（不入库）。

## 5. 边界

- 不做门禁判定；G3 归 `worktree_merge_check.py`。
- 不定义层义务；归 `AGENTS-test.md`。
- 不定义报告正文；归报告契约。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[README.md](README.md)（契约族导航）、[../system-model.md](../system-model.md)（系统模型）
