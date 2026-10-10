# and-doctor 行为标准（skill 内部唯一权威）

本文档是 `and-doctor` skill 的**行为标准唯一权威**：定义 **配置层自理**（AndOps 在项目里的 `.opencode` 声明自检与**智能修复**）的判定与动作规则。本文件随 skill 分发，运行时直接引用执行，不依赖项目规范体系。

**边界**：本 skill 只做**配置层**（`.opencode` 声明）的**智能判定与修复**；机械安装归 `and` CLI；部署环境（含部署实现）归 ops 三件套 / 项目；机器写动作归 `and-machine`。本文件 SHALL NOT 复述上述三者的规则正文（只可指针）。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `and-doctor` skill 分发）
- 执行入口：**当前项目**（源仓库或下游项目均可；可分发，与仅本仓的 `and-machine` 相反）
- 操作对象：当前项目的**配置层**落地——工具面 / 指针 / `.opencode` 声明面（`active` / `env` / `machines/` / `exec-env.local.env`）
- 加载条件：执行 `and-doctor` 时加载
- 边界：本文件只收自理域约定；`openspec/specs/and-doctor` 仅保留采用声明与指针

## 二、只读自检阶梯（L0–L4 · 配置层）

[必须] 自检 [必须]**只读**（不发任何写动作），逐面产出**绿（PASS）/ 红（FAIL）/ 跳过（SKIP） + 原因**。

| 阶 | 面 | 检查点 | 绿判据 | 红判据 |
|----|----|--------|--------|--------|
| L0 | 工具面/漂移 | `.opencode/.andops-manifest.json` 与本地副本；源可比时版本比对 | manifest 存在；manifest 列出的 commands / skills 副本齐 | manifest 缺；副本缺项；源可比且版本漂移 |
| L1 | 指针面 | 根 `AGENTS.md`；源仓库模式识别 | 源仓库：路由表存在；下游：指针可解析且源可达 | 缺 `AGENTS.md`；指针无法解析 / 源不可达 |
| L2 | 声明面 | `.opencode/machines/active`（当前机器）与 `.opencode/andops.yaml` 的 `env` | 文件存在；`active` 非空；`env` ∈ {`auto`,`skip`} | 文件缺；`active` 未声明；`env` 取值非法 |
| L3 | 机器声明面 | `.opencode/machines/<active>.env` 与键 | env 存在；必填键齐（含 `HOST`） | env 缺；必填键缺 |
| L4 | 执行环境面 | `.opencode/exec-env.local.env` 的 `POSIX_SHELL`；已被 `.gitignore` 忽略 | 缺文件（回退 `bash`）或 键非空且被忽略 | 键为空 / 未被 `.gitignore` 忽略 |

[必须] 本 skill 只判**配置层**（上述五面）。**A 部署运行时 / 环境就绪**归 **ops 三件套**（`and-qualify` / `and-admit` / `and-tidy`）、机器（底座）归 **`and-machine`**——[禁止] 本 skill 审 `deploy/*` 实现、[禁止] 判部署运行时就绪、[禁止] 直连集群 / 机器。**B 执行环境（本机 shell / 工具链）**以**声明**归本 skill（写 / 诊该面），[禁止] 判其运行态、[禁止] 动机器。

## 三、语义判定（配置层）

### A 适用性（声明式）

[必须] 环境层适用性以**声明** `env` 为准（不再靠存在性推断）：

- `env: skip` → 本项目无环境层；环境层相关交 ops 三件套按「不适用（已声明）」处置，[禁止] 引导配机器。
- `env: auto`（缺省）→ 由 ops 三件套按标准入口与就绪三态处置（本 skill 不推断）。
- [必须] **缺标准入口 ≠ 不需要环境**——故适用性 [必须] 是声明（`env`），[禁止] 本 skill 用存在性（入口存在 / `has_runtime`）推断。
- 存疑 → **停下报告、交人**，[禁止] 臆断。

### B 语义自洽

[必须] 判定声明面是否**自洽**：

- `active` 与 `machines/<active>.env` [必须]**对应**（有 `active` 必有同名 env）。
- 机器键 [必须]**自洽**（如 `HOST` 与 `REGISTRY` / `BUILD_HOST` 指向同一载体）。
- 机器面 [禁止] 混入**项目派生项**（判据：换一台机器变 / 换一个项目也变；如应用镜像前缀、项目仓路径、业务配置）——对齐 `machine-standards.md` §三。

> 原「C 契约质量」已移除：审 `deploy/*` 实现不在本 skill 对象内（部署实现归项目；入口问题由 ops 三件套驱动时暴露，非审计）。

### C 机器键 schema（机器面字段契约）

[必须] `machines/<machine>.env` 的键按以下分档（判据：**换机器变吗** + **谁消费**）：

