# 测试计划：unify-base-image-naming

> 本文件是 change `unify-base-image-naming` 的 per-change 测试计划视图，
> 提取自迭代测试计划 `../../test-plans/add-runner-go-image/README.md`（R-4 行）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准。层表态为本 change 的机器读承诺（`norms/AGENTS-test.md` §1.3）；
> 等价捷径判据见 `norms/AGENTS-test.md` §3.1（文档 / 规范型：三层 not_needed 各带非空理由）。

## 分层表态（机器读）

```test-stances
layer_stances:
- layer: unit
  stance: not_needed
  reason: 用词与台账变更运行时行为零增量；I2 旧名扫描 0 命中由 check_skill_contracts.py 在分支级静态守护，不构成本 change 计划义务
- layer: systest
  stance: not_needed
  reason: 纯用词统一与台账登记，无目标机执行面、无 shell 套件行为增量
- layer: e2e
  stance: not_needed
  reason: 纯用词统一与台账登记，无 ns 消费面与部署面
```

## 覆盖映射（R 项 → 层）

| 需求 | unit | systest | e2e | 静态检查 |
|------|------|---------|-----|----------|
| R-4 用词统一 | I2 旧名扫描（`check_skill_contracts.py`，分支级静态守护，非本 change 计划义务） | — | — | — |

## 通过标准

- **unit / systest / e2e**：not_needed（等价捷径，见表态段 reason；其余门禁判据照旧）。
- 静态守护：`check_skill_contracts.py` 旧名扫描对活跃面 0 命中、`check_norms.py` errors=0（分支级证据承担）。

## 覆盖取舍

R-4 改的是词面与台账，运行时行为零增量；回潮由词级台账 + 旧名扫描机械拦截（不靠审计记忆），不另设系统内用例。
