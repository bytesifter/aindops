# task-management

## Purpose

管理任务的添加、列出、完成与删除，并以 JSON 文件持久化；为后续截止日期（due）与过滤能力的迭代提供稳定、可验证的基线行为。

## Requirements

### Requirement: 新增任务
系统 SHALL 为每个新任务分配递增且唯一的 id，并持久化到 JSON 存储。

#### Scenario: 新增任务
- **WHEN** 用户执行 `taskq add "买牛奶"`
- **THEN** 存储中出现 id 唯一、done 为 false 的新任务，命令退出码为 0

### Requirement: 列出任务
系统 SHALL 以表格或 JSON 输出当前全部任务。

#### Scenario: JSON 列出
- **WHEN** 用户执行 `taskq list --json`
- **THEN** 输出为包含 tasks 数组的 JSON，每项含 id、text、done

#### Scenario: 空列表
- **WHEN** 存储中没有任务且用户执行 `taskq list`
- **THEN** 输出「没有任务」，退出码为 0

### Requirement: 标记完成
系统 SHALL 按 id 将任务标记为完成，id 不存在时返回非零退出码。

#### Scenario: 完成任务
- **WHEN** 用户执行 `taskq done 1` 且任务 1 存在
- **THEN** 任务 1 的 done 变为 true，退出码为 0

#### Scenario: 完成不存在的任务
- **WHEN** 用户执行 `taskq done 9` 且任务 9 不存在
- **THEN** 命令返回非零退出码并输出错误信息

### Requirement: 删除任务
系统 SHALL 按 id 删除任务，id 不存在时返回非零退出码。

#### Scenario: 删除任务
- **WHEN** 用户执行 `taskq remove 1` 且任务 1 存在
- **THEN** 任务 1 从存储中移除，退出码为 0

### Requirement: 旧数据兼容
系统 SHALL 在读取缺少 version 或 next_id 的旧 JSON 存储时补全默认值并继续工作。

#### Scenario: 读取旧存储
- **WHEN** 存储文件仅含 tasks 数组
- **THEN** 命令正常工作，新增任务分配的 id 大于已有最大 id
