# Spec Delta

## MODIFIED Requirements

### Requirement: 作用对象（宽诊断）

`and-readiness` 的作用对象 SHALL 覆盖当前项目的**五个面**：**配置**（`.opencode` 声明 + 机器层面 `machines/` + 项目层面 `deploy/` 配置与项目级声明）、**skill**（工具面 / 漂移）、**机器**（**环境就绪**：经入口就绪读面 `check --json` 观测；机器底座就绪的权威归 `and-machine`，本 skill 只读不判）、**项目实现**（入口契约的**可观测形态**：入口存在、标准动词具备、就绪读面形态）、**制品**（镜像清单齐备性与命名）。诊断 SHALL 为**只读**。

#### Scenario: 五面诊断

- **WHEN** 执行 `and-readiness` 自检
- **THEN** 输出涵盖配置 / skill / 机器 / 项目实现 / 制品五面，各自判绿 / 红 / 跳过 + 原因

#### Scenario: 诊断只读

- **WHEN** 诊断机器或项目实现
- **THEN** `and-readiness` SHALL NOT 写机器、SHALL NOT 改实现
