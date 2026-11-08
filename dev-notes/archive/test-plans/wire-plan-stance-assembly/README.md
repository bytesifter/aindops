# 测试计划：wire-plan-stance-assembly

## 总览与决策摘要

本轮迭代 12 项任务全部为文档 / 规范产物（规范措辞 / skill 行为标准 / 报告模板 / 记账留痕 / 落地层工件），未改任何引擎与脚本代码（方案见 `../../proposals/wire-plan-stance-assembly/README.md`，需求见 `../../requirements/wire-plan-stance-assembly/README.md`）。按 AGENTS-test §3.1「文档 / 规范型 change」条款，三层全显式豁免（表态段各带非空理由）；既有行为的集成回归锁由主干收口承载（admit master 集成验证三层全跑，[禁止] 因单分支轮次收窄），不在 feature 轮重复。

覆盖映射（需求项 → 验证面）：

- R-1、R-2、R-3、R-4、R-5：静态机器判定面（check_norms、skill 契约守卫、三面口径逐字对齐、T1 追加 diff 核对）——已在落地层任务验证留痕（12/12），admit AI 门禁层按任务验证方式复核。
- R-6：镜像 SHA256 逐字比对 + 收口套件回归（已留痕：check_norms 0 错误、契约守卫 0 命中、引擎单测 64 passed）；静态检查 shell-syntax 证据随本轮取证兑现（见通过标准）。

## 机器读表态段

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本轮 12 项任务全部为文档 / 规范产物（规范措辞 / skill 标准 / 报告模板 / 记账留痕 / 落地层工件），未改任何引擎与脚本代码，unit 套件所锁定的引擎行为零改动；既有行为的回归锁由 admit master 集成验证（三层全跑）承载"
  - layer: systest
    stance: not_needed
    reason: "本轮未改部署入口 / 声明面 / 运行时契约（deploy 与 cli 零改动），系统内集成行为无新增风险面；集成回归锁由 admit master 集成验证承载"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目，本轮改动不触及 deploy 入口与集群契约，环境承载的用户场景无新增风险面；集成回归锁由 admit master 集成验证承载"
```

## 通过标准（先于实现）

- 静态检查（声明面强制，独立于表态）：`test --layer static` 执行 shell-syntax，rc = 0，证据 `code_fingerprint` 与本轮被测树一致；证据缺失或指纹不符即阻断（AGENTS-test §4.4）。
- 文档与标准机器判定面：check_norms errors = 0；skill 契约守卫 0 命中；R-1 / R-2 的三面口径与引擎输出字段逐字对齐在落地层任务验证留痕。
- 收口套件回归：引擎单测全量通过且无新增失败（本轮留痕 64 passed）。

## 覆盖取舍

按「验证成本 x 风险」：本轮风险面在语义对齐与口径漂移（静态机器判定面强覆盖 + admit AI 门禁层语义复核），非运行时行为（引擎与部署面零改动）——故不为纯文档迭代激活三层测试，集成回归锁交主干收口统一承载。
