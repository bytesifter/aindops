# 迭代测试计划：add-skill-invocation-discipline

- 分支：feature/add-skill-invocation-discipline
- 批次：2026.11.30

## 覆盖取舍

- 本轮改动面 = `norms/` 1 件（§七 立法）、`articles/` 2 件（新篇 + 索引）、`openspec/changes/` 工件 4 件；零代码、零引擎改动、零部署面变更（`git diff master...HEAD`：7 文件 / +303 −4）。
- 验证成本集中在静态面：规范一致性检查器、文档检查器、文章机械规则；本仓零工作负载，无运行时对象可测。
- 覆盖对应：R-1 / R-3 / R-4 → 静态检查器；R-2 → 文章机械规则 + 人工语义复核（标题内容化、事实三类归属、无写作过程叙述）。
- 分层表态三层均给 `not_needed` 建议（待人口确认）：本轮无代码与引擎改动，无单元可测；systest / e2e 无运行时载体。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: <needed / not_needed>
    reason: "<待确认｜建议 not_needed：本轮零代码、零引擎改动，无单元测试面>"
  - layer: systest
    stance: <needed / not_needed>
    reason: "<待确认｜建议 not_needed：本仓零工作负载，无部署载体，该层无被测单位>"
  - layer: e2e
    stance: <needed / not_needed>
    reason: "<待确认｜建议 not_needed：同上，本轮不改部署入口与运行链路>"
```

## 通过标准

- **静态面（本轮实际验收面）**：`python skills/_shared/tests/check_norms.py .` rc=0（warnings 仅既存 11 条）；`python skills/_shared/tests/check_docs.py .` rc=0；文章机械规则 0 错误；`articles/README.md` §1 含新篇行。
- **unit**：若采纳 `needed` → `python -m pytest skills/_shared/tests/ -q` 全绿；若采纳 `not_needed` → 理由须与声明面一致（引用声明面文件 + 行，或「人判」+ 依据 + 确认人 + 时间）。
- **systest / e2e**：若采纳 `needed` → 经标准部署入口在目标测试环境取证；本仓零工作负载，建议以 `not_needed` 记账并在表态段写明理由。

**最后更新**：2026-12-01
**版本**：0.1
