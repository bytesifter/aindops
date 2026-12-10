# 就绪标准（流程层正文）
> 类型：**标准**

本文档是就绪诊断 / 修复 / 整备三 skill 的**流程层正文唯一权威**：定义**项目智能诊断器**（**诊断宽**五面 · **修复窄**仅配置 · **整备**经入口）的判定与动作规则。本文件随 skill 分发；规范语义依赖 AINDops 规范体系（根相对引用），本文件只写编排。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 只做**诊断**（配置 / skill / 机器 / 项目实现 / 制品，只读）+ **修复配置问题** + **整备**（经入口驱动 / 生成声明）。机械安装归 `aind` CLI；机器写动作归 `aind-machine-provision`；部署实现归项目入口；制品清理归 `aind-env-tidy`（经入口）。[禁止] 在本文件复述上述四者的规则正文（只可指针）。

**线画在性质，不在文件位置**：**配置问题**（缺键 / 错值 / 错位 / 不自洽）可修；**能力问题**（实现缺陷 / 运行态缺陷）只报告 + 引导 —— 故作用对象可含 `deploy/`（只读诊断其**形态**），但 [禁止] 改 `deploy/*` 实现。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `aind-env-diagnose` skill 分发）
- 执行入口：**当前项目**（源仓库或下游项目均可；可分发，与仅本仓的 `aind-machine-provision` 相反）
- 作用对象：当前项目的**五个面**——配置 / skill / 机器 / 项目实现 / 制品
- 加载条件：执行 `aind-env-diagnose` 时加载
- 边界：本文件只收自理域约定

## 二、只读五面诊断阶梯

[必须] 诊断 [必须]**只读**（不发任何写动作），逐面产出**绿（PASS）/ 红（FAIL）/ 跳过（SKIP） + 原因**。

| 面 | 检查点 | 绿判据 | 红判据 |
|----|--------|--------|--------|
| 配置 | 指针面：根 `AGENTS.md`；源仓库模式识别 | 源仓库：路由表存在；下游：指针可解析且源可达 | 缺 `AGENTS.md`；指针无法解析 / 源不可达 |
| 配置 | 声明面：`<声明面根>/machines/active`（当前机器）与 `<声明面根>/aindops.yaml` 的 `env` | 文件存在；`active` 非空；`env` ∈ {`auto`,`skip`} | 文件缺；`active` 未声明；`env` 取值非法 |
| 配置 | 声明面唯一性：`declaration_root` 原语（候选清单见 `norms/agents-defaults.yaml` 的 `hosts` 段） | 命中一个宿主目录（退出 0） | 退出 2 = 声明面分裂（双面并存）→ 红项 [必须] 带**处置三要素**：保留哪一份（判据 machines 非空 + manifest 在位优先，其次 marker 较新，由 `declaration_root.py` 输出）/ 依据 / 删除命令 `rm -rf <多余面>/`；[禁止] 自动删除（只读诊断，删由人确认后手工执行） |
| 配置 | 机器声明面（判据 `./norms/flow/AGENTS-deploy.md` §九）：`<声明面根>/machines/<active>.env` 与键 | env 存在；必填键齐（含 `HOST`）；无禁填键 | env 缺；必填键缺；混入应用 / 项目键 |
| 配置 | 执行环境面：`<声明面根>/exec-env.local.env` 的 `POSIX_SHELL`；已被 `.gitignore` 忽略 | 缺文件（回退 `bash`）或 键非空且被忽略 | 键为空 / 未被 `.gitignore` 忽略 |
| 配置 | 项目层面：`deploy/envs/<env>.env` 齐 / 种类归位；`deploy/project.yaml` 存在与首键 `namespace` | `env: skip` → 不适用；`env: auto` → env 齐、无机器作用域键、`project.yaml` 含 `namespace` | `env: auto` 下缺 `project.yaml` / 首键缺；env 文件混入机器作用域键 |
| skill | 工具面 / 漂移：`<声明面根>/.aindops-manifest.json` 与本地副本；源可比时版本比对 | manifest 存在；列出的 commands / skills 副本齐 | manifest 缺；副本缺项；源可比且版本漂移 |
| 机器 | 环境就绪（**只读**）：经**就绪读面**（入口 `check --json`）+ **机器寻址清单**核对 | 入口 `check --json` 退出 0，且 `host` 落在清单 `base_domain` 之下；清单存在且 `base_domain = <HOST>.nip.io` | 入口 `check --json` 非零；清单缺位 / `host` 不在清单下（fail-closed）；入口**未产出**就绪读面 JSON（执行机非目标机）→ 跳过（位置态） |
| 机器 | 机器底座（**只读转述**）：转述 `aind-machine-provision check` 的结论（**仅在 aindops 可用**；下游 SKIP） | `aind-machine-provision check` 退出 0（**机器底座就绪**） | `aind-machine-provision check` 非零（**机器底座未就绪**，如出网 / 解析）；下游无 `aind-machine-provision` → 跳过（不适用）；未产出可转述结果 → 跳过（交人） |
| 项目实现 | 入口契约的**可观测形态**（判据 `./norms/flow/AGENTS-deploy.md` §三）：入口存在 / 标准动词具备 / 就绪读面形态 | `deploy/deploy.sh` 存在；`--help` 含标准动词（`build` / `up` / `check` / `smoke` / `recycle`）；`check` 就绪读面形态具备 | 缺入口（`env: auto` 下）；缺标准动词；`check` 形态缺 |
| 制品 | 镜像清单（Dockerfile `FROM` ∪ 部署清单 `image`）齐备性 / 命名合规 | 命名合规（不可变 tag / digest；应用镜像落在项目命名空间）；清单齐备（⊆ 本地 registry，经入口判） | 浮动 tag（`latest` / 省 tag）；清单缺项 |

