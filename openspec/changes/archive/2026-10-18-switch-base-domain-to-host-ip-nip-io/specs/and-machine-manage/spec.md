# Spec Delta

## ADDED Requirements

### Requirement: 外部入口基域名的自指一致性

基域名若编码了目标机地址（以点分 IPv4 打头，如 `<HOST>.nip.io`），所编码地址 [必须] 与 `HOST` 一致。失配时，泛解析供给与就绪判定 SHALL 均非零退出，原因 [必须] 同时给出基域名与 `HOST` 两个值；[禁止] 降级为 advisory，[禁止] 静默采用其一。基域名未编码地址时本约束不生效。

#### Scenario: 地址型基域名与 HOST 一致

- **WHEN** 机器声明面 `BASE_DOMAIN=192.168.56.101.nip.io` 且 `HOST=192.168.56.101`
- **THEN** 声明守卫 SHALL 放行，供给与就绪判定按既有规则继续

#### Scenario: 地址型基域名与 HOST 失配

- **WHEN** 机器声明面 `BASE_DOMAIN=192.168.56.101.nip.io` 但 `HOST=192.168.56.102`
- **THEN** 供给与就绪判定 SHALL 均非零退出
- **AND** 原因 SHALL 同时含 `192.168.56.101.nip.io` 与 `192.168.56.102`
- **AND** 该失配 SHALL NOT 被降级为 advisory 输出

#### Scenario: 非地址形态基域名不适用

- **WHEN** 机器声明面基域名不以点分 IPv4 打头（如 `m101.lo`）
- **THEN** 本一致性约束 SHALL NOT 生效，供给与就绪判定按既有规则进行
