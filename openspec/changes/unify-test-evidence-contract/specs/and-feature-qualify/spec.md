# Spec Delta

## MODIFIED Requirements

### Requirement: 验证闭环产物

`and-feature-qualify` SHALL 在验证完成后产出两类持久产物：分层测试证据与已推送的 feature 分支。证据 SHALL 按「层 × 应用」组织：每个应用各一份单元证据与一份系统内证据，整个项目一份端到端证据。每份证据 SHALL 含 `summary.json`（机器读，状态取 `pass` / `fail` / `not_executed`，并记录被测代码的树指纹）与由其渲染的 `report.md`（人读）。证据 SHALL 作为 master 侧合并门禁（`and-feature-admit`）的输入。

#### Scenario: 报告与分支双产物

- **WHEN** 验证流程完成
- **THEN** `dev-notes/test-reports/<feature>/` 下 SHALL 存在按「层 × 应用」组织的 `summary.json` 与 `report.md`，且 feature 分支已推送至远端

#### Scenario: 证据绑定代码指纹

- **WHEN** 产出任一层证据
- **THEN** 其 `summary.json` SHALL 记录被测代码的树指纹（排除证据目录自身），使证据可判定是否对应当前代码

#### Scenario: 未执行的层仍产出证据

- **WHEN** 某层因环境不可用等原因未能执行
- **THEN** 该层 SHALL 仍产出 `summary.json` 并记 `status` 为 `not_executed` 与原因，[禁止] 以文件缺省表达未执行

#### Scenario: 端到端证据不按应用拆分

- **WHEN** 产出端到端证据
- **THEN** 整个项目 SHALL 只有一份，不因应用数量增加而拆分
