# 测试计划：align-runner-image-ownership

> 本文件是 change `align-runner-image-ownership` 的 per-change 测试计划视图，
> 提取自迭代测试计划 `../../test-plans/add-runner-go-image/README.md`（R-3 行）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准。层表态为本 change 的机器读承诺（`norms/AGENTS-test.md` §1.3）；
> 等价捷径判据见 `norms/AGENTS-test.md` §3.1（文档 / 规范型：三层 not_needed 各带非空理由）。

## 分层表态（机器读）

```test-stances
layer_stances:
- layer: unit
  stance: not_needed
  reason: 文档与规范型变更运行时行为零增量；norms 检查器断言（§八 / §十 / §二.2 引用锚可达、元数据齐全）由分支级 unit 层静态守护，不构成本 change 计划义务
- layer: systest
  stance: not_needed
  reason: 纯 norms 文本与词条变更，无目标机执行面、无 shell 套件行为增量
- layer: e2e
  stance: not_needed
  reason: 纯 norms 文本与词条变更，无 ns 消费面与部署面
```

## 覆盖映射（R 项 → 层）

| 需求 | unit | systest | e2e | 静态检查 |
|------|------|---------|-----|----------|
| R-3 规范归属 | norms 检查器（`check_norms.py`，分支级静态守护，非本 change 计划义务） | — | — | — |

## 通过标准

- **unit / systest / e2e**：not_needed（等价捷径，见表态段 reason；其余门禁判据照旧）。
- 静态守护：`check_norms.py` 对改动后 `AGENTS-deploy.md` / `AGENTS-glossary.md` 无新增问题（分支级证据承担）。

## 覆盖取舍

R-3 改的是规范文本与术语词条，运行时行为零增量；行为面由规范体系检查器与 `and-norm-audit` 守护（`openspec/changes/align-runner-image-ownership/proposal.md` Capabilities 节同口径），不另设系统内用例。
