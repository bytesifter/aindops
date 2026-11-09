# 测试计划：complete-stacked-change-triads

> 本文件是本迭代的测试计划（迭代层权威，`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三）；openspec change `complete-stacked-change-triads` 与准出 / 合并门禁（表态段解析）引用本文档。
> 需求文档：`../requirements/complete-stacked-change-triads/README.md`（R-1 / R-2）；技术方案：`../proposals/complete-stacked-change-triads/README.md`
> 最后更新：2026-11-06

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本 change 交付纯文档簿记（dev-notes 下 12 个 per-change README），运行时行为零增量；规范性由分支级静态检查器守护（check_norms.py / check_skill_contracts.py 随分支树 unit 载体照常运行，不依赖本计划表态、不构成本 change 计划义务），簿记齐备性由 docs_triad / extract_declared_stances 在合并门禁机械复核"
  - layer: systest
    stance: not_needed
    reason: "纯文档簿记无构建产物与 ns 消费面（本仓为零工作负载项目），系统内层无可执行对象；文档正确性由 R-1 / R-2 的机械自检（docs_triad 四项 + 表态解析）在分支级验证，集成回归锁由 admit master 集成验证承载"
  - layer: e2e
    stance: not_needed
    reason: "纯文档簿记不触及 deploy 入口与集群契约，环境承载的用户场景无新增风险面；集成回归锁由 admit master 集成验证承载"
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`；本 change 三层显式豁免（文档 / 簿记型，`norms/AGENTS-test.md` §3.1 等价捷径），G3 对本 change 无证据对账义务（其余判据照旧）。

## 二、场景矩阵（分支级静态自检，非测试层义务）

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 簿记齐备性 | `worktree_merge_check.py` `docs_triad('complete-stacked-change-triads')` | 四项全 ok（requirements / proposals / test-plans / cross_refs），reasons 空 | R-1 |
| 表态可读性 | `extract_declared_stances`（⑤ test-plans） | 三层 not_needed，reason 均非空，error None | R-2 |
| 范围合规 | 对照本 change proposal「Why / What Changes」与 design D1~D5 | 视图内容 ⊆ change 产物范围，无视图外内容 | R-1 |

## 三、计划 → 证据映射

| 计划场景（§二） | 实际用例 / 证据 | 状态 |
|--------------|----------------|------|
| §二-簿记齐备性（R-1） | 任务 5.4 执行留痕（`docs_triad` 输出） | apply 执行 |
| §二-表态可读性（R-2） | 任务 5.4 执行留痕（解析输出） | apply 执行 |
| §二-范围合规（R-1） | 任务 5.4 对照复核结论（change 汇报留痕） | apply 执行 |
