## ADDED Requirements

### Requirement: 共享通用与语言方言分离

跨语言通用的代码规范（命名原则、常量与魔法数字、错误处理、文档注释原则、测试、避免过度嵌套、日志等）SHALL 归 `AGENTS-code.md`。各语言规范文件 SHALL 只保留该语言特有内容（工具链、语法生态、语言专属约定），通用部分 SHALL 以指针引用 `AGENTS-code.md`，SHALL NOT 复述其正文。

#### Scenario: 通用规范单一权威

- **WHEN** 需要修改某条跨语言通用代码规范
- **THEN** 仅修改 `AGENTS-code.md` 一处即可生效，各语言文件无需改动

#### Scenario: 语言文件不复述通用段

- **WHEN** 某语言规范文件包含跨语言通用规则的正文
- **THEN** 该正文 SHALL 改为指向 `./AGENTS-code.md` 的指针

#### Scenario: 语言文件保有方言

- **WHEN** 内容为该语言特有（如 Java 的 DDD、TS 的 strict、Go 的并发）
- **THEN** 该内容 SHALL 保留在对应语言规范文件中，SHALL NOT 上提到 `AGENTS-code.md`
