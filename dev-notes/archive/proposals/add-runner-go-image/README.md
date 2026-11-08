# 迭代技术方案：add-runner-go-image

> 迭代 `add-runner-go-image` 的方案总览（决策摘要）。细化契约在落地层
> `openspec/changes/<change>/design.md`，本文件承载迭代级决策与理由（权威）。

## 决策摘要

| # | 决策 | 理由（为什么不是备选） | 服务需求 |
|---|------|------------------------|----------|
| D1 | 能力单元选择以 `capabilities.tsv` 声明驱动，选择集 = 指名单元 ∪ `pre` 闭包，risk 档（`env`）保留人工确认门 | 101 测试机修复被机主闸门 HOLD 的教训：全量路径会无条件 `mt_reset_k8s`；窄路径必须能只跑 `ensure-runner-images`。备选「新增独立子命令」会复制闭包逻辑，弃 | R-1 |
| D2 | runner 镜像版本从 `cli/.../toolchain.go` 单点派生，落 `norms/agents-defaults.yaml` machine 段六键（三栈 base / image） | 镜像 tag = 语言版本，双处维护必然漂移；备选「入口侧自派生」违反 §十 机器半归属，弃 | R-2 |
| D3 | go 栈基座取 `golang:1.27`（无 `slim` 变体），go 段构建走 GOPROXY 不装 golang | go 官方镜像不存在 `*-slim` tag（对照实测 403）；基座即版本，避免双 tag | R-2 |
| D4 | 规范层归属取**附着式**：runner = 平台服务层的平台件，不动 §2.1 五层模型；规则正文留在 `machine-standards.md` §4.14，规范层只落归属 + 指针 | 只有一个非服务平台件时改模型属过度设计（§六.8 Q2 代价判据）；备选「二分改三分」弃，待第二个平台件出现再评估 | R-3 |
| D5 | 跨域依赖登记在 §二.2（写权域）：入口测试 Job 对机器域平台件为**只读消费**，缺失处置归机器域、入口只报不就绪 | 依赖关系属「域与域之间」，与 §八 制品分类正交；写进 §三 会把机器域责任混进入口契约，弃 | R-3 |
| D6 | 「应用构建基座」统一写「基础镜像」，`base 镜像` 入 `norms/retired-names.yaml` 词级旧名台账 | 活跃面多数已是中文写法（skills 五文件）；词级台账有标题级 / 文件名级先例，机械拦回潮而非靠审计记忆 | R-4 |

## 影响面

- `skills/and-machine-manage`（能力选择 + runner 供给 + 就绪判定）、`norms/`（§二.2 / §八 / §十 / glossary / defaults / 台账）、`.opencode/skills/` 运行期副本逐字同步。
- 入口 `deploy/deploy.sh` **不改**（本迭代不触碰入口枚举；R-2 的入口消费面走既有 `RUNNER_*_IMAGE` env 注入，go 栈暂无消费者）。

## 相关文档

- 迭代需求：`../../requirements/add-runner-go-image/README.md`
- 测试计划：`../../test-plans/add-runner-go-image/README.md`
- 落地层：`openspec/changes/add-capability-unit-selection/`、`openspec/changes/add-runner-go-image/`、`openspec/changes/align-runner-image-ownership/`、`openspec/changes/unify-base-image-naming/`
