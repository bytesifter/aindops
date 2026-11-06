# 测试计划：add-capability-unit-selection

> 本文件是本迭代的测试计划（迭代层权威，`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三）；openspec change `add-capability-unit-selection` 与准出 / 合并门禁（表态段解析）引用本文档。
> 需求文档：`../requirements/add-capability-unit-selection/README.md`（R-1…R-5）；技术方案：`../proposals/add-capability-unit-selection/README.md`
> 最后更新：2026-11-06

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本轮改引擎脚本（provision.sh / machine.sh）并新增 shell 测试文件，pytest 守卫套件（skills/_shared/tests）是全仓回归锁（守卫脚本与验证流水线锚解析随分支树复跑，防契约漂移）；声明面 static_checks 的 shell-syntax（bash -n 覆盖新增 capability-selection.test.sh）一旦声明即证据缺失阻断（AGENTS-test.md §4.4），挂 andops unit 载体必跑；cli unit 为声明面义务照跑"
  - layer: systest
    stance: not_needed
    reason: "本仓为零工作负载项目（deploy 幂等成功且不产出镜像），系统内层无构建产物可跑；新增行为语义由离线桩测试锁定（apply 阶段 tasks 1.1-5.1 全绿留痕），本轮由 unit 守卫复跑与 shell-syntax 复核；真实目标机窄路径首用由后继消费方 change（add-runner-go-image 驱动 and-machine-manage）发生，集成回归锁由 admit master 集成验证承载"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目，本轮不触及 deploy 入口与集群契约，环境承载的用户场景无新增风险面；集成回归锁由 admit master 集成验证承载"
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`（andops：unit+systest / cli：unit / e2e 恒项目一份）；本轮激活 unit 层（andops + cli 各 1 份），systest / e2e 显式豁免（以表态段为准，`norms/AGENTS-test.md` §1.3）。另有 `static_checks`（shell-syntax，unit=andops）经入口 `test --layer static` 在同一载体执行（`norms/AGENTS-test.md` §4.4）。

## 二、场景矩阵（unit 层 + 静态检查，目标机 shared-runner）

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 守卫机制回归 | `pytest skills/_shared/tests`（fixtures 驱动，含验证流水线锚解析 / 契约守卫 / 合并门禁解析器） | 全绿（含 test_norm_refs_resolve_and_declared / test_checker_exit_zero） | R-1…R-5 回归锁 |
| CLI 回归锁 | `npm ci + build + node --test` | 全绿 | R-1…R-5 回归锁 |
| shell 语法（声明面静态检查） | `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh`（含新增 capability-selection.test.sh） | rc=0 | R-1 |
| 工作台合法 | `openspec validate add-capability-unit-selection --type change` | 退出码 0（skip_specs 记 INFO） | R-1…R-5 |
| 新增行为套件（离线桩） | `skills/and-machine-manage/tests/capability-selection.test.sh` 已在 apply 阶段全绿（tasks.md 5.1 留痕） | 保持全绿（本轮不重复执行：测试步一律经入口 `test --layer`，入口 unit 载体未装配 shell 套件，见验证流水线契约 §一） | R-1 / R-2 / R-4 |

## 三、计划 → 证据映射

| 计划场景（§二） | 实际用例 / 证据 | 状态 |
|--------------|----------------|------|
| §二-守卫机制回归（R-1…R-5） | unit 证据 `latest/unit/andops/`（入口派生，pytest skills/_shared/tests） | qualify 执行 |
| §二-CLI 回归锁（R-1…R-5） | unit 证据 `latest/unit/cli/`（npm ci + build + node --test） | qualify 执行 |
| §二-shell 语法（R-1） | `latest/checks/shell-syntax.json`（声明面 static_checks，`test --layer static`） | qualify 执行 |
| §二-工作台合法（R-1…R-5） | 本地执行、结果记验证报告留痕（openspec 工作台属执行机，不进测试载体） | qualify 执行 |
| §二-新增行为套件（R-1 / R-2 / R-4） | apply 阶段留痕（tasks.md 5.1），本轮复核不重复取证 | 已留痕 |

## 四、顺序说明

计划随三方案补齐先于取证提交（证据按 `code_fingerprint` 寻址，树不含计划则证据对不上树；计划与治理报告不入指纹，证据自身入库不使证据失效，`norms/AGENTS-test.md` §3.2）。
