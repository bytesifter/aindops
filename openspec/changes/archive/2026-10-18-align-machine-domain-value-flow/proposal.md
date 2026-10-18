# Proposal

## Why

规范体系已把「配置归属」定为按声明面 / 消费者判定（`norms/AGENTS-deploy.md` §九）。但**机器域的值**没有服从同一套纪律，实测呈三个断裂：

- **默认值散落**。机器域的可迭代默认值不在一处：版本在内核脚本里（`provision/configure-k8s.sh:15,16` K8S / CALICO、`provision/configure-buildkit.sh:11` BUILDKIT、`provision/configure-helm.sh:10` HELM、`provision/configure-k8s.sh:80,139` LPP），落点与端口在装载层里（`scripts/lib/common.sh:17,63-70`：REGISTRY 端口 / `SSH_USER` / `CACHE_DIR` / `REGISTRY_DATA_DIR` / `LOCAL_PATH_DIR` / `CONTAINERD_ENDPOINT` / `DNS_SERVERS`），网络与时钟阈值又在别处（`lib/netprep.lib.sh:17-22`、`checks/check.sh:35`）。按 `../AGENTS.md` §六.5，可迭代默认值 [必须] 集中于 `./norms/agents-defaults.yaml`——机器域这批**一个都没进去**，规范层看不到它们。
- **同一默认值两处写**。`/opt/local-path-provisioner` 在 `common.sh:69` 与 `floor.lib.sh:55` 各写一遍；`/var/cache/andops-prep` 在 `common.sh:66` 与 `floor.lib.sh:59`；`/srv/registry` 在 `common.sh:67` 与 `floor-set.sh:40`——同一事实的同值重复，是漂移面。
- **覆盖值到不了守卫（真缺陷）**。守卫（`floor.lib.sh` / `floor-set.sh`）在**目标机**上执行（`am_pipe_payload` 把这些 lib 当 payload 送过去），而 payload 的 env 前缀只带 `AM_MACHINE` / `AM_YES` / `MECH` / `OP` / `TGT` / `INTENT` / `ARG`（`act.sh:119`）与个别阈值（`check.sh:115`）——**`LOCAL_PATH_DIR` / `CACHE_DIR` / `REGISTRY_DATA_DIR` / `ANDOPS_HOME` 一个都没带**；机器面 `.opencode/machines/<machine>.env` 也不在目标机（它在仓库里）。于是目标机上守卫**永远按脚本内置默认**判路径归属：机器面若声明 `LOCAL_PATH_DIR=/data/local-path`，宿主侧用 `/data/local-path`，守卫却按 `/opt/local-path-provisioner` 判"应用域"——**守卫的应用域边界与实际落点不一致**。

另有一处载体画像被写死：`checks/check.sh:87` 的 StorageClass 就绪检查硬编码 `local-path`，`provision/configure-k8s.sh:141` 也把 `local-path` 注为默认 StorageClass；换 provisioner 的项目会对不上。

最后，`openspec/specs/and-machine-manage` 的「buildkit GC 策略自管理」已把"缺省为上限 10GB、保留 14 天"固定进 spec——默认值一旦集中，该条会与 `agents-defaults.yaml` 形成两处同值（与本仓刚落的 `align-deploy-config-attribution` 同形）。

实施阶段清点后**修正了规模**：机器域内置默认值实测 **42 项**（`grep '\$\{[A-Z0-9_]+:-'` 命中 150 处 / 57 个变量名，横跨 **19 个脚本**，其中 12 个 `provision/*`），而非设计时列举的约 18 项；且向目标机转发机器域值的**转发点有两个**——`am_pipe_payload`（守卫 / act / observe）与 `provision/provision.sh:100-103` 的 `AM_EXPORT`。

## What Changes

