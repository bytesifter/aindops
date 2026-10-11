# Spec Delta

## MODIFIED Requirements

### Requirement: 统一读取契约

需要 POSIX shell 的 skill SHALL 读取执行环境声明并按其命令执行；[禁止] 各自按名（如裸 `bash`）探测或假定本机 shell。

#### Scenario: skill 读声明而非自探

- **WHEN** 某 skill 需要运行一段 POSIX 脚本
- **THEN** 它 SHALL 使用声明面给出的命令，[禁止] 自行按名解析 shell

#### Scenario: 探测收敛到单一处

- **WHEN** 需要发现 / 确认本机可用的 POSIX shell
- **THEN** 该探测 SHALL 仅发生在 `and-readiness`（配置层），[禁止] 散落在各 skill
