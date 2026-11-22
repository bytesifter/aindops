# 迭代测试计划：docs-restructure

- 批次：2026.11.22

## 覆盖取舍

- 改动是模型声明、文档类型 / 落点、概念文档、CLI 包描述文案与 `norms/AGENTS-docs.md` 落点枚举；无服务 / 入口行为变化。
- 按「验证成本 x 风险」：`norms` 与文档检查器的回归由 `andops` unit 覆盖；CLI 包形态由 `cli` unit 覆盖；静态检查 `shell-syntax` 已声明，照常取证；systest / e2e 无对象。
- 覆盖映射：R-1 → unit（andops）checker / 契约守卫；R-2 → unit（andops）+ static；R-3 → unit（andops）报告契约断言；R-4 → unit（andops）doc checker 断言；R-5 → 无代码面，由文档审计承接；R-6 → 全层 + 静态。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "norms/AGENTS-docs 落点枚举与 docs 检查器 / 契约守卫需回归；andops unit 覆盖 checker，cli unit 覆盖 CLI 包形态"
  - layer: systest
    stance: not_needed
    reason: "无服务行为与系统内交互变化；本轮只改文档、规范落点与包描述文案"
  - layer: e2e
    stance: not_needed
    reason: "无部署面 / 入口契约 / 运行时产物变化（deploy/ 零改动）"
```

## 通过标准

- unit（andops / cli）：`summary.json` `status=pass`、`carrier=shared-runner`、计数无 `invalid_skips`、代码指纹与待判树一致。
- static：`shell-syntax` 证据 `status=pass`、指纹与待判树一致。
- 文档 / 规范：`check_docs.py .`、`check_norms.py .`、`test_check_docs.py` 三条 rc=0。
- 内容面审计：design 面（docs 体系）与 norm 面（`AGENTS-docs` 改动）结论留痕，不通过项记账并给去向。

**最后更新**：2026-11-22
**版本**：0.1
