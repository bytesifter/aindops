# Design

## Context

动机见 `proposal.md - Why`；行为契约见 `specs/`。设计所需现状（本轮已核对源码 + 101 实况）：

- **镜像源多源无主**：`DOCKER_MIRROR`（`configure-runtime.sh:21` / `prepare-runtime.sh:17`）、`K8S_IMAGE_MIRROR`（`configure-k8s.sh:21` / `prepare-k8s.sh:17` / `prepare-monitor.sh:17`）皆为脚本默认，`am_load_machine` 不导出；项目 Dockerfile `FROM` 硬编码外部源域。
- **运行期仍出公网**：`configure-runtime.sh` 只写 `SystemdCgroup`/`config_path`，**未写** `sandbox_image` → containerd 默认去 `registry.k8s.io/pause` 现拉；机器 `DEPLOY_IMAGES` 亦未覆盖运行期镜像。
- **构建期仍出公网**：`configure-buildkit.sh:74-80` 只写 `[[worker.oci.gcpolicy]]`，**无 `[registry.*]`**（`git log` 印证从未写过）；自建 registry 为 plain HTTP，构建期 `FROM <REGISTRY>/…` 会按 HTTPS 解析失败。
- **本地命名空间三套**：k8s 组件在 `<REGISTRY>/<REGISTRY_REPO>/…`（`configure-k8s.sh` 的 `IMAGE_REPOSITORY`）、应用镜像在 `<REGISTRY>/…` 顶层（`build-images.sh:78` + helm）、测试镜像又在 `<REGISTRY>/<REGISTRY_REPO>/…`（`deploy.sh:_test_image`）。
- **机器指针双写**：规范 `§九` 定 `.opencode/machines/active`；andops 自身 `andops.yaml` 已删 `active`，但 `cli/templates/andops.yaml.template` 仍生成 `active: ""`；`deployMachinesFace` 只建 `.gitkeep`，不建 `machines/active`。
- **规范无镜像/出网节**：`norms/AGENTS-deploy.md` 九节无镜像条文；`AGENTS-code.md:103` 仅 Java/Gradle 有镜像优先。

## Goals / Non-Goals

**Goals:**

- 立「运行期零公网」不变量，并给它**可机器判定**的形态（base-definition 不变量 #2）。
- 统一本地镜像命名（模型 1 + 项目命名空间）+ 收口机器指针 + 补**运行期与构建期**镜像本地化。
- 定义项目级声明 `deploy/project.yaml`（规范）。

**Non-Goals:**

- 不改机器供给其余部分（k8s 拓扑 / 监控 / 回收档）。
- 不实施外仓（myagent）改动（Dockerfile / helm / warm / `deploy/project.yaml` 落位）。
- 不把**应用业务出网**纳入不变量（那是应用行为）。
- 不引入机器→项目程序化通道。
- 不把「包依赖」本地化（走加速源策略，非本地包仓）。
- **`and-doctor` → `and-readiness` 的重画归 change `recast-and-doctor-into-and-readiness`**（本 change 不涉 readiness）。

## Decisions

### D1 原则两条款，强度不同

- **镜像依赖 = 硬不变量**：初始化后运行期/构建期 `image pull` [必须] 由本地 registry 满足（可清单化 → 可确定性校验）。
- **构建期包依赖 = 策略义务**：每生态指明加速镜像源/代理，[禁止] 默认直连官方源（包集动态海量 → **不可**清单化，故只作配置存在性校验）。

理由：镜像集**有限可枚举**（清单位于项目文件：Dockerfile `FROM` ∪ 部署清单 `image`），包集**随提交变**、无法预先枚举 —— 强度必须区分，否则规范不可判定。备选「包依赖也本地化（本地包仓）」否决：为「零公网」自建包代理性价比低（可日后作可选增强）。

### D2 本地命名 = docker.io 形 + 项目命名空间