[必须] 机器面 [必须] 经**就绪读面**（入口 `check --json`）诊断；入口给出 `host` 时，[必须] 读目标机**机器寻址清单**（默认 `/etc/aindops/addressing.json`）并核对 `host` 落在清单 `base_domain` 之下；清单缺位或不在其下 → **环境就绪红项**（fail-closed），[禁止] 以入口退出码为唯一判据。并 [必须] **只读转述**机器底座判定（`aind-machine-provision check`；「仅本仓」skill，**仅 aindops 可用、下游项目跳过**），[禁止] 重新判定机器底座、[禁止] 本 skill 自行动机器、[禁止] 自行推镜像。[必须] 项目实现面 [必须] 只判**可观测形态**，[禁止] 判**实现语义质量**。

[必须] 就绪面判据 = **环境就绪**（入口 `check --json` 退出码；含应用层与镜像），[禁止] 判「机器底座就绪」——后者权威归 `aind-machine-provision`（机器域）；本 skill 只 [必须] **转述** `aind-machine-provision check` 的结论（不重新判定、不动写）。入口**未产出**就绪读面 JSON（取不到 `overall`）即「执行机无法驱动入口」：判**跳过（位置态 / 无运行时）** + 原因 + 引导「须在目标机 worktree 内执行」，[禁止] 记成就绪红项（依据 `./norms/flow/AGENTS-deploy.md` §七③）。

## 三、语义判定

### A 适用性（声明式）

[必须] 环境层适用性以**声明** `env` 为准（不再靠存在性推断）：

- `env: skip` → 本项目无环境层；环境层 / 机器面 / 项目层面 / 制品面相关交 ops 三件套按「不适用（已声明）」处置，[禁止] 引导配机器。
- `env: auto`（缺省）→ 环境层适用，机器面 / 项目层面 / 制品面 [必须] 实际诊断。
- [必须] **缺标准入口 ≠ 不需要环境**——故适用性 [必须] 是声明（`env`），[禁止] 本 skill 用存在性（入口存在 / `has_runtime`）推断。
- 存疑 → **停下报告、交人**，[禁止] 臆断。

### B 语义自洽

[必须] 判定声明面是否**自洽**：

- `active` 与 `machines/<active>.env` [必须]**对应**（有 `active` 必有同名 env，别填目录名 / 别错位）。
- 机器键 [必须]**自洽**（如 `HOST` 与 `REGISTRY` / `BUILD_HOST` 指向同一机器）。
  - 同一机器内**地址可以不同**：`HOST` 是**外部入口地址**（派生基域名与机器寻址清单；亦作机器域 ssh 目标），`REGISTRY` / `BUILD_HOST` 是**服务地址**；地址不同**不构成**不自洽（先例：change `rebind-machine-115-entry-address` 的最小切）。
- 机器面 [禁止] 混入**项目派生项**（判据：换一台机器变 / 换一个项目也变；如应用镜像前缀、项目仓路径、业务配置）——对齐 `machine-standards.md` §三。

### C 机器键 schema（机器面字段契约）

[必须] `machines/<machine>.env` 的键按以下分档（判据：**换机器变吗** + **谁消费**）：

