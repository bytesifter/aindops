# 测试计划：rebind-andops-machine-115

## 总览与决策摘要

本轮迭代为声明面配置 + 操作类 change（机器改绑 101 → 115），入库变更面：`.opencode/machines/{115.env,active}`、一处单测夹具补桩（`skills/and-machine-manage/tests/capability-selection.test.sh`）与 openspec / dev-notes 工件（方案见 `../../proposals/rebind-andops-machine-115/README.md`，需求见 `../../requirements/rebind-andops-machine-115/README.md`）。核心风险面：单机假设（硬编码 101）在动态路径暴露、改绑后标准入口在新机的端到端连通——故三层全部激活，测试全部在 115 目标机执行（G0 = pass；执行机薄基线，[禁止] 本地兜底）。

覆盖映射（需求项 → 验证面）：

- R-1：and-env-ready C2 校验已在落地层任务 1.2 留痕；`115.env` shell 语法由 systest 的 shell-syntax 静态检查覆盖。
- R-2：指针内容与机器面键值由 systest 机器声明面套件锁定（addressing / machine-env-prefix / version-defaults / cpu-quota-default 等）。
- R-3：善后证据为 master 侧治理报告（`da7ebc9`，任务 2.x 留痕）；非本分支验证面，不产 feature 轮证据。
- R-4：探底证据 `dev-notes/analysis/20261106-machine-check-115.md`（28/28 PASS）；算力校准以 `115.env` 注释落实测；闸门语义由 owner-gate / owner-coverage / capability-selection 套件回归锁定。
- R-5：全量套件（static / unit / systest / e2e）于 115 目标机复跑全绿——e2e 全动词演练即改绑后入口连通性的直接验证；单机假设的夹具补桩修复由 systest capability-selection 套件复跑至绿回归锁定。

## 机器读表态段

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "skills/ 树存在文件变更（单测夹具补桩），指纹绑定的 unit 证据须与本轮被测树一致；全量复跑亦为任务 4.2 的尽责义务"
  - layer: systest
    stance: needed
    reason: "机器声明面 / 能力选择 / 机主闸门套件锁定改绑后声明行为；夹具补桩修复（任务 4.2 裁决）复跑至绿即 systest 证据"
  - layer: e2e
    stance: needed
    reason: "改绑的核心主张是标准入口能在新机完成全链路——e2e 全动词演练（build→up→check→smoke→recycle）即直接验证"
```

## 通过标准（先于实现）

- 静态检查（声明面强制，独立于表态）：`test --layer static` 执行 shell-syntax，rc = 0，证据 `code_fingerprint` 与本轮被测树一致。
- 单元：声明面双义务单位（unit/andops pytest + unit/cli node）全 pass，证据指纹一致。
- 系统内：shell 套件 18/18 rc=0（含 capability-selection 补桩后复跑至绿）。
- 端到端：全动词演练 pass（含机器寻址清单核对面）。
- 全部证据携带同一代码指纹（admit G3 判据）；证据缺失或指纹不符即阻断（AGENTS-test §4.4）。

## 覆盖取舍

按「验证成本 x 风险」：本轮风险面在声明面改绑与单机假设暴露（全量套件强覆盖；目标机取 115 新机本身，验证 change 与验证新机一举两得）；被测引擎行为零变更，不新增测试用例，以既有套件复跑完成验证。