- **A1 默认值集中**：`norms/agents-defaults.yaml` 新增 `machine:` 段，按**分类判据**（见 design D7）收**实测的 42 项可迭代默认值**——A 画像（落点 / 端口 / 地址 / 网络规划 / 出网事实，含 `ARCH`、`PROXY_ENABLE`、`POD_SUBNET`、`SERVICE_CIDR`）、B 版本与镜像引用（`K8S` / `CALICO` / `HELM` / `BUILDKIT` / `LPP` / `INGRESS_*` / `KSM` / `SANDBOX_VERSION` / `REGISTRY_IMAGE` / `REGISTRY_UI_IMAGE`）、C 阈值与策略（时钟偏移 / journal 上限 / buildkit GC 上限与保留龄）、D 出网解析与加速源（`DNS_SERVERS` / `NETPREP_*` / `GH_MIRROR` / `DOCKER_MIRROR` / `K8S_IMAGE_MIRROR`）。**排除**护栏 / 调用态 / 局部（`FL_*`、`AM_*`、`HOST`、`HAS_SECRETS`、位置参数与局部变量）。
- **A2 单一来源的读取（机制甲）**：供给脚本（`configure-k8s.sh` / `configure-buildkit.sh` / `configure-helm.sh` 等）**删除内置版本默认**，缺失即 `die` 并给可操作提示；值由 AI 读 `agents-defaults.yaml.machine` 后经 env 注入。`norms/` 不随安装分发到项目，这是"脚本读到规范默认值"的零新增机制路径。
- **A3 覆盖必达守卫**：`am_pipe_payload` 的 env 前缀**补全全部机器域键**（落点 / 端口 / 根目录 / StorageClass 等），使**目标机侧守卫与宿主侧同源**；**第二个转发点是 `provision/provision.sh:100-103` 的 `AM_EXPORT`**，须一并补全，否则 provision 侧仍丢覆盖。随之删除 `floor.lib.sh` / `floor-set.sh` 里重复的默认副本。守卫对**缺失输入** [必须] fail-safe（判据不可得即拒绝，不回落内置值）。
- **A4 StorageClass 归机器面**：机器面新增 `STORAGE_CLASS`（默认取 `agents-defaults.yaml.machine`）；`checks/check.sh` 的就绪检查与 `provision/configure-k8s.sh` 的默认 StorageClass 注解改读该声明，不再硬编码 `local-path`。
- **A5 spec 收敛**：`and-machine-manage`「buildkit GC 策略自管理」的"缺省 10GB / 14 天"改为指向 `agents-defaults.yaml.machine`（本 change 唯一的 spec delta）。
- **A6 规范与文档**：`skills/and-machine-manage/references/machine-standards.md` 补机器面键集与"机器域默认值落点 = `agents-defaults.yaml.machine`"的表述。
- **非目标**：不改 floor 的机制闭集与不变量判定逻辑；不改机器域与项目域之间的跨域只读约束；不改 `and-machine-manage` 其余 spec requirement；不新增机器域写动词；不动 `norms/AGENTS-deploy.md` §九 的归属判据（机器面键集不属判据正文）；**不动** `REGISTRY_UI_IMAGE` 默认值里的 `:latest`（违反 §十「镜像引用不可变」）——属**独立缺陷**，只登记不修。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `and-machine-manage`：「buildkit GC 策略自管理」requirement 的缺省值改为指向 `norms/agents-defaults.yaml` 的 `machine` 段（不再内联具体数值）。

## Impact

- **规范文件**：`norms/agents-defaults.yaml`（新增 `machine:` 段）
- **skill**：`skills/and-machine-manage/scripts/**`——**12 个 `provision/*` 脚本**（版本字面量来源）+ `lib/common.sh` / `lib/floor.lib.sh` / `lib/floor-set.sh` / `lib/netprep.lib.sh` / `lib/ssh.sh` / `checks/check.sh` / `act/act.sh` / `observe/observe.sh` / `provision/provision.sh`（两个转发点）、`skills/and-machine-manage/references/machine-standards.md`、`skills/and-machine-manage/tests/**`
- **自装副本**：`.opencode/skills/and-machine-manage/**` 须同步（`skills/_shared/tests/check_skill_copy_sync.py` 守护）
- **spec**：`openspec/specs/and-machine-manage` 1 条 requirement 的 delta
- **关联（同域 in-progress）**：`align-machine-image-reclaim-guard`——本 change 触及 `floor` 的路径归属判定，须核对其是否重叠（见 design Risks）
- **关联（跨域，无依赖）**：`align-deploy-config-attribution`（同形不同域：部署声明面 vs 机器域）
- **校验**：`skills/_shared/tests/check_norms.py`、`check_skill_copy_sync.py`、`check_declaration_keys.py`、`openspec validate align-machine-domain-value-flow`
