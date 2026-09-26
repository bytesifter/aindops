## Why

`audit-norms` 审计出 3 类待收尾问题（③ 3 项、④ 1 项、⑤ 1 项）。其中 `③b`（`docs`/`notebook`/`project` 的结构树未进配置）是既有要求「默认值与规范分离」的未执行项——树是"默认值"，应集中配置；其余为内容一致性小修。`③c` 经复核为**层叠非重复**（Spring Cloud 项目本就同时加载 Java 与 Spring Cloud 两层，无规则被写两遍），不改。

## What Changes

- **③b 结构进配置**：`agents-defaults.yaml` 增 `layout.docs` / `layout.notebook` / `layout.monorepo`；`AGENTS-docs.md` / `AGENTS-notebook.md` / `AGENTS-project.md` 删除目录树，改为指针「结构见 `./agents-defaults.yaml`」；**模态（必建 / 条件）与命名规则保留为规范文字**（不再画树）。
- **③a 去重**：`AGENTS-ts.md` 合并 §4.2「命令规范」与 §4.6「命令对比表」为一张命令表。
- **④ 修矛盾**：`AGENTS-notebook.md`「禁止在根目录散落 `.md`」加例外「（`README.md` 目录索引除外）」。
- **⑤ 修措辞**：`AGENTS-go.md` 划清「禁止第三方**构建**工具；静态检查可用 `golangci-lint`」。
- **③c 记录不改**：`AGENTS-java.md` §6.3（Spring Boot）与 `AGENTS-java-spring-cloud.md` 判为层叠，保留不动。

## Capabilities

（无——纯内容整理 / 合规，既有 `norm-layer-model`「默认值与规范分离」「主题单一权威」要求已覆盖，无 spec 行为变化）

## Impact

- 修改文件：`agents-defaults.yaml`、`AGENTS-docs.md`、`AGENTS-notebook.md`、`AGENTS-project.md`、`AGENTS-ts.md`、`AGENTS-go.md`
- 不修改主 spec（`skip_specs`）
- 不修改任何代码
