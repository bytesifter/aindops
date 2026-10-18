# Proposal

## Why

三个具体缺陷指向同一个根因：规范把「机器 / 层 / 域 / 面 / 输入」当成一个维度使用，导致归属互相推诿。

1. **配置归属冲突**：`readiness-standards.md` §四 禁止机器作用域键进入 `deploy/envs/`，`AGENTS-deploy.md` §九 第二刀却允许「双方都出现 → 各自定义」。`BASE_DOMAIN` / `HOST` 这类键因此可能被入口与机器侧同时声明，双方都可指认对方错位。
2. **读面契约缺键名**：`AGENTS-deploy.md` §三 只以散文要求 `check --json` 含 reason、暴露 host；JSON 顶层键没有名字。`and-env-ready` 已在 `check.sh` 里硬编码解析 `overall`，跨仓缝实际只有一个隐式键。
3. **规范越界管基础设施**：`AGENTS-deploy.md` §4.1 与 `machine-standards.md` §4.10 把 `*.<基域名>` 的解析结果作为机器就绪判据。DNS 解析与网络可达属基础设施结果，不是实现交付物；机器供给只能保证「配置写对、服务启用」，不能保证「网络通」。

根因不是三条孤立规则，而是缺少一张共享坐标：现有文件同时使用「机器域 / 机器层 / 机器面 / 机器（输入）」四个词，指四样不同的东西。

## What Changes

- **建立五维坐标**：D1 实体层级（主机 / 平台服务 / 项目 / 环境 / 应用）、D2 写权归属、D3 观测面、D4 参数来源、D5 保障边界。`AGENTS-deploy.md` §二 定义 D1/D2，§九 定义 D4，§一 定义 D5；`readiness-standards.md` §二 声明 D3 五面是观测面，不是实体层级；`AGENTS-glossary.md` 加五维索引词条。
- **#3 范围收口**：`AGENTS-deploy.md` §一 加「外部入口可访问性」保障边界；§4.1 与 `machine-standards.md` §4.10 改成「配置在界内、解析结果在界外」；`addressing_ready` 判据从 `getent` 解析成功改为配置内容一致；解析探测降为 advisory。
- **#1 归属收口**：机器作用域键只在机器声明面；入口需要时以运行时参数接收；`AGENTS-deploy.md` §九 的「双方都出现 → 各自定义」限定为非机器作用域键（如 `namespace`）。
- **#2 读面契约**：`AGENTS-deploy.md` §三 为 `check --json` 定义三个顶层键 `overall` / `reason` / `host`；`and-env-ready` 的消费与下游入口同步。
- **术语清词**：`机器层` → `机器声明面`（声明位置）；`机器域` 保留为 D2 写权域；`机器面` 保留为 D3 观测面。`AGENTS-deploy.md` 文件名不变，标题改为「部署域规范」。
- **BREAKING**：`check --json` 新增必需顶层键；下游入口（myagent / mynewapi）未产出时，`and-env-ready` 按「执行机无法驱动入口」跳过，而不是猜。`addressing_ready` 的 PASS 语义从「解析成功」变为「配置就位」。

## Capabilities

### New Capabilities

- 无。

### Modified Capabilities

- `and-machine-manage`: 「外部入口基域名的泛解析供给」requirement 从「解析结果」收窄为「解析配置供给」；scenario 验收从「客户机可解析」改为「配置含 `*.<基域名>` → 本机地址 + 新增分支不改配置」。

## Impact

- **规范**：`norms/AGENTS-deploy.md`（§一 / §二 / §三 / §4.1 / §五 / §九 / 标题）、`norms/AGENTS-glossary.md`（五维索引词条）。
- **skill 行为正文**：`skills/and-machine-manage/references/machine-standards.md`（§三 / §4.10）、`scripts/lib/addressing.lib.sh`、`scripts/checks/check.sh`、`tests/addressing.test.sh`；`skills/and-env-ready/references/readiness-standards.md`、`scripts/checks/check.sh`；`skills/and-feature-*` 与 `skills/and-env-tidy` 的「机器层」措辞。
- **spec**：`openspec/specs/and-machine-manage/spec.md`（A4 delta）。
- **文档**：`docs/architecture/README.md`、`docs/ops-skills-manual.md`、`docs/roadmap.md` 的相关措辞。
- **下游（跨仓）**：`myagent` / `mynewapi` 的 `deploy/deploy.sh` `check --json` 产出 `overall` / `reason` / `host`；本次不改下游代码，只把契约写进规范并在验证任务里列出承接项。
- **副本**：`.opencode/skills/` 下对应副本需与 `skills/` 同步。
