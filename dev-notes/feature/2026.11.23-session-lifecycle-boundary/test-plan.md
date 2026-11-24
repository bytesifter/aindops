# 迭代测试计划：session-lifecycle-boundary

- 分支：feature/session-lifecycle-boundary
- 批次：2026.11.23

## 覆盖取舍

- 本轮改动面 = 随包契约新文件 + 行集守卫脚本 + 两处指针注记 + 分发副本，无运行时产物（零工作负载）。风险集中在「守卫断言正确性」与「指针注记不破坏既有 checker」，故 unit 层全跑（契约套件覆盖守卫与既有断言）；systest / e2e 无运行时对象可验。
- 表态口径对齐先例（`2026.11.22-skill-evidence-engine`）：unit 为义务层（`deploy/project.yaml` `test_units` 声明 andops / cli 两单位）。
- 覆盖对应：R-1 / R-3 由 unit 契约套件与行集守卫覆盖；R-2 / R-4 由 `check_docs.py` / `check_norms.py` / `check_skill_copy_sync.py` 静态面覆盖。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "test_units 声明 andops / cli 两单位，unit 层为义务层；本轮新增守卫脚本与契约指针须过契约套件"
  - layer: systest
    stance: not_needed
    reason: "本项目零工作负载（空镜像清单），本轮改动无运行时对象，ns 内 Job 无可验行为"
  - layer: e2e
    stance: not_needed
    reason: "无应用入口与用户场景；本轮改动不触碰入口动词与部署链路"
```

## 通过标准

- **unit**：目标机 101 迭代 worktree 内 `test --layer unit` 两单位全过（`summary.json` `status=pass` 且指纹与当前树一致）；本机侧 `check_host_boundary_rows.py` rc=0、`check_skill_copy_sync.py` rc=0、`check_norms.py .` 0 违规。
- **systest**：表态 `not_needed`，无证据义务。
- **e2e**：表态 `not_needed`，无证据义务。
