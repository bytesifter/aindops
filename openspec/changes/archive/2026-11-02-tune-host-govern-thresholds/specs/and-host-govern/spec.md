# Spec Delta

## ADDED Requirements

### Requirement: 年龄门的全局默认与条目覆盖纪律

有效年龄天数 SHALL 由条目参数列的正整数覆盖全局 `age_days`；参数列为 `-` 时取全局值。全局值是**机器级默认**，SHALL NOT 被当作某一类对象的固有保留期；保留价值高于全局值的条目（崩溃转储、错误报告等诊断材料）SHALL 在参数列显式声明不小于其保留价值的天数，SHALL NOT 依赖全局默认。

#### Scenario: 全局值变更传导到默认条目

- **WHEN** 条目参数列为 `-`，且全局 `age_days` 由 14 改为 7
- **THEN** 该条目本轮有效年龄天数 SHALL 为 7 天

#### Scenario: 显式声明不被全局值压缩

- **WHEN** 条目参数列声明为 30、60 或 90，而全局 `age_days` 为 7
- **THEN** 该条目本轮有效年龄天数 SHALL 保持条目声明值，SHALL NOT 取全局值

#### Scenario: 诊断材料不依赖全局默认

- **WHEN** catalog 含崩溃转储与 Windows 错误报告条目
- **THEN** 这两条参数列 SHALL 为正整数天数，SHALL NOT 为 `-`

#### Scenario: 目录文案与实际机制一致

- **WHEN** 某条目声明 `file-sweep`
- **THEN** 其备注 SHALL 描述逐文件判定语义，SHALL NOT 描述整树最大写入时间语义

### Requirement: 清理预算的双阶段语义

`subtree_seconds` SHALL 同时且**分别**约束逐文件清理的计数遍历与删除遍历：两阶段各自从零计时，单目标名义最坏耗时为该值的两倍。声明值 SHALL 足以覆盖一次完整积压清理所需的删除耗时，SHALL NOT 使积压清理由「一轮完成」退化为「多轮反复」。

#### Scenario: 两阶段各自计时

- **WHEN** 单个 `file-sweep` 目标进入清理流程
- **THEN** 计数遍历与删除遍历 SHALL 各自从零开始计时，各自不超过 `subtree_seconds`

#### Scenario: 积压一轮清完

- **WHEN** 目标内已过年龄门的文件总量按实测删除吞吐换算的耗时不超过 `subtree_seconds`
- **THEN** 该目标本轮 SHALL 完成全部可删文件的删除，状态记 `deleted`，SHALL NOT 停在 `partial`

#### Scenario: 触达预算不记为整体完成

- **WHEN** 删除遍历触达 `subtree_seconds` 而队列仍有待处理目录
- **THEN** 结果 SHALL 说明触达墙钟上限，SHALL NOT 把未处理的剩余文件记成已删除或已完成