- `本地名 = <REGISTRY>/<路径>`：**源域换成 `<REGISTRY>`**，其余不变（模型 1）。
  - `docker.io/library/python` → `<REGISTRY>/library/python`；`registry.k8s.io/pause` → `<REGISTRY>/pause`。
- **项目应用制品**（组件 / 测试 / 运行期镜像 / **base**）→ `<REGISTRY>/<项目命名空间>/<路径>`（乙：base 亦归项目）。
- **项目命名空间**：默认**从 git remote 派生**（`git remote get-url origin | basename | 去 .git`，归一化），**可显式覆盖**；固化进 `deploy/project.yaml`，此后入口 / skill 读声明值。

理由（模型 1）：规则一句话、Dockerfile 里只出现规范名（源域只活在入口的构建参数里）→ 其他项目照抄最省心；且顺手**退役语义空洞的 `REGISTRY_REPO`**。**derive 取 git remote 而非目录名**：OpenCode worktree 目录是随机名（实测 `proud-wizard` ≠ 仓库 `myagent`）。

### D3 项目级声明 `deploy/project.yaml`（规范定义）

- **规范定义**：一个 `deploy/` 下的**项目级、env 无关、已提交、非密**声明文件，位置/名/格式/键由 `AGENTS-deploy.md` 定：`deploy/project.yaml`（YAML）；首键 = 镜像命名空间。
- 与入口 / skill 的关系：消费者读声明值判「项目制品归属」；shell 消费方可经**入口**取值（避免 shell 直接解析 YAML）。

理由：它是**项目部署事实**，与 `.opencode/`（AndOps 工具面）职责不同；「其他 skill 好判断」要求值有稳定落点。它与被删的 `deploy/.env`**不同 scope**（后者是 env 默认别名 → 第二源；本者 env 无关 → 与 `envs/<env>.env` 正交），须在规范写明以免与既有裁定打架。**（生成能力归 change B 的 `and-readiness`。）**

### D4 机器指针唯一 = `.opencode/machines/active`

- `andops.yaml` 模板**去 `active`**；当前机器指针唯一归 `.opencode/machines/active`。

理由：规范 `§九` 已定、andops 自身已对齐；模板与下游是滞后的旧形。备选「保留双读兜底」→ 保留 `common.sh` 的宽松读，但规范以 `machines/active` 为准。**（生成归 change B。）**

### D5 运行期镜像本地化 + 退役 `REGISTRY_REPO`

- `configure-runtime.sh` 写 containerd 时，把 `sandbox_image` 指向 `<REGISTRY>/<规范路径>`（tag 与 kubeadm 清单对齐）。
- k8s 组件命名去 `REGISTRY_REPO` 前缀（`IMAGE_REPOSITORY` → `<REGISTRY>`）；机器键 schema 减 `REGISTRY_REPO`。

理由：`pause` 已在本地（`prepare-k8s` 按 `kubeadm config images list` seed），却因配置未指向而运行期出公网 —— 典型「有本地副本却不用」。备选「保留 `REGISTRY_REPO`」否决：语义空洞、与模型 1 冗余。

### D6 构建期镜像本地化（buildkit）

- `configure-buildkit.sh` 写 `buildkitd.toml` 时，加 `[registry."<REGISTRY>"] http = true`（自建 registry 为 plain HTTP）。

理由：构建期 `nerdctl build` 由 **buildkitd** 解析 `FROM <REGISTRY>/…`；buildkit **不读 containerd 的 `certs.d`**（无 `configPath`），必须自己在 `buildkitd.toml` 重申 —— 且自建 registry 走 HTTP，须显式 `http = true`，否则 buildkit 按 HTTPS:443 失败。备选「把 Dockerfile `FROM` 留在公网镜像站」否决：与 D1 硬不变量冲突（构建期仍出公网）。

### D7 校验与 enforce 复用既有通道

