# Spec Delta

## MODIFIED Requirements

### Requirement: 外部入口基域名的泛解析供给

供给 SHALL 在目标机生成外部入口的泛解析配置：`*.<基域名>` -> 本机地址，使该机全部项目与分支的环境名（`host = <ns>.<基域名>`）在配置层可按名寻址，且新增分支 / 项目不改配置。基域名 SHALL 为**由 `HOST` 派生的地址型值**（`<HOST>.nip.io`）；[禁止] 作为独立键在机器声明面声明，[禁止] 由项目声明面（`deploy/envs/`）提供。保障边界止于**配置就位**：解析服务运行态与解析结果降为 advisory。

#### Scenario: 泛解析覆盖该机全部环境名

- **WHEN** 目标机已供给
- **THEN** 解析配置 SHALL 含 `*.<基域名>` -> 本机地址，任取该机一个环境名 `<ns>.<基域名>` 均无需逐条记录
- **AND** 新增分支 / 项目不改变解析配置

#### Scenario: 基域名缺声明即报告

- **WHEN** 机器声明面缺 `HOST`（基域名由 `HOST` 派生，无 `HOST` 即无法派生）
- **THEN** 供给与就绪判定 [必须] 报告缺失
- **AND** [禁止] 回落到项目声明面值或内置默认值

#### Scenario: 禁止另行声明基域名

- **WHEN** 机器声明面出现独立键 `BASE_DOMAIN`
- **THEN** 供给与就绪判定 SHALL 报告该键已退役（基域名由 `HOST` 派生）
- **AND** [禁止] 采用该声明值覆盖派生结果

#### Scenario: 供给幂等

- **WHEN** 对同一目标机重复执行供给
- **THEN** 解析配置不重复、不覆盖既有无关记录
- **AND** 就绪判定仍通过（以配置内容一致为准）

#### Scenario: 供给只写机器域

- **WHEN** 供给执行
- **THEN** 只写机器域对象
- **AND** [禁止] 写项目声明面（`deploy/envs/`）或应用运行态对象

#### Scenario: 解析结果属基础设施

- **WHEN** 解析配置已就位，但客户机所在网络无法解析或不可达
- **THEN** 机器供给与就绪判定 SHALL 仍以「配置就位」通过
- **AND** 解析探测结果 SHALL 仅作 advisory 输出，SHALL NOT 改变就绪结论

#### Scenario: 验收以配置内容为准

- **WHEN** 校验泛解析供给
- **THEN** 判据 SHALL 是配置内容一致（`*.<基域名>` -> 本机地址）
- **AND** 服务运行态与 `getent` / `dig` 解析结果 SHALL 仅作 advisory，SHALL NOT 改变就绪结论

## ADDED Requirements

### Requirement: 机器寻址清单与派生一致性

供给 SHALL 在目标机固定路径发布**机器寻址清单**（含 `host` 与由 `HOST` 派生的 `base_domain`），作为机器对自身已供给配置的只读观测；[禁止] 人工另填清单内容。供给与就绪判定 SHALL 校验清单存在且 `base_domain = <HOST>.nip.io`；清单缺位或与派生值不一致 SHALL 非零退出，原因 [必须] 同时给出清单值与派生值。

#### Scenario: 清单随供给发布

- **WHEN** 泛解析供给完成
- **THEN** 目标机固定路径 SHALL 存在寻址清单，`host` 等于机器面 `HOST`、`base_domain` 等于 `<HOST>.nip.io`

#### Scenario: 清单缺位 fail-closed

- **WHEN** 目标机未发布寻址清单（未重新供给）
- **THEN** 供给后的就绪判定 SHALL 非零退出并给出可操作原因
- **AND** [禁止] 降级为 advisory 或静默通过

#### Scenario: 清单与派生值不一致

- **WHEN** 清单 `base_domain` 与 `<HOST>.nip.io` 不一致
- **THEN** 就绪判定 SHALL 非零退出
- **AND** 原因 SHALL 同时含清单值与派生值

#### Scenario: 清单不得成为第二份真相

- **WHEN** 校验清单内容
- **THEN** 清单 `base_domain` SHALL 与同次供给写入的解析映射逐字一致
- **AND** 不一致 SHALL 视为供给失败，SHALL NOT 以清单为准

## REMOVED Requirements

### Requirement: 外部入口基域名的自指一致性

**Reason**：基域名改为由 `HOST` 派生后，`BASE_DOMAIN` 恒等于 `<HOST>.nip.io`，原「所编码地址 [必须] 等于 `HOST`」约束恒真，不再可被违反。

**Migration**：由 ADDED「机器寻址清单与派生一致性」承接——核对对象从「声明值自指」变为「机器清单 vs 派生值」；失配仍非零退出并同时给出两个值。
