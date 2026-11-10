# 迭代测试计划：enforce-branch-change-binding

- 分支：feature/enforce-branch-change-binding
- 批次：2026.11.09

## 覆盖取舍

- 引擎行为面（R-1）由 unit 层 pytest 锁定：`test_worktree_merge_check.py` 新增 4 用例（1:1 / 堆叠 / 基数 0 与纯文档形态 / merge master 无污染），既有 87 用例同文件回归兜底非 git 退化。
- skill / 标准 / norms 文本面（R-2 / R-3 / R-4 / R-5）由仓库守卫套件覆盖（同属 unit 执行载体）：`check_skill_contracts.py`（模态与章结构）、`check_norms.py`（锚解析与指针健康）、`check_verification_pipeline.py`、`check_skill_copy_sync.py`（装配面一致）、`test_integration_report_template.py`（模板结构）、`check_no_action_verbs.py`。
- 本迭代无部署面与多组件运行时交互改动（纯引擎判定块 + 文档 / 标准文本），系统内与端到端层无独立风险面可验——不设 systest / e2e 正文设计。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "引擎新增 branch_binding 判定块是纯函数行为，pytest 三态 + D4 用例可完全锁定；文本面由守卫套件在同一 unit 载体验证"
  - layer: systest
    stance: not_needed
    reason: "无运行时多组件集成面改动——改动面为引擎判定块与 skill/标准/norms 文本，无部署拓扑、入口契约或跨组件交互变化"
  - layer: e2e
    stance: not_needed
    reason: "无用户可见端到端场景改动；门禁行为已由 unit 用例与守卫覆盖，合并后 master 集成验证由 admit 收口流程另行承担"
```

## 通过标准

- unit（R-1：引擎三态与 D4；R-2 / R-3 / R-4 / R-5：守卫与文本面）：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py` 全绿（91 用例，含新增 4 条）；守卫套件 0 findings——`check_norms.py` / `check_skill_contracts.py` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` / `test_integration_report_template.py` / `check_no_action_verbs.py`；证据按 `./norms/AGENTS-test.md` §3.2 形状入库（`summary.json` + `report.md`）。