- **必填**：`HOST`。
- **可选（机器作用域）**：`SSH_USER` / `REGISTRY` / `BUILD_HOST` / `K8S_VERSION` / `HELM_VERSION` / `DNS_SERVERS` / `PROXY_ENABLE` / `PROXY` / `CACHE_DIR` / `REGISTRY_DATA_DIR` / `MONITOR`。
- **已退役（出现即红）**：`BASE_DOMAIN` —— 由 `HOST` 派生（`<HOST>.nip.io`）；机器面出现该键判**已退役键**（红）。机器寻址清单由机器域供给发布（默认 `/etc/aindops/addressing.json`），消费方只核对清单，不读 `BASE_DOMAIN`。
- **禁填（应用 / 项目键，须移出机器面）**：`CARRIER`（应用运行物载体，属应用 runtime；[禁止] 与测试「执行载体」混用）、`REPO_DIR_ON_TARGET`、以及 `APP_IMAGE_PREFIX` / `IMAGE_PREFIX` / `PROJECT_NAME` 等项目派生项。

> `REGISTRY_REPO` **已退役**（镜像命名空间改由 `deploy/project.yaml` 的 `namespace` 承载），[禁止] 列为机器面键。schema 权威**在本文件**（随 skill 分发）；[禁止] 依赖项目侧的 `machines/README.md`（该文件已取消）。

## 四、项目层面（`env: auto` 时）

[必须] `env: auto` 时，项目层面配置 [必须] 满足：

- **环境配置**：`deploy/envs/<env>.env` 齐（至少 `example.env`）；文件 [禁止] 混入**机器作用域键**（`HOST` / `REGISTRY` / `BUILD_HOST` / `PROXY*` / `NODE_IP` / `K8S_VERSION` / `HELM_VERSION` / `MONITOR` / `BASE_DOMAIN`）—— 那是**错位**（机器作用域参数归 `<声明面根>/machines/<machine>.env`）。入口需要的机器事实（如 `HOST`）[必须] 经**运行时参数**接收；`BASE_DOMAIN` 已退役、由 `HOST` 派生，[禁止] 为传值在 `deploy/envs/` 复制一份。
- **项目级声明**：`deploy/project.yaml` 存在，**首键 = `namespace`**（项目应用制品的本地命名前缀；默认**自 git remote 派生**，可显式覆盖）。派生规则：`git remote get-url origin | basename | 去 .git | 归一化`（小写、非字母数字转 `-`、折叠 / 去首尾 `-`）；[禁止] 用工作目录名派生。只读派生脚本：`scripts/declaration/derive-namespace.sh`。

## 五、智能修复与整备

[必须] 对红项按**性质**处置（[必须] 只修**配置问题**）：

| 档 | 动作 | 边界 |
|----|------|------|
| 诊断 | 说明问题与原因 | 永远、只读 |
| **智能修复（配置问题）** | AI 读项目与机器 schema → **生成 / 修正**声明 | 白名单内 · 经确认 · 幂等 · [必须] 复检为绿 |
| **整备（能力 / 制品红项）** | 经**入口**驱动（`warm` / `check`）或**引导** | [禁止] 自行推镜像 / 动机器 |
| 人工清单 | 输出「要填什么 / 放哪里」 | 密钥 / 机器事实（不可推断项）由人做 |

[必须] **修复白名单**（唯一可写面）：`<声明面根>/aindops.yaml`（`env` / 可迭代默认值）、`<声明面根>/machines/<machine>.env`、`<声明面根>/machines/active`、`<声明面根>/exec-env.local.env`、`deploy/project.yaml`、`deploy/envs/<env>.env`（仅**配置问题**：缺补 / 错正）。[禁止] 本 skill 写白名单外的任何文件；[禁止] 改 `deploy/*` 的实现脚本（那是能力问题）。

[必须] **生成机器指针**：`<声明面根>/machines/active` 缺失时，生成（内容 = 机器名，取自机器声明 / 问用户），[禁止] 填目录名 / 路径。

[必须] **生成项目级声明**：`deploy/project.yaml` 缺失时，生成之；其 `namespace` 由 **git remote 派生**（`scripts/declaration/derive-namespace.sh`），[禁止] 用工作目录名。

[必须] **整备 [必须] 经入口**：制品 / 就绪**红项** [必须] 经**入口**驱动 `warm`（预热）/ `check`（读面），[禁止] 本 skill 直接动机器 / registry；就绪面的**位置态（跳过）不是红项**，[禁止] 纳入整备，只引导「须在目标机 worktree 内执行」。[禁止] 本 skill **清理**制品（清理由 `aind-env-tidy` 经入口 `prune` · 人工确认驱动）。

