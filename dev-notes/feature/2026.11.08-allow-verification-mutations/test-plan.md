# 迭代测试计划：allow-verification-mutations

- 分支：feature/allow-verification-mutations
- 批次：2026.11.08

## 覆盖取舍

- 文档 / 规范型迭代（R-1 / R-2 均为规范文本条目，无代码实现与运行时产物）：三层证据义务表态豁免。结构正确性由现有机械守卫承载（`check_norms` / `check_skill_contracts` / `check_skill_copy_sync` / `check_verification_pipeline`），语义正确性由准出 / 准入 AI 判定环节复核——均已内联进 `openspec/changes/allow-verification-mutations/tasks.md` 各任务验证判据，不另立测试层。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "纯规范/标准文本修订（R-1/R-2），无代码实现与运行时产物；结构守卫由 check_norms 等检查器承载并已内联进 tasks 2.1/3.1/4.1/5.1 验证判据"
  - layer: systest
    stance: not_needed
    reason: "无部署面变化：入口契约、helm 模板与镜像清单零改动，andops deploy 为零工作负载"
  - layer: e2e
    stance: not_needed
    reason: "无端到端行为变化；豁免条款的首次实跑消费（myagent 5.2）由消费方准出轮承载并留痕"
```

## 通过标准

- R-1 / R-2 均表态豁免（`not_needed`），无测试层通过标准义务；结构判据 = tasks 2.1 / 3.1 / 4.1 / 5.1 的验证行（守卫检查器 0 错 + pytest 全绿）。

> 改名留痕：本迭代目录原为月粒度命名 `2026.11-allow-verification-mutations`，2026-11-08 admit 按 `adjust-iteration-batch-granularity` 之后的日粒度规范改为受理日命名 `2026.11.08-allow-verification-mutations`（proposal 首次提交日实测 c5fcf00），`git mv` 保历史，内容零改写。
