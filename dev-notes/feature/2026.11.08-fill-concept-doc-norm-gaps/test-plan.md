# 迭代测试计划：fill-concept-doc-norm-gaps

- 分支：feature/fill-concept-doc-norm-gaps
- 批次：2026.11.08

## 覆盖取舍

本轮改动面为四个规范文件（norms/AGENTS-docs.md、AGENTS-article.md、AGENTS-openspec.md、AGENTS.md）与检查器代码（skills/_shared/tests/check_norms.py）。规范正文面的验证走 check_norms 静态检查 + 并读自洽的人工/AI 复核（判据摘要逐条可观察）；检查器新增检查项按 TDD 先写三态用例再实现，unit 层锁定。部署入口与集群部署面本轮零改动，systest 与 e2e 无新增风险面。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "check_norms.py 实质新增引用方向检查项，先写三态用例（合规自含注记 / 违规承载引用 / 导航豁免）再实现，锁定新行为并保证现行 norms 零误报回归"
  - layer: systest
    stance: not_needed
    reason: "本轮零入口改动（deploy/ 与 deploy.sh 不在改动面），部署入口契约测试的行为面无变化，无新增系统内集成风险"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目，本轮不触及集群部署与端到端用户场景（改动集中在规范文本与规范检查器），集成回归锁由 admit master 集成验证承载"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests/ -q` 退出码 0，含新增引用方向三态用例；`python skills/_shared/tests/check_norms.py` 对现行 norms 输出 0 错（零误报）
- 规范面：四文件尾部元数据行唯一且升位正确（最后更新 2026-11-09）；`openspec validate fill-concept-doc-norm-gaps --type change --strict` 退出码 0
- 端到端复核留痕：三命令（check_norms / 全量 pytest / openspec validate）退出码均为 0 的输出留痕进本迭代验证材料

## 覆盖映射（需求项 → 验证面）

- R-1、R-3、R-4、R-5、R-6：落地层判据 grep + 并读自洽复核（判据摘要逐条）；check_norms 0 错兜底
- R-2：article 头注与 §3.2 落地层判据 grep（二分旧表述清零、选型建议终点段仍在）
- R-7、R-8：§1.4 / openspec §一 落地层判据 grep + 与 §六.9 并读复核
- R-9：unit 三态用例（任务 5.2 → 5.3 TDD 配对）
- R-10：三命令退出码留痕（任务 6.2）
