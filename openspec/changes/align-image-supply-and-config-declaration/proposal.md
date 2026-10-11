# Proposal

## Why

本轮对「镜像 / 网络 / 配置」三件事的现状审计，暴露出一串互为因果的结构性不一致：

- **镜像供给无单一权威**：镜像源键散落在多个脚本默认值（`DOCKER_MIRROR`×2、`K8S_IMAGE_MIRROR`×3）与项目 Dockerfile 硬编码，改一处漏一处。
- **运行期仍依赖公网**：CRI 沙箱镜像（`sandbox_image`）与若干运行期镜像未指向本地 registry —— 本机已有本地副本却仍去公网现拉，「初始化后零公网」不成立。
- **构建期仍出公网**：`configure-buildkit.sh` 未写 `[registry.*]` —— 自建 registry 为 plain HTTP，构建期 `FROM <REGISTRY>/…` 会按 HTTPS 解析失败。
- **本地命名空间三套并存**：k8s 组件在 `library/`、应用镜像在顶层、测试镜像又在 `library/`，且 `REGISTRY_REPO` 语义空洞。
- **零公网原则未入规范**：其他项目实现 `deploy/` 时无据可依，规范会像既有「镜像优先只覆盖 Java」那样腐烂。

这些问题共同构成「环境不稳、且其他项目无法对齐」的根因，需一次性对齐。

> `and-doctor` → `and-readiness` 的重画（诊断器）**不属本 change**，归 change `recast-and-doctor-into-and-readiness`。

## What Changes

- **规范新增「镜像与出网」不变量**（`norms/AGENTS-deploy.md` 新增节 + `§三` 入口契约扩 + `norms/AGENTS-code.md` 各生态取值）：初始化完成后，**镜像依赖**（运行期 pod 拉取 + 构建期 base 拉取）[必须]只指向**本地 registry**；**构建期包依赖** [必须]走加速镜像源 / 代理（[禁止] 默认直连官方源）；入口 `warm` 覆盖**镜像清单全集**、就绪面可判「本地 registry ⊇ 清单」；镜像引用 [必须] 不可变 tag（[禁止] `latest`）；变更镜像源 [必须] 连带重锁。
- **规范定义项目级声明 `deploy/project.yaml`**（`AGENTS-deploy.md`）：位置 / 名 / 格式（YAML）/ 键（首键 = 镜像命名空间）/ 消费者 —— 供入口与 skill 判「项目制品归属」。
- **`and-machine` 镜像供给口径**：本地 registry 为运行期镜像唯一来源；机器镜像本地名 = `<REGISTRY>/<规范路径>`（源域换成 `<REGISTRY>`）；CRI 沙箱镜像 `sandbox_image` 指向本地 registry；**构建期 `buildkit` 配 `[registry."<REGISTRY>"] http = true`**；**退役 `REGISTRY_REPO`**。
- **`andops-cli` 项目声明面**：`andops.yaml` 模板**去 `active`** —— 当前机器指针唯一归 `.opencode/machines/active`。
- **BREAKING（语义）**：`REGISTRY_REPO` 退役；机器镜像本地命名空间变更。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `and-machine`: 镜像供给口径（本地 registry 唯一来源 / 本地命名 `<REGISTRY>/<规范路径>` / CRI 沙箱镜像指向本地 / **构建期 buildkit 本地 registry 配置** / 退役 `REGISTRY_REPO`）。
- `andops-cli`: 项目声明面 scaffold 模板去 `active`（机器指针归 `.opencode/machines/active`）。

## Impact

- **规范**：`norms/AGENTS-deploy.md`（新增「镜像与出网」节 + `§三` 入口契约扩 + `deploy/project.yaml` 定义）、`norms/AGENTS-code.md`（各生态镜像源取值）。
- **skill**：`skills/and-machine/`（`scripts/provision/configure-runtime.sh` / `configure-k8s.sh` / **`configure-buildkit.sh`** / `lib/baseline.env` / `lib/common.sh` / `references/machine-standards.md` / `SKILL.md`）；`.opencode/` 副本同步。
- **CLI**：`cli/templates/andops.yaml.template`（去 `active`）；`cli/src/opencode.ts`（涉机器指针者）。
- **spec**：`openspec/specs/{and-machine,andops-cli}`。
- **外仓（myagent，配套 change，非本 change 范围）**：Dockerfile `FROM` 参数化 + 入口 `warm`（镜像进项目命名空间）+ helm 镜像前缀（pgvector / redis）+ 包依赖加速源 + `deploy/project.yaml` 落位 + `migrate-myagent-deploy-entry` 落地。
- **非目标**：`and-doctor` → `and-readiness` 的重画归 change `recast-and-doctor-into-and-readiness`；不实施外仓（myagent）改动；不改生产部署；不引入机器→项目程序化通道。
