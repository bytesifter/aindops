# 迭代测试计划：2026.11.11-record-known-issues

- 分支：feature/record-known-issues
- 批次：2026.11.11

## 覆盖取舍

- 本迭代只改文档（`docs/roadmap.md`）与 skill 标准（`skills/*/references/*.md`），无运行时代码、无接口、无镜像。
- 改 `skills/` 不算纯文档迭代（§1.8「[禁止] 把 norms/、skills/ 改动计入纯文档迭代」），故三件套照走；但运行层（unit / systest / e2e）无被测行为，三层显式 `not_needed` 并给理由。
- 本次追加的 `migrate-self-host-face-to-dsh` 触及 `cli/src`（产品代码）与 `skills/_shared`（共享引擎），故 `unit` 层由 `not_needed` 转 **`needed`**（两层被测单位 `andops` / `cli` 均须用入口取证）；`systest` / `e2e` 仍 `not_needed`（无接口与运行产物变化）。
- 其余可执行判定落在**守卫套件**与**静态检查**：`check_norms` / `check_skill_contracts` / `check_skill_copy_sync` / `check_verification_pipeline`，以及声明面 `static_checks: shell-syntax`。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: not_needed
    reason: "无接口与部署面变化，系统内行为不受影响"
  - layer: e2e
    stance: not_needed
    reason: "无运行产物与镜像变化，端到端演练无可观测差异"
```

## 通过标准

- **覆盖 R-1**：表自检通过——`F-xx` 行数 = `design.md` D2 行数（13），编号唯一、状态在四态闭集、`暂缓` 行「去向」列含复议触发点；`docs/roadmap.md` 与 `design.md` 三列（编号/状态/去向）逐行一致。
- **覆盖 R-2**：`check_skill_contracts.py` 退出 0，且两个 skill 标准各含「实施中发现必带去向」义务。
- **覆盖 R-3**：`check_norms.py .` 退出 0；roadmap §十 含「§7.1 问题表定位」、文件尾元数据已刷新。
- **覆盖 R-1/R-3（机械凭证）**：静态检查 `shell-syntax` 证据 `rc=0` 且 `code_fingerprint` 与当前树一致（经入口 `test --layer static` 产出）。
- **覆盖 R-4/R-5/R-6**：迁移与 init 行为的回归由 `cli` 单测（`node --test`，114 例）与 `skills/_shared` 单测（`pytest`，323 例）兑现；`declaration_root.py .` 输出 `.dsh`、`.opencode` 不存在、S0 面 PASS。
- **通用**：`check_skill_copy_sync.py` 0 处不一致；`check_verification_pipeline.py` 0 处违规。
