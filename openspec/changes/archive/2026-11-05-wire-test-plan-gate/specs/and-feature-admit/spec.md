# Spec Delta：and-feature-admit G3 指纹排除语义

## Purpose

扩展合并门禁 G3 的代码指纹排除面：测试计划与集成收口报告等非被测产物入库不再改变指纹，既有证据不因补写计划或收口报告入库而失效，解除「补计划 → 指纹变 → 证据过期 → 重跑三层」的自指死结。

## ADDED Requirements

### Requirement: 指纹排除非被测产物目录

代码指纹计算 SHALL 排除三类非被测产物目录：`dev-notes/test-reports/`（证据自身）、`dev-notes/test-plans/`（测试计划）、`dev-notes/governance/`（集成收口报告）。三者入库或变更 SHALL NOT 改变指纹值，SHALL NOT 使既有证据失效。

#### Scenario: 补写计划不改变指纹

- **WHEN** 相对既有证据产出时的代码树，仅 `dev-notes/test-plans/` 下有新增或变更
- **THEN** 指纹 SHALL 保持不变，既有证据在合并门禁 G3 对账时继续有效

#### Scenario: 收口报告入库不改变指纹

- **WHEN** `dev-notes/governance/` 下新增集成收口报告
- **THEN** 指纹 SHALL 保持不变，既有证据不受影响

### Requirement: 被测与一致性对象保持计入指纹

指纹排除面 SHALL 仅限上述非被测产物目录；`skills/`、`docs/`、`norms/` 等被测对象与一致性约束对象 SHALL 保持计入指纹——其任一变更 SHALL 使指纹变化、既有证据按过期处理。

#### Scenario: 代码变更仍使证据过期

- **WHEN** `skills/` 或 `norms/` 下任一文件变更
- **THEN** 指纹 SHALL 变化，既有证据 SHALL 按过期（stale）处理，相关层须重跑取证
