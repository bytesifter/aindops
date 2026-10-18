# Spec Delta

## MODIFIED Requirements

### Requirement: buildkit GC 策略自管理

`and-machine-manage` 的供给（`provision`）SHALL 为构建组件写入 GC 策略（用量上限与保留龄期），使构建缓存自管理收敛；策略值以机器声明面为准，**缺省值 SHALL 取自 `norms/agents-defaults.yaml` 的 `machine` 段**（本 requirement 不再内联具体数值）。策略的应用 [必须] 幂等。

#### Scenario: 供给写入 GC 策略

- **WHEN** 机器域供给（`provision`）执行
- **THEN** skill SHALL 写入构建组件的 GC 策略（上限 / 龄期），使其无需人工即可收敛缓存占用

#### Scenario: 就绪判定不改配置

- **WHEN** 机器域就绪判定（`check`）执行
- **THEN** skill SHALL 只判定与提示，SHALL NOT 修改 GC 策略配置

#### Scenario: 缺省值来自规范默认值

- **WHEN** 机器声明面未声明 GC 策略（上限 / 龄期），且执行机器域供给
- **THEN** skill SHALL 以 `norms/agents-defaults.yaml` 的 `machine` 段为准写入策略，SHALL NOT 依赖本 spec 或其他位置内联的数值

#### Scenario: 机器声明面覆盖默认值

- **WHEN** 机器声明面声明了 GC 策略（上限 / 龄期）
- **THEN** skill SHALL 以该声明为准写入，覆盖规范默认值