- **期望清单**（应用半）= 项目文件推导（Dockerfile `FROM` ∪ 部署清单 `image`）→ **配置层**（由 change B 的 `and-readiness` 审）。
- **实际**（运行期）= 经**入口** `check` 只读探测（不直连机器）。
- **门禁**：入口 `check` 增「镜像就绪」判定 → ops 三件套按 `§七` 就绪三态驱动；**不新增门禁**。

理由：`base-definition` 不变量 #2 要求「不变量配确定性校验」；若校验不挂在**每个入口**上，规范会像 `AGENTS-code.md:103` 那样腐烂。备选「独立门禁」否决：新造一套。

### D8 判据写成「结果」而非「手段」

可判定判据（供校验 / 审计）表述为**外部可观察结果**，机制留在 skill `references/`（复述即违规）：如「运行期沙箱镜像由本地 registry 满足」而非「`sandbox_image` 怎么改」。

理由：`AGENTS-deploy §二`「只约束缝、不约束机制」。

### D9 可判定性连带：不可变 tag + 变更源必重锁

- **不可变 tag**：镜像引用 [必须] 用不可变 tag（[禁止] `latest` / 浮动 tag）—— 否则「清单 ⊇ 本地镜像」不可复现（tag 存在 ≠ 同一镜像）。
- **变更源必重锁**：变更镜像源 / 加速源 [必须] 连带重锁受影响的锁文件（如 `uv.lock` 的 `source.registry`）—— 否则「lock 与配置」不一致（如 `uv lock --check` 失败）。

理由：两条都是「单一权威 → 可判定」的连带；不写则 D1 的可判定性与清单校验塌陷。备选「只在校验脚本里兜」否决：tag 与 lock 是**声明侧**事实，须在规范层约束。

## Risks / Trade-offs

- **[命名迁移残留]** → 101 旧名（`library/calico/cni`、顶层 `myagent-*`）与 `REGISTRY_REPO` 退役须**同批**做；迁移后重 seed（幂等），过渡期清单校验识别旧名避免误报。
- **[乙：base 每项目一份]** → 测试机盘占用随项目数线性涨；接受（可日后加「共享 base 区」作为增强）。
- **[本地 registry 无认证 + http/skip_verify]** → **显式接受**（内网 dev/test · 目标机可弃），在规范写明适用范围，而非加固。
- **[buildkit 与 containerd 两处 registry 配置需各自维护]** → 无共享机制（buildkit 无 `configPath`）；以「机器镜像源」单一权威收口，两处从同一取值派生。

## Migration Plan

1. **规范**：`norms/AGENTS-deploy.md` 新增「镜像与出网」节 + `§三` 入口契约扩 + `deploy/project.yaml` 定义；`norms/AGENTS-code.md` 补各生态镜像源取值。
2. **skill · 机器**：`configure-runtime.sh`（`sandbox_image`）、`configure-k8s.sh`（命名去 `REGISTRY_REPO`）、**`configure-buildkit.sh`（`[registry."<REGISTRY>"] http=true`）**、`lib/baseline.env`、`lib/common.sh`、`references/machine-standards.md`、`SKILL.md`；退役 `REGISTRY_REPO`。
3. **CLI**：`cli/templates/andops.yaml.template` 去 `active`。
4. **副本同步**：`.opencode/skills/and-machine/**`；`check_skill_copy_sync.py` 为绿。
5. **机器侧迁移**：101 重 seed（幂等），使 `sandbox_image` + 命名收敛。
6. **外仓（myagent）配套 change**（非本 change）：Dockerfile `FROM` 参数化、入口 `warm`、helm 镜像前缀（pgvector / redis）、包依赖加速源、`deploy/project.yaml` 落位、`migrate-myagent-deploy-entry` 落地。
7. **回滚**：规范 / skill 为文本改动可 revert；机器侧重 seed 幂等；无破坏性数据动作。

## Open Questions

- **跨项目校验的 owner**：规范的「不变量配校验」由**入口自证**（`check`）承担；是否需要 andops 侧一个**跨项目**的只读审计面，可后置。
- **共享 base 区**（乙的省盘增强）是否日后引入——可后置。
