## Context

动机见 `proposal.md` - Why。来源：`audit-norms` 对规范体系的审计报告（③ 边界与重复 3 项、④ 内部一致性 1 项、⑤ 可执行性 1 项）。承接 B5a（语言结构进配置）与 §六.5「默认值分离」。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 把 `docs`/`notebook`/`monorepo` 三处结构树移入 `agents-defaults.yaml`
- 消除 `AGENTS-ts.md` 命令表重复
- 修 `AGENTS-notebook.md` 根目录 `.md` 矛盾
- 修 `AGENTS-go.md` 构建 / 检查措辞

**Non-Goals:**
- 不改 `AGENTS-java.md` §6.3（③c 判为层叠非重复）
- 不改语言结构（B5a 已完成）
- 不改任何代码

## Decisions

### 决策1：三处结构树进配置，模态规则留规范

**选择**：`agents-defaults.yaml` 增 `layout.docs` / `layout.notebook` / `layout.monorepo`；三个规范删树，改为指针。**必建 / 条件模态（如 `docs/` 与 `getting-started/` 无条件必建）与命名规则保留为规范文字**。

**理由**：树是「默认值」（可因项目调整），规则是「约定」；分离后规范不画树、保留强制力。与 B5a 处理语言结构同构。

**替代方案**：判三处树为规则、不动（早前曾议）——用户明确「是默认值，需要搬」，采纳搬迁。

### 决策2：③c 判为层叠非重复，不动

**选择**：`AGENTS-java.md` §6.3（Spring Boot：Starters / Actuator / 约定优于配置）与 `AGENTS-java-spring-cloud.md` 保留不变。

**理由**：两者是不同层——Spring Boot 是 Java 侧通用、Spring Cloud 是其上的微服务专项；Spring Cloud 项目同时加载两层，**没有任何一条规则被两处重复陈述**。属正常分层，非 ③「同主题多处定义」。

### 决策3：ts 命令表合并为一张

**选择**：`AGENTS-ts.md` §4.2「命令规范」与 §4.6「命令对比表」合并为一张表，保留"正确 / 错误命令"列。

**理由**：两张表内容重叠（含"运行测试 / 运行 TypeScript"），违反 §六.7「主题单一权威」。

### 决策4：notebook 根目录 `.md` 加例外

**选择**：`AGENTS-notebook.md` 规则改为「根目录[必须]只放子目录和配置文件，[禁止]在根目录散落 `.md` 文件（`README.md` 目录索引除外）」。

**理由**：消除文件内 ②（树含 README.md）与规则的自相矛盾。

### 决策5：go 措辞划清构建 / 检查

**选择**：`AGENTS-go.md` §一 改为「禁止使用第三方**构建**工具；**静态检查**可用 `golangci-lint`」。

**理由**："构建工具"与"静态检查工具"概念不同；原措辞过绝对，易被读成"禁 golangci-lint"，与 §4.2 推荐冲突。

## Risks / Trade-offs

- [移树后规范"必建"规则与配置树可能不一致] → 规范保留"哪些必建"的文字，配置只放结构；指针明确
- [配置增大] → 三处树稳定，一次性搬入，可接受
- [ts 合并丢信息] → 合并时保留两表所有行的并集

## Migration Plan

- apply：改 `agents-defaults.yaml` → 三个规范删树改指针 → ts 合并 → notebook / go 小修 → 校验
- 回滚：规范与配置可 git 还原
- 归档：无 spec 变更（`skip_specs`）

## Open Questions

（无）