- **必填**：`HOST`。
- **可选（机器作用域）**：`SSH_USER` / `REGISTRY` / `REGISTRY_REPO` / `BUILD_HOST` / `K8S_VERSION` / `HELM_VERSION` / `DNS_SERVERS` / `PROXY_ENABLE` / `PROXY` / `CACHE_DIR` / `REGISTRY_DATA_DIR` / `MONITOR`。
- **禁填（应用 / 项目键，须移出机器面）**：`CARRIER`（载体属应用 runtime）、`REPO_DIR_ON_TARGET`、以及 `APP_IMAGE_PREFIX` / `IMAGE_PREFIX` / `PROJECT_NAME` 等项目派生项。

> schema 权威**在本文件**（随 and-doctor 分发）；[禁止] 依赖项目侧的 `machines/README.md`（该文件已取消）。

## 四、智能修复（配置层）

[必须] 对红项按强度递增三档处置：

| 档 | 动作 | 边界 |
|----|------|------|
| 诊断 | 说明问题与原因 | 永远、只读 |
| **智能修复** | AI 读项目与机器 schema → **生成 / 修正** `.opencode` 声明 | 白名单内 · 经确认 · 幂等 · [必须] 复检为绿 |
| 人工清单 | 输出「要填什么 / 放哪里」 | 密钥 / 机器事实（不可推断项）由人做 |

[必须] **修复白名单**（唯一可写面）：`.opencode/andops.yaml`（`active` / `env` / 可迭代默认值）、`.opencode/machines/<machine>.env`、`.opencode/exec-env.local.env`。[禁止] 本 skill 写白名单外的任何文件。

[必须] **执行环境面**（`.opencode/exec-env.local.env`）：缺失即合法（回退 `bash`）；需配置时由本 skill **探测候选 → 用户选 → 写入**（[必须] 该文件被 `.gitignore` 忽略；[禁止] 把本机解析值入库）。

[必须] **事实来源顺序**：已有配置（不臆改）> 项目 context / `AGENTS.md` 指针 > 机器键 schema（本文件 §三 C）> 问用户。

[必须] **只补缺 / 纠错**：[禁止] 覆盖项目**已有**值（缺则生成、错则经确认后修正）；[禁止] 机械安装动作（装文件 / 删退役 / 刷指针 → `and` CLI）；[禁止] 机器写（→ `and-machine`）；[禁止] 破坏性动作（机器回收 / 重建等）。

[必须] **复检为绿**：每次修复后 [必须] 重跑 `scripts/checks/check.sh`；仍红 → 停下交人，[禁止] 假装完成。修复 [必须] 幂等（重复执行无副作用）。

## 五、源可达性两级口径

[必须] 漂移比对分两级，[禁止] 因源不可达而失败：

- **自洽自检**（不需源仓）：manifest ↔ 本地副本一致性——[必须] 永远可做。
- **源比对**（需源仓）：按根 `AGENTS.md` 指针解析源仓库路径，**可达**才比对版本 / 清单；**不可达** → 记「源不可达，跳过源比对」，不臆断。

## 六、幂等纪律

[必须] 自检为**随时可跑**的就绪探针 + 引导器（非一次性 wizard）：每次执行 [必须] 全程重判；修复动作 [必须] 幂等；重复执行 [禁止] 产生副作用、[禁止] 覆盖项目已有值。

## 七、边界红线

- [禁止] 机器写动作（供给 / 修复 / 回收）→ `and-machine`。
- [禁止] 机械安装动作（装文件 / 删退役 / 刷指针 / 回填空头键）→ `and` CLI。
- [禁止] 直连集群 / 机器；[禁止] 审 `deploy/*` 实现；[禁止] 判 **A 部署运行时 / 环境就绪**（归 ops 三件套 / `and-machine`）。**B 执行环境**以**声明**归本 skill（写 / 诊该面，[禁止] 判其运行态、[禁止] 动机器）。
- [禁止] 跨项目读其他项目仓的机器配置；按指针**只读**源仓版本 / 清单用于漂移比对。
- 与审计类 skill 的分工：本 skill 只判 **配置层落地**（`.opencode` 声明）；文档体系 / 实现自洽审计归 `and-norm-audit` / `and-implementation-audit` / `and-design-system-audit`（[禁止] 复述其判据）。

## 八、就绪度报告

[必须] 产出**就绪度报告**（人读；`--json` 机器读面），含：

- 逐面（L0–L4）**绿 / 红 / 跳过 + 原因**；
- 语义判定结论（适用性 A（`env`）、自洽 B）；
- **整体结论**（就绪 / 未就绪）与 **`env` 声明**（`auto` / `skip`）；
- 红项的**下一步引导**（诊断 / 智能修复 / 人工清单）。

- 默认**读面**（不强制落盘）；需持久证据的场景由消费方（如 `and-qualify`）纳入 `dev-notes/test-reports/`。
- `--json` [必须] 合法且含逐面状态与整体结论。

**最后更新**：2026-10-10
**版本**：0.3
**相关文件**：`../SKILL.md`、`./norms/AGENTS-deploy.md`（部署契约 / 就绪三态）、`../and-machine/references/machine-standards.md`（机器域边界）
