## 1. 立准入闸门元规则

- [x] 1.1 `AGENTS.md` §六 新增「规范事实纪律」条目：规范正文只收约定性规则与已核实事实断言；未核实断言不得作规则，确需保留降为带「未验证」标注的示例；易变值走 `./agents-defaults.yaml`；环境相关示例标平台，验证：条目与 `norm-layer-model` 新增需求一致

## 2. 存疑项核实与清理

- [x] 2.1 核实 `AGENTS-openspec.md:71` 的「openspec v1.7 论断」（查本机 CLI / 官方 changelog）：属实则补出处，否则删除版本论断、只留可执行指令，验证：该行不再有无出处的外部事实断言
- [x] 2.2 核实 `AGENTS-java-spring-cloud.md:147-148` 的 `health-check-interval/timeout`（查 spring-cloud-alibaba 文档）：属实则保留并注来源，否则删键名、只留「须配置健康检查」原则，验证：无未核实配置键
- [x] 2.3 `AGENTS-feishu.md` 的 lark-cli 具体命令：只保留最小固定命令，其余改为「参见 `lark-cli --help` / `lark-cli skills list`」，验证：不再硬编码未核实子命令
- [x] 2.4 核实 `AGENTS-ts.md`/`AGENTS-ts-vue.md` 的「bun test 覆盖 Vue 组件」（查 bun 文档）：属实则保留，否则为 Vue 场景加测试例外，验证：测试要求与工具能力一致
- [x] 2.5 `AGENTS-go.md:236` 的 heredoc 初始化命令：标注「仅 Unix shell 示例」或改为平台无关描述，验证：环境示例有平台标注

## 3. 确凿硬错修正

- [x] 3.1 `AGENTS-java.md` 章号错位：`## 六` 下的 `### 7.x` 改 `### 6.x`，`## 七` 下的 `### 8.x` 改 `### 7.x`，验证：章号与子节号一致
- [x] 3.2 `AGENTS-java.md`/`AGENTS-java-spring-cloud.md` 的 VO 术语统一：区分 Value Object（不可变值对象）与 View Object（展示/聚合结果），验证：两文件不再同名异义
- [x] 3.3 `AGENTS-java-spring-cloud.md` 校验异常处理器：改捕获 `MethodArgumentNotValidException` / `ConstraintViolationException` 并提取字段错误，验证：示例能覆盖 `@Valid` 失败
- [x] 3.4 `AGENTS-java-spring-cloud.md` 多模块初始化命令：改为能生成多模块的方式（或注明前提），验证：命令与「多模块」目标一致
- [x] 3.5 `AGENTS-java-spring-cloud.md` `bootstrap.yml` 模板：改用 `application.yml` + `spring.config.import` 或注明所需 bootstrap starter 前提，验证：模板在现行 Spring Cloud 下可用
- [x] 3.6 `AGENTS-go.md:39` 命令表语句补全为「禁止以第三方测试框架替代 `go test`」，验证：语句完整可读
- [x] 3.7 `AGENTS-ts-vue.md` composable 文件名统一为 kebab-case（目录树 / 条款 / 示例三处一致），验证：无 camelCase 文件名残留
- [x] 3.8 `AGENTS-feishu.md:5` 的「CRITICAL」改为中文（如「重要」），验证：无中英夹杂

## 4. 校验机制

- [x] 4.1 扩展 `.githooks/check-spec-consistency.sh`：新增可机器判定项——中英夹杂词表（如 `CRITICAL`）、章节号连续性（`## 六` 下不得出现 `### 7.x`）、环境示例平台标注提示，验证：`test-check-spec-consistency.sh` 通过且新增用例被覆盖

## 5. 校验与收尾

- [x] 5.1 运行 `openspec validate harden-norm-content --strict`，验证：无 ERROR
- [x] 5.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别 `OK` 与全部通过
- [x] 5.3 扫描确认：① 8 条硬错均消除；② 存疑项均「已核实 / 已标未验证 / 已删」；③ 规范正文无未核实硬断言