[必须] **执行环境面**（`<声明面根>/exec-env.local.env`）：缺失即合法（回退 `bash`）；需配置时由本 skill **探测候选 → 用户选 → 写入**（[必须] 该文件被 `.gitignore` 忽略；[禁止] 把本机解析值入库）。

[必须] **事实来源顺序**：已有配置（不臆改）> 项目 context / `AGENTS.md` 指针 > 机器键 schema（本文件 §三 C）> 问用户。

[必须] **只补缺 / 纠错**：[禁止] 覆盖项目**已有**值（缺则生成、错则经确认后修正）；[禁止] 机械安装动作（装文件 / 删退役 / 刷指针 → `aind` CLI）；[禁止] 机器写（→ `aind-machine-provision`）；[禁止] 改实现 / [禁止] 破坏性动作（机器回收 / 重建等）。

[必须] **复检为绿**：每次修复后 [必须] 重跑 `scripts/checks/check.sh`；仍红 → 停下交人，[禁止] 假装完成。修复 [必须] 幂等（重复执行无副作用）。

## 六、源可达性两级口径

[必须] 漂移比对分两级，[禁止] 因源不可达而失败：

- **自洽自检**（不需源仓）：manifest ↔ 本地副本一致性——[必须] 永远可做。
- **源比对**（需源仓）：按根 `AGENTS.md` 指针解析源仓库路径，**可达**才比对版本 / 清单；**不可达** → 记「源不可达，跳过源比对」，不臆断。

## 七、幂等纪律

[必须] 诊断为**随时可跑**的就绪探针 + 引导器（非一次性 wizard）：每次执行 [必须] 全程重判；修复 / 整备动作 [必须] 幂等；重复执行 [禁止] 产生副作用、[禁止] 覆盖项目已有值。

## 八、边界红线

- [禁止] **机器写**动作（供给 / 修复 / 回收）→ `aind-machine-provision`。
- [禁止] **改实现**（`deploy/*` 脚本语义）→ 项目自身；[禁止] 机械安装动作（装文件 / 删退役 / 刷指针）→ `aind` CLI。
- **只读诊断**机器与项目实现（形态），并**只读转述**机器底座（`aind-machine-provision check`；仅 aindops，下游跳过）；[禁止] 直连集群 / 机器执行**写**动作、[禁止] 重新判定机器底座。
- [禁止] 判**运行态**（部署运行时 / 环境就绪 → ops 三件套 / `aind-machine-provision`）；**执行环境**以**声明**归本 skill（写 / 诊该面，[禁止] 判其运行态、[禁止] 动机器）。
- [禁止] **清理**制品（归 `aind-env-tidy` 经入口 `prune` · 人工确认）；本 skill 只判**缺口** + 经入口驱动**预热**。
- [禁止] 跨项目读其他项目仓的机器配置；按指针**只读**源仓版本 / 清单用于漂移比对。
- 与审计类 skill 的分工：本 skill 只判**可观测形态**与**配置落地**；文档体系 / 实现语义自洽审计归 `aind-norm-audit` / `aind-implementation-audit` / `aind-design-audit`（[禁止] 复述其判据）。

## 九、就绪度报告

[必须] 产出**就绪度报告**（人读面；`--json` 机器读面，受众三面定义见 `norms/core/AGENTS-writing.md` §11.1），含：

- 逐面（配置 / skill / 机器 / 项目实现 / 制品）**绿 / 红 / 跳过 + 原因**；
- 语义判定结论（适用性 A（`env`）、自洽 B）；
- **整体结论**（就绪 / 未就绪）与 **`env` 声明**（`auto` / `skip`）；
- 红项的**下一步引导**（诊断 / 智能修复 / 整备（经入口）/ 人工清单）。

- 默认**读面**（不强制落盘）；需持久证据的场景由消费方（如 `aind-feature-qualify`）纳入迭代内 `dev-notes/feature/<迭代>/test-reports/`。
- `--json` [必须] 合法且含逐面状态与整体结论。

**最后更新**：2026-12-10
**版本**：1.8
**相关文件**：消费方 `SKILL.md`、`./norms/flow/AGENTS-deploy.md`（部署契约 / 就绪三态 / 项目级声明）、`./skills/aind-machine-provision/references/machine-standards.md`（机器域边界）
