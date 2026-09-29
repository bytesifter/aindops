# Spec Delta

## MODIFIED Requirements

### Requirement: 治理报告落盘

治理 skill SHALL 每次治理产出报告并落盘至项目根 `dev-notes/governance/`：项目总览（每 change 状态摘要含会话闲置）+ 动作结果（固化 / 清理 / 回收 / 保留 / 卡死 / 异常 / 待合并清单）。报告 SHALL 作为证据留存，不随会话删除而丢失。

#### Scenario: 治理后产出报告

- **WHEN** 一次治理结束（完成或异常停止）
- **THEN** skill SHALL 将总览与动作结果写入 `dev-notes/governance/<YYYYmmdd-HHMMSS>.md` 并告知位置

#### Scenario: 报告独立于被删会话

- **WHEN** 治理回收了会话且报告已落盘
- **THEN** 报告 SHALL 独立于被删会话存在，可事后查阅
