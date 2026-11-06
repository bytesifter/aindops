# 测试计划：add-deploy-wait-semantics

> 本文件是本迭代的测试计划（迭代层权威，`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三）；openspec change `add-deploy-wait-semantics` 与合并门禁（表态段解析）引用本文档。
> 需求文档：`../requirements/add-deploy-wait-semantics/README.md`（R-1/R-2）；技术方案：`../proposals/add-deploy-wait-semantics/README.md`。
> 最后更新：2026-11-05

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 已声明静态检查 shell-syntax（一旦声明、证据缺失即阻断，AGENTS-test.md §4.4）挂 andops unit 载体必跑；本迭代虽零代码改动，单元套件是全仓回归锁（守卫脚本与 CLI 构建随分支树复跑，防规范语料与守卫契约漂移）
  - layer: systest
    stance: not_needed
    reason: 纯规范内容变更（norms 两文件 + dev-notes 三方案 + openspec 产物），无运行时行为与构建产物变化，系统内层无对象
  - layer: e2e
    stance: not_needed
    reason: 零工作负载项目，本轮无环境承载用户场景变化，端到端无对象
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`（andops：unit+systest / cli：unit / e2e 恒项目一份）；本轮激活 unit 层（andops + cli 各 1 份），systest / e2e 显式豁免（以表态段为准，`norms/AGENTS-test.md` §1.3）。另有 `static_checks`（shell-syntax，unit=andops）随 unit 在同一载体执行（`norms/AGENTS-test.md` §4.4）。

## 二、场景矩阵（unit 层，目标机 shared-runner）

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 守卫机制回归 | `pytest skills/_shared/tests`（fixtures 驱动，含 check_norms / 契约守卫 / 合并门禁解析器） | 全绿 | R-1 |
| 规范语料合规 | `check_norms.py`（norm_root=仓库根）+ `check_skill_contracts.py`（分支树真实 norms/） | 0 errors / 0 warnings；四面 / 旧名 / 模态 / 章结构 / frontmatter 0 命中 | R-1 |
| CLI 回归锁 | `npm ci + build + node --test` | 全绿 | R-1 |
| shell 语法（声明面静态检查） | `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` | rc=0 | R-1 |
| 工作台合法 | `openspec validate add-deploy-wait-semantics --type change` | 退出码 0（skip_specs 记 INFO） | R-2 |

> R-1 的规范合规锚（模态三档 / SHALL-MUST 零新增 / 锚未顺移 / glossary 命中 / 八维度审计）已于 apply 阶段全量执行并留痕（change tasks.md 4.1-4.3 勾选注记），本轮 unit 复跑取分支树终态复核。

## 三、计划 → 证据映射

| 计划场景（§二） | 实际用例 / 证据 | 状态 |
|--------------|----------------|------|
| §二-守卫机制回归（R-1） | unit 证据 `latest/unit/andops/`（入口派生，pytest skills/_shared/tests） | qualify 执行 |
| §二-规范语料合规（R-1） | 同载体随行复跑（`check_norms.py .` + `check_skill_contracts.py`，结果记验证报告留痕） | qualify 执行 |
| §二-CLI 回归锁（R-1） | unit 证据 `latest/unit/cli/`（npm ci + build + node --test） | qualify 执行 |
| §二-shell 语法（R-1） | `latest/checks/shell-syntax.json`（声明面 static_checks） | qualify 执行 |
| §二-工作台合法（R-2） | 本地执行、结果记验证报告留痕（openspec 工作台属执行机，不进测试载体） | qualify 执行 |

## 四、顺序说明

计划随三方案补齐先于取证提交（证据按 `code_fingerprint` 寻址，树不含计划则证据对不上树）。
