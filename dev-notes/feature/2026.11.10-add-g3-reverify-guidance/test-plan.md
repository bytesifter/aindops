# 迭代测试计划：add-g3-reverify-guidance

- 分支：feature/add-g3-reverify-guidance
- 批次：2026.11.10

## 覆盖取舍

- 改动面为引擎输出块（纯函数行为）+ 双 skill 声明文本 + 装配副本镜像：unit 以 TDD（先红后绿）锁定 R-1～R-4 的全部判定与降级行为；R-5 与装配镜像由契约守卫套件在同一 unit 载体验证，R-6 由 fixture 引擎运行输出核验。无运行时多组件集成面与用户可见端到端场景，systest / e2e 不激活。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "judge() 新增 reverify 块为纯函数行为，pytest 四字段断言 + 三态投影 + 降级边界用例可完全锁定 R-1～R-4；契约守卫（check_skill_contracts / check_skill_copy_sync）与 fixture 输出核验在同一 unit 载体覆盖 R-5～R-6"
  - layer: systest
    stance: not_needed
    reason: "无运行时多组件集成面改动——改动面为引擎输出块、skill 声明文本与装配副本镜像，无部署拓扑、入口契约或跨组件交互变化"
  - layer: e2e
    stance: not_needed
    reason: "无用户可见端到端场景改动；门禁行为已由 unit 用例与守卫覆盖，合并后 master 集成验证由 admit 收口流程另行承担"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests/ -q` 退出码 0，其中新增 reverify 用例组（R-1～R-4）全绿且先红后绿（TDD 留痕）；`check_skill_contracts.py` 与 `check_skill_copy_sync.py` 退出码 0（R-5 与装配镜像）；fixture 引擎输出 JSON 含 `reverify` 字段（R-6）
- systest：不激活（not_needed，无集成面）
- e2e：不激活（not_needed，master 集成验证归 admit 流程）
