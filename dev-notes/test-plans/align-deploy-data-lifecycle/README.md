# 测试计划：align-deploy-data-lifecycle

## 总览与决策摘要

本轮迭代 7 项任务全部为规范文档产物（`norms/AGENTS-deploy.md` §一 / §三 / §3.4 / §八 + 元数据、`norms/AGENTS-glossary.md` 索引两行、openspec 落地层工件），未改任何代码——引擎脚本、部署入口 `deploy/deploy.sh`、声明面 `deploy/project.yaml`、skill 行为零改动（方案见 `../../proposals/align-deploy-data-lifecycle/README.md`，需求见 `../../requirements/align-deploy-data-lifecycle/README.md`）。按 AGENTS-test §3.1「文档 / 规范型 change」条款，三层全显式豁免（表态段各带非空理由）；既有行为的集成回归锁由主干收口承载（admit master 集成验证三层全跑，[禁止] 因单分支轮次收窄），不在 feature 轮重复。

覆盖映射（需求项 → 验证面）：

- R-1、R-2、R-3、R-4：文档存在性 / 结构判据——已由落地层任务 1.1–1.4、2.1 逐项验证留痕（与 design.md D2/D3/D5/D6 对照通过）；admit AI 门禁层按机械判据复核（docs_triad + 语义对齐）。
- R-5：静态机器判定面——check_norms 已在落地层任务 3.2 留痕（errors = 0、warnings = 0）；静态检查 shell-syntax 证据随本轮取证兑现（见通过标准）。

## 机器读表态段

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本轮 7 项任务全部为规范文档产物（norms 两文件 + openspec 落地层工件），未改任何引擎与脚本代码，unit 套件所锁定的引擎行为零改动；既有行为的回归锁由 admit master 集成验证（三层全跑）承载"
  - layer: systest
    stance: not_needed
    reason: "本轮未改部署入口 / 声明面 / 运行时契约（deploy 与 cli 零改动），部署域规范条款约束的是目标项目入口的语义声明，andops 自身零工作负载入口无数据对象（§3.4 空真），系统内集成行为无新增风险面；集成回归锁由 admit master 集成验证承载"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目，本轮改动不触及 deploy 入口与集群契约（仅规范文档），环境承载的用户场景无新增风险面；集成回归锁由 admit master 集成验证承载"
```

## 通过标准（先于实现）

- 静态检查（声明面强制，独立于表态）：`test --layer static` 执行 shell-syntax，rc = 0，证据 `code_fingerprint` 与本轮被测树一致；证据缺失或指纹不符即阻断（AGENTS-test §4.4）。
- 文档与规范机器判定面：check_norms errors = 0（落地层任务 3.2 已留痕）。

## 覆盖取舍

按「验证成本 x 风险」：本轮风险面在规范措辞的语义自洽与体系一致性（机器判定面 check_norms 强覆盖 + admit AI 门禁层语义复核），非运行时行为（代码与部署面零改动）——故不为纯规范迭代激活三层测试，集成回归锁交主干收口统一承载。
