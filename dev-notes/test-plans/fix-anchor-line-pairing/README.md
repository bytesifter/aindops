# 测试计划：fix-anchor-line-pairing

## 总览与决策摘要

本轮迭代为收口套件内部检查器（`skills/_shared/tests/check_verification_pipeline.py`）的锚点配对根修：实现面仅一个检查器文件 + 一个测试文件 + 装配面镜像副本，deploy / 声明面 / 运行时契约 / 入口零改动（方案见 `../../proposals/fix-anchor-line-pairing/README.md`，需求见 `../../requirements/fix-anchor-line-pairing/README.md`）。unit 为本轮主验证面（被测对象恰是检查器自身与新增回归测试），落地层任务已先红后绿留痕；systest / e2e 显式豁免（表态段各带非空理由）；既有行为的集成回归锁由主干收口承载（admit master 集成验证三层全跑），不在 feature 轮重复。

覆盖映射（需求项 → 验证面）：

- R-1、R-2：配对纯函数合成行回归测试（6 用例：复合行边界 / 单引用不变 / 多引用取最近 / 锚先于 token 跳过 / 非 norms 路径单独跳过 / 真阳性认领）+ 既有 10 用例零回归——已在落地层任务验证留痕（先红 6 failed / 10 passed，后绿 16 passed），qualify @ 115 入口复跑取证。
- R-3：master 现行树扫描回归锁（`python skills/_shared/tests/check_verification_pipeline.py` exit 0、违规数 0）——已在落地层留痕，qualify 复跑。
- R-4：镜像报告（mirrored=2 / removed=0）+ 源树与装配副本 SHA256 逐文件一致——已在落地层留痕；三方案先于取证落盘并提交（指纹纪律，proposals D5）。

## 机器读表态段

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本轮被测面恰为检查器自身：pair_anchor_refs 配对语义（6 个合成行用例）+ 既有用例零回归（10）+ 真实树扫描回归锁（exit 0 / 0 违规），unit 是根修有效性与无回归的直接证据面"
  - layer: systest
    stance: not_needed
    reason: "本轮未改部署入口 / 声明面 / 运行时契约（deploy 与 cli 零改动，检查器为仓内静态检查工具），系统内集成行为无新增风险面；集成回归锁由 admit master 集成验证承载"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目，本轮改动不触及 deploy 入口与集群契约，环境承载的用户场景无新增风险面；集成回归锁由 admit master 集成验证承载"
```

## 通过标准（先于实现）

- unit：pytest 全量通过（落地层留痕 16 passed = 6 新增 + 10 既有零回归）；真实树扫描 exit 0 / 0 违规（master 拆行树结果零变化，proposals D4 回归锁）。qualify @ 115 入口复跑并产出正式证据，`code_fingerprint` 与本轮被测树一致。
- static：声明面强制（独立于表态），按 deploy 入口 `test --layer static` 执行，rc = 0。
- 装配面：`local_copy_sync.py` mirrored≥1 / removed=0；源树与 `.opencode/skills/_shared/tests/` 副本 SHA256 逐文件一致（落地层留痕 mirrored=2、双文件一致）。

## 覆盖取舍

按「验证成本 x 风险」：本轮风险面在配对语义回归（unit 强覆盖：合成行直接喂边界场景 + 真实树零变化回归锁），非运行时行为（deploy / 声明面 / 入口零改动）——故不为内部工具修复激活 systest / e2e，集成回归锁交主干收口统一承载。
