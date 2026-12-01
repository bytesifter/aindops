# Spec Delta：product-identity

## Purpose

定义产品身份与命名契约：产品名与展开式、首屏定义句、五环主语与运营环对象边界、载体命名面（包名 / 声明文件 / 环境变量 / 主目录）及旧名兼容窗口，使「这个产品是谁、环围着谁转、载体叫什么」有唯一可判定答案。

## ADDED Requirements

### Requirement: 产品名与展开式

产品名 SHALL 为 `AINDops`（路径 / 标识等机器面用全小写 `aindops`，环境变量用全大写 `AINDOPS` 前缀），展开式 SHALL 为 `AI Native DevOps`；CLI 命令名 SHALL 保持 `and`，skill 前缀 SHALL 保持 `and-`，均不随产品更名迁移。

#### Scenario: 命名面一致

- **WHEN** 检查任一活跃面（README / docs / norms / skills 文本 / cli / deploy / templates / 根 AGENTS.md / openspec/config.yaml context）中的产品自称
- **THEN** 产品名写作 `AINDops`，不存在把命令 `and` 或 `and-` 前缀改名的迁移要求

#### Scenario: 展开式显式化

- **WHEN** 读者查阅产品名来源
- **THEN** `AINDops` 与展开式 `AI Native DevOps` 一一对应（A=AI，I=? 逐字母可指认），不再存在无书面记载的隐式缩写

### Requirement: 首屏定义句

README 与 charter §一 的首屏定义句 SHALL 为：「AINDops 把团队的研发规范和 AI 执行能力装进项目，让产品迭代从需求跑到交付。」；「可判定」「闭环」等内部判据词 SHALL NOT 出现在首屏定义句（保留在 charter 判据面）。

#### Scenario: 首屏可读

- **WHEN** 打开仓库 README 或 charter §一
- **THEN** 首屏定义句与上述文本一致，且不含「闭环」「可判定」字样

### Requirement: 五环主语与运营环对象

五环（定义 / 实现 / 环境 / 发布 / 运营）的主语 SHALL 为 AINDops 自身的产品生命周期；其他产品通过借用环能力跑自己的迭代；运营环的对象 SHALL 恒为 AINDops 在所有安装处（含自举仓）的使用行为——安装实例、使用行为、使用成本、使用事故、使用反馈；宿主产品自身的线上运营 SHALL 为范围外。

#### Scenario: 运营环归属判定

- **WHEN** 在任一安装仓（含目标产品仓）触发运营环
- **THEN** 其观测对象是该安装处 AINDops 的使用事实，回流 AINDops 定义环，而不是宿主产品自身的监控 / 告警 / 用户反馈

#### Scenario: 能力借用不改变环主语

- **WHEN** 目标产品借用定义 / 实现 / 环境 / 发布能力跑自己的迭代
- **THEN** 环的归属仍是 AINDops 生命周期，被借用的只有能力（流程 / 入口 / 引擎）

### Requirement: 载体命名与旧名兼容

载体命名 SHALL 迁移为：npm 包 `@aindops/cli`、声明文件 `aindops.yaml`、环境变量前缀 `AINDOPS_`（`ANDOPS_REPO` → `AINDOPS_REPO`）、主目录 `~/.aindops`；迁移版本 SHALL 读兼容旧名（`andops.yaml` / `ANDOPS_REPO` / `~/.andops`）并输出迁移告警，且所有写路径 SHALL 只使用新名。

#### Scenario: 旧声明文件读兼容

- **WHEN** 安装处仅存在旧名 `andops.yaml` 且已升级到迁移版本
- **THEN** 声明被正常读取并输出一次迁移告警；新建 / 回写声明时只产生 `aindops.yaml`

#### Scenario: 旧环境变量读兼容

- **WHEN** 执行环境仅设置旧变量 `ANDOPS_REPO`
- **THEN** 取值生效并输出迁移告警；新变量 `AINDOPS_REPO` 优先于旧变量

### Requirement: 主目录守恒迁移

`~/.andops` → `~/.aindops` 的迁移 SHALL 做守恒核对（迁移前后文件数与字节数一致）并留痕；核对不通过 SHALL 保留旧目录并回退读兼容，SHALL NOT 丢弃任何原始件。

#### Scenario: 迁移守恒

- **WHEN** 执行主目录迁移
- **THEN** 迁移前后文件数与字节数一致且留痕；原始证据件（如外置 evidence）在新根下可达

### Requirement: 历史面豁免

历史面文本 SHALL NOT 随本更名回改：`dev-notes/`、`openspec/changes/archive/`、`articles/` 存量保持原名原样；活跃面的旧名残留 SHALL 被静态守卫报出（豁免清单 = 历史面 + 兼容读代码 + 保留面 `and` / `and-`）。

#### Scenario: 活跃面零残留

- **WHEN** 对活跃面（豁免清单之外）执行旧名扫描
- **THEN** 零命中；历史面中的 `AndOps` / `andops` 原样保留且不报红
