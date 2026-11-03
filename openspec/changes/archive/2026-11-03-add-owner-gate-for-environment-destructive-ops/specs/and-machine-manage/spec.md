# Spec Delta

## ADDED Requirements

### Requirement: 环境级破坏动作机主闸门
机器域 SHALL 将破坏性动作分为两档：**环境级破坏**（集群 reset / 重建、机器退役 / 软拆档等超出单项目作用域或不可在环境层恢复的动作）与普通破坏（既有 G4 档）。机器声明面 `OWNER_GATE` 置 on（缺省即 on）时，环境级破坏动作 SHALL 在执行前产出「确认单」并**拒绝执行**：确认单 [必须] 载明操作、影响范围与**现场租户证据**（非基线 ns 与 PVC 宿主占用的只读取证）；放行 [必须] 凭**绑定确认单内容的回执码**二次调用，一段式 `--yes`（AM_YES）单独不构成放行。`OWNER_GATE=off` 时按既有 G2 / G4 行为执行。入口 ns 级回收（项目前缀 + 归属断言 fail-closed）SHALL NOT 纳入闸门范围。

#### Scenario: 闸门开启先拒后证

- **WHEN** `OWNER_GATE=on` 且请求含环境级破坏动作（如 `ensure-k8s` 的集群重建）
- **THEN** skill SHALL 先只读取证（非基线 ns、PVC 宿主占用）产出确认单并拒绝执行，SHALL NOT 向目标机发送任何写 payload

#### Scenario: 回执放行与内容绑定

- **WHEN** 机主看过确认单后携绑定该确认单内容的回执码二次调用
- **THEN** 动作 SHALL 放行执行；回执码与确认单内容不一致 SHALL 拒绝并重新出单

#### Scenario: 一段式 --yes 不构成放行

- **WHEN** `OWNER_GATE=on` 且仅携 `--yes` 调用环境级破坏动作
- **THEN** SHALL 与未确认同等处理：出确认单并拒绝，SHALL NOT 执行

#### Scenario: 闸门关闭回退既有行为

- **WHEN** `OWNER_GATE=off`
- **THEN** 环境级破坏动作按既有 G2（不可逆交人恒拒）/ G4（`--yes` 确认）执行，不出确认单、不索回执

#### Scenario: provision 计划级触发与后果点名

- **WHEN** provision 计划含注记为环境级的能力单元且 `OWNER_GATE=on`
- **THEN** skill SHALL 在执行任何能力单元前触发闸门，确认单 [必须] 点名该单元将重置集群及后果（抹除全部 ns/workload/PVC 对象），[禁止] 以「幂等」表述

#### Scenario: 闸门防疲劳边界

- **WHEN** 动作不属环境级破坏（入口 ns 级 recycle、G4 级 prune 等）
- **THEN** SHALL NOT 触发机主闸门，按既有门禁执行
