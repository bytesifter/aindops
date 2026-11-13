# 迭代需求：2026.11.13-define-andops-2x

- 分支：feature/define-andops-2x
- 批次：2026.11.13

## 需求清单

- R-1 系统模型：5 条线 / 8 条缝 / 6 档权限 / mode / contract / carrier 成为 docs 单一权威
- R-2 docs 2.x：6 类文档模型、原地重写、一文件一主题、1.x 文档删除
- R-3 契约族：报告 / 证据 / 声明 / 台账 / 回收 / 规范归属契约可引用
- R-4 skill 提炼：准入准出判定器 `and-feature-assess` 与治理台账 `and-workitem-ledger` 落地
- R-5 规范归属：core 契约 / business 约定 / 声明值分离；CLI business norms 可改 blocked
- R-6 验证：全量 pytest、CLI build/test、五守卫、openspec validate 全绿

## 优先级

| 序号 | 评分 | 优先级 | 依据 |
|------|------|--------|------|
| R-1 | 90 [5,5,3,5,3] | P0 | 体系坐标，决定后续全部文档与 skill 归属 |
| R-2 | 82 [5,4,3,4,3] | P0 | docs 全量替换，1.x 不并存 |
| R-3 | 74 [4,4,3,4,3] | P0 | 契约先于载体，缺契约则报告/证据漂移 |
| R-4 | 70 [4,3,3,4,3] | P0 | 判定器与台账消除跨 skill 重复 |
| R-5 | 65 [3,3,3,3,4] | P1 | 业务可改规范，但依赖 CLI 分发 |
| R-6 | 60 [3,2,3,3,4] | P1 | 验证门，非功能需求 |

## 判据摘要

- R-1：`docs/architecture/system-model.md` 5 线 / 8 缝 / 6 权限齐全；`check_docs.py` OK。
- R-2：`docs/README.md` 6 类齐全；1.x 文档删除；`check_docs.py` 旧 taxonomy 零残留。
- R-3：契约文件存在且 `check_contracts.py` OK；`report.py` 8 例测试通过。
- R-4：`and-feature-assess` / `and-workitem-ledger` 在 skill 清单；`check_skill_contracts.py` 0 命中；评估器 7 例 + 台账 6 例测试通过。
- R-5：`check_norms.py` rc=0；CLI business norms build/test 通过。
- R-6：`pytest skills/_shared/tests` 390 passed；CLI 114 pass；`openspec validate` valid。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
