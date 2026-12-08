# aind-machine-provision 机器域行为标准（skill 内部唯一权威）

本文档是 `aind-machine-provision` skill 的**行为标准唯一权威**：定义**机器域**（测试机的**机器供给 / 修复 / 观测 / 执行**）的判定与动作规则。本文件随 skill 分发；规范语义依赖 AINDops 规范体系（根相对引用），本文件只写编排。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 只做**机器域**（机器供给 / 修复 / 观测 / 执行）；项目侧部署归项目 `deploy/deploy.sh`；目标机 git / worktree 的建删归收口 / 看管三件套。[禁止] 在本文件定义项目部署或本地对象规则。

> **形态**：本 skill 是**能力单元 + 观测 + 执行 + 不变量地板**，判断交 AI。判定依据还包括 `../../../<声明面根>/skills/_shared/references/base-definition.md`（价值序 / 不变量 / 委托边界）与 `safety-redlines.md`。规则按 **不变量 / 流程 / 手段** 三分（见 `./AGENTS-skill.md` §四）：不变量写死并配确定性校验；**手段 [禁止] 写死**，交 AI 依「目标 + 基础定义」决定并留痕。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `aind-machine-provision` skill 分发）
- 执行入口：**仅 aindops 仓库**（`<声明面根>/skills/aind-machine-provision/`）；非 aindops [必须] 拒绝
- 操作对象：`<声明面根>/machines/` 声明的机器（由显式 `--machine` 指定）
- 加载条件：执行 `aind-machine-provision` 时加载

## 二、分工边界与协调顺序

[必须] 目标机写操作的**分工**（git 归 skill / runtime 归入口 / 机器供给归 aind-machine-provision）的**单一权威**见 `./norms/flow/AGENTS-deploy.md` §二、§三，本文件不复述。

协调顺序：**机器就绪（本 skill，人工触发）→ 目标机 git worktree（项目侧 skill）→ 应用 runtime（入口）**。

## 三、机器配置（`<声明面根>/machines/`）

- [必须] 机器配置落**本仓** `<声明面根>/machines/<machine>.env`（非密）+ `<machine>.secrets.env.age`（密钥，age 加密）。
- [必须] 机器由调用者**显式指定**（`--machine <名>`）；缺省取机器声明面（判据 `./norms/flow/AGENTS-deploy.md` §九）指针 `<声明面根>/machines/active`。[禁止] 默认绑定单一「当前机」以外的隐式选择。
- [禁止] 读其他项目仓的机器配置（项目内部闭环、禁止跨仓依赖）。
- [必须] 密钥在**目标机**解密；明文 [禁止] 入库。
- [禁止] 把**项目派生项**写进 `<声明面根>/machines/`——机器面只装**机器作用域**参数。
- [必须] 机器**出网事实**在声明面声明：`DNS_SERVERS` 与 `PROXY_ENABLE` / `PROXY`；其**应用**的唯一权威见 §四.4。
- [必须] **面向人的服务面开关**在声明面声明：`MONITOR`（监控栈）与 `REGISTRY_UI` / `REGISTRY_UI_PORT`（本地 registry UI）；缺省 `on` / `5001`，off = 该面**整体 no-op 且不播报地址**。对外可达端点 [必须] 满足 §四.7 四闭合。
- [必须] 机器**外部入口寻址**由声明面 `HOST` **派生** `BASE_DOMAIN = <HOST>.nip.io`；其**配置供给**（`*.<基域名>` → 本机地址）与**机器寻址清单**的唯一权威见 §四.10。缺 `HOST` 即**不就绪**，[禁止] 回落项目声明面（`deploy/envs/`）或内置默认。
- [必须] **声明面是护栏锚**：`lib/baseline.env`（机器基线）与 `AGENTS-deploy.md` §五（目录约定）是护栏判定的输入，[必须] 准确（schema 齐、禁项目派生项）。
- [必须] **键集与默认值落点**：本面装**覆盖**；**缺省值**的唯一点是 `./norms/agents-defaults.yaml` 的 **`machine` 段**（按五节组织：`images` / `versions` / `dirs` / `net` / `thresholds`，对应 design D7 的 A–D 四类：画像 / 版本与镜像引用 / 出网解析与加速源 / 阈值与策略；完整键集以该段为准）。调用方（AI）[必须] 读该段并**经 env 注入**。
- [禁止] **脚本自带字面默认**：供给脚本（`scripts/provision/*`）与守卫（`scripts/lib/floor*.sh`）[禁止] 为机器域键提供兜底字面值——缺失即报错（`${X:?…}`）或**不归类**（守卫 fail-safe，见 §五）。值来源唯一在 `agents-defaults.yaml` 的 `machine` 段。
- [必须] **分发契约（两条转发链）**：机器域值经 `am_machine_env_prefix`（守卫 / act / observe 的 payload）与 `provision.sh` 的 `AM_EXPORT`（供给）到达目标机；[禁止] 只补其一。
- [必须] **画像键归本面**：含 `SSH_USER` / `ARCH` / `REGISTRY_PORT` / `REGISTRY_UI_PORT` / `CACHE_DIR` / `REGISTRY_DATA_DIR` / `LOCAL_PATH_DIR` / `AINDOPS_HOME` / `CONTAINERD_ENDPOINT` / `BUILDKITD_ADDR` / `DEPLOY_KEY_PATH` / `MONITOR` / `MONITOR_NS` / `GRAFANA_DATASOURCE_URL` / `GRAFANA_DASHBOARDS_DIR` / `PROXY_ENABLE` / `POD_SUBNET` / `SERVICE_CIDR` / **`STORAGE_CLASS`**。

## 四、能力面

### 4.1 能力单元（供给 / 修复）

[必须] 供给与修复**合并**为同一**能力单元集**（`scripts/provision/capabilities.tsv`），每个单元带 **`pre`（前置能力）** 与 **幂等**（已满足即 no-op）语义。[必须] 执行顺序由 `pre` 作**拓扑排序**（**偏序**），[禁止] 固化为线性 workflow。修复 = 按同一能力集重新规划供给。

[必须] 环境级破坏单元以第 4 列 `risk` 注记（闭集 {空, `env`}，缺省空 = 普通档；三列旧格式兼容）：`env` = 环境级破坏，[必须] 过机主闸门（§五 G7 两段式）；初版仅 `ensure-k8s`。新增环境级单元 [必须] 同步在 `lib/common.sh` 的 `am_env_consequence` 登记后果声明（[禁止] 以「幂等」表述掩盖后果）。

- 能力清单 [禁止] 遗漏真依赖（containerd 先于 k8s/buildkit；registry 先于 seed；DNS 先于下载）。
- 单步失败即停（收敛过程不盲目继续）；末段跑只读就绪判定 `check`。
- **门禁 [必须] 在入口，[禁止] 做成能力单元**（宿主基线门禁即此形状，见 §4.15）：能力单元会被 `--only` 的选择集与 `pre` 闭包**排除**，门禁因此可被跳过；入口门禁的语义是「拒绝进入」，与能力单元的「收敛到某状态」不同，[禁止] 用后者表达前者。

**供给选择粒度（选择型供给）**：`provision` / `repair` [必须] 支持 `--only <单元>[,…]`——供给要能表达「这次只收敛这一段」，而 [禁止] 让调用方为此付出无关的环境级代价：

- 选择集 [必须] = 指名单元 + 其 `pre` **传递闭包**；[禁止] 只取指名单元（缺 `pre` 的收敛段只会半截失败，把「缺前置」误报成单元自身缺陷）。
- 拓扑序 [必须] 取**全集序的过滤**结果；[禁止] 对选择集二次排序（第二套排序 = 第二权威，与全集序早晚漂移）。
- 闸门输入 [必须] 为**选择集内**的 `risk=env` 单元：选择只能**缩小**计划，[禁止] 放大，[禁止] 绕过闸门（闭包使环境级单元或其依赖无法被隐藏）。
- 未知名 / 空值 [必须] fail-closed；[禁止] 静默回落整集。缺省（不带 `--only`）[必须] 与整集供给逐字一致。
- 就绪判定口径 [禁止] 随选择收窄：末段 `check` 仍判**整机**，报告 [必须] 标注本次执行范围（避免「按本次范围全绿」的假绿）。

### 4.2 执行面 act（机制闭集 + 护栏）

[必须] 机器域写动作以**结构化三元组**（机制, 操作, 目标）表达，经 `act` 执行：

- **机制 [必须] 属闭集**：`fs` / `service` / `package` / `runtime` / `cluster` / `git`；每机制下操作为平台动词。
- [必须] 每个动作先过 §五 七道护栏；命中 `DENY` 即**不动**并报告；不可逆（G2）停电场交人；破坏性（G4）须显式确认；环境级破坏（G7）须机主回执（HOLD 出确认单）。
- [必须] `mech`+`op` 派生命令，[禁止] 外部拼 shell。
- [必须] 每个动作产出**留痕记录**（G6）：`{对象, owner, 可逆性, 机制, 操作, 目标, 依据, 结果}`。

### 4.3 出网 / 网络预处理（DNS 自愈 + 代理注入）

- DNS 取声明面 `DNS_SERVERS`；仅在探测不可解析时注入，且**持久化**（netplan 独立文件 / networkd drop-in），并**压制 DHCP 下发的 DNS（真覆盖）**——netplan 对 `dhcp4-overrides` 与 `dhcp6-overrides` 均置 `use-dns: false`、networkd drop-in 对 `[DHCPv4]`/`[DHCPv6]` 均置 `UseDNS=no`，使 per-link 只含声明值；保持「先探测、不可解析才注入、幂等」语义。
- 触发点：供给（首个出网段前）与修复均执行自愈；`check` 只判定与提示，不改配置。
- 代理维持显式开关 `PROXY_ENABLE` + 下载助手「代理失败回落直连」。

### 4.4 观测面 observe（只读）

[必须] 观测以机器**写地点全集**为锚（静态根 + **服务自证根**，含 `systemd`），采**关系图证据**（服务↔数据 / 镜像↔pod / 路径↔持有者 / 来源线索），对每个对象判定「域（机器 / 应用 / git / 未归类）→ owner → 建议机制 + 可逆性」。

- [禁止] 依赖固定对象类型枚举；起始根为「配方提示」，可扩。
- [必须] 非机器域对象只进**只读清单**（owner ∈ 机器 / 入口 / 看管 / 人），交付走线下报告 + 人。
- [必须] **未归类**对象停下报告，[禁止] 臆断。
- [禁止] 观测发任何写动作。
- [必须] 观测**有界**（change make-machine-observe-bounded）：默认模式尺寸采集（`du -sh`）按段界 `OBSERVE_SECTION_TIMEOUT`（声明面 `machine.observe_section_timeout`，经转发链注入；payload 侧缺键 fail-fast，投影模式不依赖）包裹，超时记 `?`——语义 = **未测得**（[禁止] 解读为 0 / 无），并计入 `--json` 的 `meta.truncated`；[禁止] 无界等待。
- [必须] **投影模式** `--no-size`：跳过全部尺寸采集，秒级返回 path 集合（`size` 空串，JSON shape 不变，另含 `meta`：mode / elapsed_sec / truncated）。只读性验证与「只要候选清单」的会话场景 [必须] 走投影模式。
- [必须] **只读性证明静态主证**：`tests/observe-readonly.test.sh` 静态腿 = allowlist 主证（deny-list 兜底）——新增观测命令 [必须] 同步申报 allowlist，漏申报即红（fail-fast 方向正确）；提取局限（段首启发式）在套件头如实声明，由 deny 腿与行为腿兜底。
- [必须] **行为腿激活义务**：动态双扫描（`--no-size` 两次 path 集合比对）为实证确认，以 `AM_TEST_OBSERVE_BEHAVIOR=1` 显式激活——机器域验收轮（provision / repair 后）[必须] 激活一次；观测模块被改动的迭代轮，测试计划（判据 `./norms/flow/AGENTS-test-flow.md` §1.1）[必须] 声明激活。激活时 preflight 失败分类：声明键缺失 → `env_missing`；目标机不可达 → `env_unreachable`；未激活的默认批量只跑静态腿（套件秒级）。

> 另有一类**并列且用途不同**的只读观测——**运行期观测（消费者 / 占用归因）**：锚为**消费者**而非写地点，答"谁在用、用了多少"，见 §4.12。

### 4.5 镜像本地化供给（运行期 / 构建期 / CRI 沙箱）

以**本地 registry** 为运行期 / 构建期镜像的**唯一来源**；机器镜像**本地名 = `<REGISTRY>/<规范路径>``。运行期 [禁止] 访问公网镜像源；CRI `sandbox_image` 指向本地 registry；`buildkitd.toml` 自行重申 `<REGISTRY>` 为 plain HTTP（不依赖 containerd 的 `certs.d`）。运行期与构建期 [必须] 同源于机器镜像源。

### 4.6 无界增长对象策略自管理

[必须] 供给为**无界增长对象**写入容量策略：**构建缓存** GC 策略（`buildkitd.toml` 的 `[[worker.oci.gcpolicy]]`）与**系统日志**容量上限（`journald` 的 `SystemMaxUse`）。策略应用 [必须] 幂等；回收经组件语义操作（见 §五 G3）。[必须] **策略正确性随组件版本重校**：策略值 [禁止] 脱离组件版本单独调对——GC 策略语义随版本演进（上游 `#7209` 修复误配触发 panic；旧版本上 `keepDuration` 保护期曾架空用量上限、GC 无物可收，实测见 `upgrade-buildkit-aind-realign-gc-policy` 判据报告），版本推进 [必须] 连带重校策略，收敛由就绪判定断言（`check` 的「GC策略:收敛」项）。

### 4.7 对外可达端点四闭合（不变量）

[禁止] 机器域存在**未声明表面**——被供给 / 被播报却不在声明面、无判定项的面必然**假绿**。任何**对外可达端点**（机器面向或人面向）[必须] **四闭合**：

| 环 | 要求 |
|----|------|
| **声明** | 有声明面开关（`MONITOR` / `REGISTRY_UI` …）与能力单元；off 即整体 no-op |
| **构造** | 按**消费方契约**构造；镜像 [必须] 本地化（§4.5）；人面向表面 [推荐]**同源**构造（浏览器与 API 同源），[禁止] 使其可用性依赖机器域不具备的视点（如浏览器跨源契约） |
| **判定** | 在 `check` 有**功能性**判定项（非仅容器 / 进程活性），且可在机器**本机视点**完成——同源构造使消费方视点折回回环 |
| **播报** | **条件播报**：仅判定通过才播报地址；否则标「未就绪 / 未验证」，[禁止] 无条件播报 |

**同源优先于补 CORS**：同源既消除跨源缺陷类，又把判定折回机器域已有的本机视点；补 CORS 则固化跨源破例、并把判定推给机器域没有的浏览器视点。
确定性校验：`tests/registry-ui-surface.test.sh`（构造 / 能力单元 / 判定 / 播报一致性，含负向用例）。

**判据梯度实例（2026-11 ingress 故障）**：对外可达端点 [必须] 按 L1 对象存在 → L2 就绪且**实际生效**的约束正确 → L3 数据面通 三级判定，[禁止] 以 L1 单独作为对外可达的判定依据——本次故障期间 `ingressclass` 对象存在（L1）为绿、数据面为红（pod 1/1 而 `Error reloading NGINX` 不停），L1 单独判定会产生**假绿**。实例与判据见 §4.15。

### 4.8 prepare↔configure 契约（不变量）

机器域的「制品准备」与「配置」两段 [必须] 遵守**缓存契约**（`lib/baseline.env`）：**prepare 保证制品缓存就绪；configure 硬依赖缓存**（`from_cache`）。由此两条不变量：

- **[禁止] 准备段失败静默降级**：`prepare-*` 中制品准备失败 [必须] 使该能力单元 FAIL（`die`），[禁止] 以警告吞掉（`|| log` / `|| { log …; exit 0; }`），由 `单步失败即停` 阻断其后的 configure。合法**免准备**路径 [必须] 只有两条：制品已缓存（`bl_cache_has`），或机器已具备（`bl_satisfied`）；[禁止] 以警告替代失败、[禁止] 写死默认版本兜底。
- **破坏性动作 [必须] 在其稳定性校验之后**：configure 段 [禁止] 在校验前提之前做不可逆清理。校验判据 [必须] 与后续动作**自洽**——「机器已具备」是 **prepare 的免下载豁免**，**不是** configure 的安装前提（安装只从缓存读）；[推荐] **先取后拆**：拿到可装包之后才移除既有安装物。

> 后果：两段失败语义错配（prepare fail-open × configure fail-closed + 破坏性前置）会使幂等从「收敛到基线」退化为「**能力倒退**」——缓存缺时，先拆掉机器上活着的组件，再 `die`。

确定性校验：`tests/prepare-configure-contract.test.sh`（准备段不吞失败 / 清单条目即 die / 校验先于破坏，含负向用例）。

### 4.9 测试/守卫不得写死自身 skill 名（不变量）

skill 内的**测试 / 守卫** [禁止] 以字面量写死 skill 目录路径（如 `${ROOT}/skills/<名>/…`、`<声明面根>/skills/<名>/…`）；[必须] **由自身位置推导**：

```bash
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
```

> 后果：写死后任何一次 skill 改名都会让测试指向不存在的目录——实测在一次机器域拆分改名中，**2 个新增测试即因此双红**（`grep: …/skills/aind-machine/…: No such file or directory`），另有 7 处只是被 git 的目录改名顺带映射过去（下次改名同样会断）。**守卫自身 [必须] 遵守本条**（自推导根路径），否则它会被下一次改名一并打坏。

确定性校验：`skills/_shared/tests/check_skill_self_ref.py`（射程：`skills/aind-*/tests/*.test.sh`；含负向用例）。已知覆盖边界：不覆盖 `.py` 用例中以假名做的断言夹具、以及非 `tests/` 的脚本。
### 4.10 外部入口寻址供给（基域名派生 + 泛解析）

[必须] 供给**由机器面 `HOST` 派生**基域名 `BASE_DOMAIN = <HOST>.nip.io`（地址型是唯一形态），并以 `*.<基域名>` -> **本机地址**生成**泛解析配置**，令该机全部项目 / 分支的环境名（`host = <ns>.<基域名>`，派生规则见 `./norms/flow/AGENTS-deploy.md`）在配置层可按名寻址。

- [必须] 缺 `HOST` → 供给与就绪判定**报告并失败**（原因含键名），[禁止] 回落项目声明面或内置默认。
- [必须] `BASE_DOMAIN` 键**已退役**：机器面出现即报告「已退役」并失败，[禁止] 静默采用其值。
- [必须] 供给**同次发布机器寻址清单**（机制中立；落点见 `./norms/agents-defaults.yaml` 的 `machine` 段；含 `schema_version` / `host` / `base_domain`），作为机器对自身已供给配置的**只读观测**；[禁止] 人工另填清单内容。
- [必须] 就绪判据：清单存在 且 `host = HOST` 且 `base_domain = <HOST>.nip.io` 且 `base_domain` 与解析映射逐字一致；清单**缺位**或任一不一致 → 非零退出、原因含两值（fail-closed），[禁止] 降级为 advisory。
- [必须] 幂等：配置 / 清单内容一致即跳过写入与服务重启；重复执行结果一致。
- [禁止] 把基域名写进项目声明面（`deploy/envs/`）——基域名由 `HOST` 派生，不是可独立声明的机器事实。
- [必须] 判据只看**配置内容**：配置含 `*.<基域名>` -> 本机地址；解析服务与监听方式（**手段**）不写死，交 AI 依目标决定并留痕。
- [禁止] 消费方依赖解析机制（dnsmasq 文件名 / 服务名 / 配置格式）：只 [必须] 依赖**寻址清单**。
- [必须] 解析服务运行态与 `getent` / `dig` 解析结果只作 **advisory**，[禁止] 改变就绪结论——DNS 解析与网络可达属基础设施结果（保障边界见 `./norms/flow/AGENTS-deploy.md` §1.1）。

### 4.11 算力容量策略自管理

[必须] 供给为**算力消费者**写入容量策略：构建组件（`buildkitd`）的 CPU 上限。策略值以**机器声明面**（判据 `./norms/flow/AGENTS-deploy.md` §九）为准，缺省为上限 `400%`（8 核机约合 4 核，为共享机的其他消费者留余量）。策略应用 [必须] 幂等。

- 上限 [必须] 落在**实际执行构建的 cgroup**：`buildkit` 的 OCI executor 自建**根级** cgroup（`/buildkit/<id>`），**不在** `buildkitd.service` 的子树内——`CPUQuota` 只约束守护进程，[禁止] 把它当作构建上限（实测：8 路压测期间 unit 的 `cpu.stat` 仅增约 1.6 秒，`/buildkit` 增约 317 秒）。
- 因该 cgroup 位于根级、systemd 覆盖不到，上限 [必须] 由**供给写入的 systemd 单元**在 `buildkitd` 启动后写入 `/buildkit/cpu.max`（幂等、可 `systemctl` 查询）；[禁止] 人工或一次性脚本直写（会留下未声明的漂移）。
- 该根级目录 [必须] 由供给**主动创建**：executor 的根 cgroup 是 buildkit **首次构建时按需 mkdir** 的，守护进程启动后并不存在——oneshot 若只"等待它就绪"必然超时（实测 buildkit v0.33.1 等满 20s 仍无），随后整段供给中断。实测预建目录后构建正常、构建期子 cgroup 落在该目录下并受 `cpu.max` 约束。
- 判据 [必须] 是可观测的结果：unit 参数与 `/buildkit/cpu.max` 都与声明值一致，且构建期 `/buildkit/cpu.stat` 出现 `nr_throttled` 增量。

> 与 §4.6 对称：§4.6 管**增长**（磁盘），本节管**争用**（算力）。
> 缺省权威在 `./norms/agents-defaults.yaml` 的 `machine.buildkit_cpu_quota`（[禁止] 在脚本内写死字面默认）。

### 4.12 运行期观测（消费者 / 占用归因）

[必须] **运行期观测**以**消费者**为锚，与 §4.4 的观测面（以**写地点**为锚）**并列且用途不同**：§4.4 答"有什么、能否回收"，本节答"**谁在用、用了多少**"。二者同为**只读**。

- 粒度 = **消费者级（容器） + 执行器级（构建组件） + 整机**。容器口径 [必须] 取被供给组件的**自证端点**（`container_*`，按组件命名空间分面），而非另置第三方采集组件。
- **执行器级**（`buildkit` 的 executor）[必须] 经**自建 cgroup 采样 + 节点侧 textfile**（零新组件）补充：executor 自建根级 cgroup，既不进 containerd 命名空间、也不在 `buildkitd.service` 子树内，`container_*` 与 unit 口径都答不了它。采样 [必须] 幂等、只读 cgroup 文件、以 Prometheus 文本格式落盘供节点侧代理抓取。
- **unit 级 CPU 仍不在本轮**：[禁止] 承诺该口径——`systemd` collector 即使启用也只给单元状态、不含 CPU（本轮目标机该 collector 未启用，`node_systemd_*` 为 0）。**除构建执行器外**的非容器进程仅见于整机总量。
- 消费者级观测端点 [必须] 仅监听**回环**（组件监听多无鉴权）。
- 跨域交付仍按安全红线：机器域只读观测经**线下报告 + 人**，[禁止] 传递写指令。

**整机看板命名与归属**（本节与 §4.13 的看板同受本条约束）：

- **folder**：统一 `AINDops`；[禁止] 落在 Grafana 默认 General（与手工导入件混在一起就无法分辨归属）。
- **uid**：统一 `aindops-` 前缀并按域命名（`aindops-node` / `aindops-kube-state` / `aindops-kube-compute` / `aindops-observability` / `aindops-buildkit`）；[禁止] 沿用上游 uid（grafana.com 数字 id、个人前缀、哈希三套制式无法收敛）。
- **标题**：统一 `AINDops · <中文主题>`；上游件的英文原名 [禁止] 直接充当界面标题，须移入 `description`。
- **tags**：固定五项 `aindops` / `machine` / `source:<upstream|generated>` / `domain:<域>` / `machine:<HOST>`。
- **机器维度**：每张看板 [必须] 带 `machine:<HOST>` tag；`description` [必须] 写明机器与来源（上游件含 grafana.com id、原名与 revision）。
- **文件名**：统一 `<uid>.json`；[禁止] 文件名携带 grafana.com id / slug。
- **上游 revision**：来源为 grafana.com 的看板 [必须] 按**固定 revision** 下载，取值唯一来源为 `norms/agents-defaults.yaml` 的 `machine.grafana_dashboard_revisions`；[禁止] 使用 `revisions/latest`。

### 4.13 构建级观测（buildkitd 原生 instrument）

[必须] **构建级观测**走 buildkitd 原生 OTel 端点（`--debugaddr`，[必须] 仅回环；`v0.31.0` 起提供，上游 `#6736`）：

| instrument（OTel 名） | Prometheus 导出名 | 类型 / 标签 | 语义 |
|------|------|------|------|
| `buildkit.builds` | `buildkit_builds_total` | counter；status, error_code | 构建完成数（成败归因） |
| `buildkit.builds.steps` | `buildkit_builds_steps_total` | counter；kind | 构建步数（completed / cached / total / warnings） |
| `buildkit.build.duration` | `buildkit_build_duration_seconds` | Base2 指数直方图；status | 构建耗时（导出为 native histogram；文本端点呈 classic buckets） |

- 名称权威 = 上游 `#6736`（`docs/metrics.md` 运营指南为未合并 follow-up，以 PR 内定义为准）。
- [禁止] 引入第三方构建指标 exporter（自有指标名与原生 instrument 不兼容，另需常驻组件）。
- 构建级面板 [必须] 由**供给生成**（配置即代码；`uid` / `title` 的固定与命名规则见 §4.12，[禁止] 在本节另立一套）；duration 面板经 classic buckets 表达式可绘（`histogram_quantile` / `_sum` ÷ `_count`），[禁止] 留空 panel。
- 端点消费者仅本机 Prometheus；[禁止] 监听公网。

### 4.14 共享测试 runner 镜像供给（测试基础设施平台件）

[必须] 供给含**共享测试 runner 镜像**能力单元（`ensure-runner-images`，pre = `ensure-artifacts` + `ensure-buildkit`）：以 buildkit 构建基座（python / node / go 栈）+ 测试工具链（pytest / vitest / go test / bash / ssh / git）的 runner 镜像，推送本地 registry，供各项目测试 Job 作执行载体（挂载 worktree、零镜像构建的测试路径）。

- [必须] 镜像引用（基座 / 本地名）来自 `agents-defaults.yaml` machine 段（`runner_*` 六键：`runner_<栈>_base` / `runner_<栈>_image` × python / node / go，由调用方注入）；本地名 = `<REGISTRY>/<规范路径>`，tag 不可变（`norms/flow/AGENTS-deploy.md` §十）。
- [必须] runner 的工具链版本与 `toolchain` 段（`./norms/agents-defaults.yaml`）**单点对齐**：[禁止] 为 runner 另设独立版本键（多一个可独立漂移的值来源）。
- [必须] 基座自带工具链的语言（如 go）[禁止] 在镜像内再装一份：安装第二份同语言工具链会破坏「基座即版本」的同源要求，只补测试侧依赖（bash / ssh / git / curl / jq 与包管理加速源）。
- [必须] 构建期包依赖走**加速镜像源**（apt / pip / npm / GOPROXY 镜像 ARG 内置于 payload，见 `norms/flow/AGENTS-deploy.md` §十）。
- [禁止] 将 runner 镜像定性为**应用制品**：应用 [禁止] 以其为构建基础镜像、[禁止] 进任何项目镜像清单；其回收不在 ns 启发式应用镜像删除口径（带 tag 镜像机器域本就不回收，随机器生命周期存续）。
- [必须] 就绪判定含「测试runner镜像」项（本地 registry 目录可达性）；缺失时非零并给出可操作原因（指向 `ensure-runner-images`）。

### 4.15 宿主基线（下限语义 + 入口门禁）

[必须] 机器宿主基线以**下限**表达（`norms/agents-defaults.yaml` 的 `machine.host_baseline` 四键：`os_family` / `os_min` / `kernel_min` / `apparmor_min`，由调用方注入并经 `lib/common.sh` 的 `AM_MACHINE_ENV_KEYS` 转发）：判据一律为**实测 >= 下限**，[禁止] 任何一处写回等值匹配（`24.04|26.04`、`= 7.0.0`）——下限语义使合规机器不因「比基线更新」而被判红。

- **期望值单一来源**：断言清单 `lib/host-baseline.env` 为「名称 | 远端只读探针 | 比较方式 | 期望键」四段式，[禁止] 在清单内写版本字面量；版本比较器 `lib/version-compare.lib.sh` 的 `am_version_ge` 为目标侧与控制侧**同一实现**（随 `am_pipe_payload` 串接下发），[禁止] 依赖 `dpkg --compare-versions`（控制侧可能无）或 `sort -V`（行为需另验）。
- **门禁在入口、分级执行**：门禁 [必须] 位于 `provision` 入口（`--plan` 之后、机主闸门 G7 之前），[禁止] 做成能力单元（见 §4.1 不变量）；**全量供给硬拦**（零写流量，退出码 `4`），**`--only` 软告警放行**（偏离项记 `WARN` 并继续）——定向修复不得被基线拦死，否则「先在旧机上装监测」这类合法动作无法落地。
- **失败输出自带出路**：门禁拒绝时 [必须] 同时给出三条出路（升级基线 / 重建机器 / 走 `--only` 定向修复），使门禁本身承担决策记录职责。
- **判定分两层**：静态判定 = OS 家族 / OS 版本 / 内核 / AppArmor 四项下限比较（`check` 的 `OS发行版` / `OS版本` / `内核基线` / `AppArmor`）；行为判定 = 运行时**实际生效**的 AppArmor 约束非受限（§4.15 容器侧覆盖面 + ingress L2），[禁止] 只判静态而把「配置正确、行为仍被拦」当作达标。

**统一配置（两条覆盖面，均不可省）**：

- **CRI 覆盖面**：`containerd` 配置的 CRI 段置 `disable_apparmor = true`——覆盖**全部 k8s 工作负载**（含共享机上的租户 pod）。只做 k8s 对象标签（`appArmorProfile`）不够：标签能否生效取决于 CRI 是否施加 profile。
- **nerdctl 覆盖面**：非 k8s 容器（registry / registry-ui 等 `nerdctl run`）不受 CRI 开关管辖，[必须] 逐处显式 `--security-opt apparmor=unconfined`。
- **两条覆盖面的差异**：CRI 开关是**机器级、一次到位**的（覆盖此后全部 k8s 工作负载含租户，包括 ingress-nginx），但**管不到** `nerdctl run` 起的容器；后者只能逐处加参数，新增 `nerdctl run` 容器时 [必须] 同步补参数（`tests/apparmor-unification.test.sh` 以计数守卫，漏一处即红）。
- **`appArmorProfile` 是铭牌而非防线**：当 CRI `disable_apparmor = true` 时，k8s 对象上的 `securityContext.appArmorProfile` [禁止] 被当作有效约束——真正决定行为的是 CRI 开关；保留该字段只为声明意图与在开关回退时仍有保护，[禁止] 以「已设 `appArmorProfile`」作为行为判定的依据（行为判定见 §4.15 判定分两层）。
- [禁止] 以「把宿主机 AppArmor 整体关掉」代替上述两条：机器级关闭会波及共享机上**所有**租户，且把故障原因从可见变为不可见。

**为何放弃机器级 AppArmor（依据）**：Ubuntu 26.04 的内核 `7.0.0` 线上，`ingress-nginx` 的 reload 子进程（`check-status`）向主进程发 SIGHUP 被 AppArmor 以 `apparmor="DENIED" operation="signal"` 拒绝，表现为 controller 日志反复 `Error reloading NGINX`、配置不生效而 pod 仍 `Ready`（同组件在 Ubuntu 24.04 / 内核 `6.8.0` / AppArmor `4.0.1` 上正常）。以 CRI `disable_apparmor` + `--security-opt apparmor=unconfined` 收敛后，同一机器出现 `Backend successfully reloaded`，数据面恢复 200。

**ingress 显式面（五项）**：本仓对 ingress-nginx 只声明自己负责的五处，[禁止] 接管整份上游清单（上游版本推进时差异由 owner 决定，[禁止] 由供给段暗改）：

| 面 | 取值 | 为什么必须显式 |
|----|------|----------------|
| `hostNetwork` | `true` | 上游清单无此行；不声明则入口不监听宿主端口 |
| `securityContext.appArmorProfile` | `Unconfined` | 铭牌（见上），保证开关被回退时不立刻复发 |
| `dnsPolicy` | `ClusterFirstWithHostNet` | 上游默认 `ClusterFirst`，与 hostNetwork 不匹配（DNS 走 pod 网段解析器） |
| rollout 容忍 | 超时即失败（`INGRESS_ROLLOUT_TIMEOUT`，[必须] ≥ 优雅期 + 调度余量） | [禁止] `|| log` 把升级失败降级成提示——那会把「就绪」判给没起来的控制器 |
| 更新语义 | Recreate（单副本 + hostNetwork ⇒ 同节点只能一个实例 ⇒ `maxSurge` 用不上，断服窗口 ≈ `terminationGracePeriodSeconds`） | 无人声明时会被误读成滚动更新，从而低估断服窗口 |

**判据梯度（L1 → L2 → L3，[禁止] 以低层代替高层）**：L1 对象存在（deployment / ingressclass 在）→ L2 就绪且**实际生效的标签非受限**（pods Ready + rollout 完成 + 容器标签非受限 profile）→ L3 数据面通（带 `Host` 头请求非 5xx + 日志无 `Error reloading NGINX`）。本次故障期间 L1 为绿、L3 为红——故 [禁止] 以 L1 单独作为对外可达的判定依据。

**回退条件**：当 containerd 或 AppArmor 修复了该 stacking / signal 约束行为（在目标版本上复验 reload 不再被 `DENIED`），[必须] 重新评估是否恢复受限 profile——本条规定的是**当前版本组合**下的收敛手段，不是永久立场。

**已登记债务（115 曾长期不合规——2026-11-07 已关闭）**：机器 `115` 在 2026-11-06 实测为 `24.04` / `6.8.0-142` / AppArmor `4.0.1`，低于基线三项，当时按**已知长期不合规**登记，不为其开 per-host 例外（例外会把「机器不对」变成「配置问题」，门禁失去意义）：

- 当时的后果：全量 `provision` 在 115 上 `exit 4`（零写流量，不可初始化）；`check` 的 `OS版本` / `内核基线` / `AppArmor` 三项长期红；ingress 在该机上反而正常（同组件在旧内核 + 旧 AppArmor 上不受此约束），[禁止] 据此把基线降到 24.04。
- 三条出路（保留为拒绝时的通用出路）：① 升级基线（须附复验依据，走人裁决）；② 重建机器为当前基线；③ 长期只经 `--only` 定向修复（含 `--only ensure-host-watch` 装监测，使它能自己报出不合规）。
- **关闭依据（2026-11-07 实测）**：115 已为 `ubuntu 26.04` / `7.0.0-43-generic` / AppArmor `5.0.2` / `dpkg --print-architecture=amd64`，四项基线全 PASS——升级由机主侧完成，本次变更 [禁止] 记作自己做过升机。按关闭条件本条移出债务。
- 关闭后的**副作用（留下登记）**：115 不再天然是"不合规负样本"，负向路径的证据改由桩测承担——`tests/host-baseline-gate.test.sh`（门禁 `exit 4` 且零写流量）与 `tests/check-host-baseline.test.sh`（`24.04` → 三项 FAIL）。[禁止] 为了"有个负样本"去把任何机器降级或临时改基线之外的用途。
- 复核锚点：本条只描述**一次已发生的事实**；若 115 再次低于基线，[必须] 按原三条出路重新登记，[禁止] 以"历史已关闭"当作豁免。

### 4.16 系统版本漂移监测

[必须] 系统版本监测是**独立能力单元**（`ensure-host-watch`，`pre` 空、`risk` 空，payload `configure-host-watch.sh`）：它只读宿主值、只写自有状态文件与指标，[禁止] 并入 `configure-monitor`。

**规定（三条探针 + 下限比较 + 快照字段）**：

- **探针三条**：`/etc/os-release` 的 `ID` 与 `VERSION_ID`、`uname -r`、`apparmor_parser --version`；`apparmor_parser` 缺失记「未安装」，[禁止] 留空值（空值会被误读成「与上次一致」）。
- **比较同源**：与 §4.15 四键**同源同判**（`os_family` 等值，其余 `ge` 下限）；比较器由 payload 内的 `am_version_ge` **导出**到机器上，[禁止] 在机器上另抄一份实现（两套实现 = 两套判据，早晚分叉）。
- **快照字段**（`/var/lib/aindops/host-baseline.state`，**原子写**：临时文件落 `.tmp/` 后 `mv -f`）：`CHECKED_AT` / `OS_FAMILY` / `OS_VERSION` / `KERNEL` / `APPARMOR` / `BASELINE_OK` / `BASELINE_DETAIL` / `DRIFT` / `DRIFT_FIELDS`。
- **指标**：`aindops_host_baseline_ok` / `_drift` / `_checked_at_timestamp_seconds` 落 node_exporter 的 textfile 目录（与 `node_exporter` 的 `--collector.textfile.directory` **同值**，`tests/host-watch.test.sh` 守卫防分叉）；目录自建，[禁止] 依赖 `ensure-monitor` 是否跑过。

**调度**：`host-baseline-watch.service`（`Type=oneshot`）+ `host-baseline-watch.timer`（`OnBootSec=2min` / `OnCalendar=hourly` / `Persistent=true` / `AccuracySec=1min`）；`systemctl enable --now`。**新鲜度判据 = 2 个周期**（`CHECKED_AT` 超过 2 小时即判「监测停摆」），避免单次抖动被判停摆、也避免真停摆长期无人知。

**判据分裂（合规项 vs 监测项）**：

| 判定项 | 回答的问题 | 何时红 |
|--------|-----------|--------|
| `OS发行版` / `OS版本` / `内核基线` / `AppArmor` | 这台机器**该不该用** | 任一下限不达（115 长期红，登记债务） |
| `系统版本监测` | 监测**自己有没有活着** | 状态文件缺失 / `CHECKED_AT` 超过 2 周期 / 状态值与本次实测不一致（防监测脚本与 `check` 悄悄分叉） |

漂移（`DRIFT=1`）**只记不判红**：进 `check` 的 detail 与 `aindops_host_baseline_drift` 指标，由告警通道按需取——版本变化本身不是故障，故障是「变了且行为不对」。

**为何独立于 `MONITOR`**：`MONITOR` 是声明面开关，`off` 时 `ensure-monitor` 不在计划里；监测若挂在它名下，关掉监控就把「机器变了没人知道」这条能力一起关掉，而本次事故正是「没人知道」。

**监测面边界**：监测面止于基线三键，[禁止] 纳入 `dpkg` / apt 历史的包集合全量指纹——三键正是基线本身，全量指纹会把任何一次安全更新都算漂移，而仓库对此没有「该怎么办」的答案（没有消费者的问题会退化成噪声）。**关闭条件**：出现「包集合漂移导致工作负载故障、且三键全绿」的二次事故时，才引入全量摘要与差异归因。

**与其他段的关系**：与 §4.15 的门禁同源同判（同一清单、同一比较器），但**职责不同**——门禁拒绝进入，监测回答「基线有没有漂移」；[禁止] 把监测当门禁的替代（监测不能阻止一次供给）。

### 4.17 专用样本机与样本窗口（`stale-sample-window`）

**样本窗口**是在**专用样本机**上构造真机 stale 样本的瞬时破坏性窗口：窗口内停 kubelet（冻结该机全部集群工作负载），由**有界 TTL** 自动启回。它是**过程型意图**（§八.2），[禁止] 进入基线能力集（`scripts/provision/capabilities.tsv` 零新增；理由见 change `stale-sample-machine-capability` design D2）。

**声明面（机器事实，[禁止] 脚本默认）**：

- `SAMPLE_MACHINE=on` 表示本机为**专用样本机**（同机无其他租户）；缺键 / `off` = 非样本机。该键是**机主断言**，[禁止] 在共享测试机 / 生产机声明。
- `SAMPLE_WINDOW_TTL_SECONDS` 在 `on` 时 [必须] 为 **[60, 86400]** 秒的整数（无脚本默认；缺键 / 越界即拒绝开窗）。`sample open --ttl` [必须] ≤ 该声明值且 ≥ 60。
- 样本窗口 [必须] 显式 `--machine`；[禁止] 缺省取 `machines/active`（共享测试机常是 active）。

**入口级 G7（不豁免、不新增机制）**：

- 停 / 启 kubelet 仍按**环境级破坏**过机主闸门（入口级形态同 `scripts/reclaim/retire.sh` 的 `am_owner_gate`，不进 `capabilities.tsv` 的 `risk` 列）：任何写流量发出前 [必须] 出确认单并 HOLD（退出码 3），凭**确认单印出的回执码**二次调用放行；`--yes` 一段式不构成放行。
- 闸门 [必须] 满足 `OWNER_GATE=on`（缺键 ≡ on，fail-safe）；显式 `off` 的机器 [禁止] 开窗。`close` / `status` 不受该项阻塞（恢复动作不得被闸门开关拦住）。
- 确认单 [必须] 逐字展示 `--sample-ns` 与 TTL，并载明后果（`lib/common.sh` 的 `am_env_consequence stale-sample-window`）与**现场租户证据**：非基线 ns = 全部 ns − 基线集合 − `--sample-ns` [必须] 为空；`LOCAL_PATH_DIR` 最近占用 [必须] 为空。取证只读，失败即拒绝（不猜）。
- `--sample-ns` [必须] 为被测分支派生的 `ns`（派生规则见 `./norms/flow/AGENTS-deploy.md` §四；机主对照计划批准），仅作租户证据扣除项；[禁止] 用它隐藏其他租户。

**有界回退与状态**：

- 开窗前 [必须] 只读核对前置：`ensure-k8s`（`/etc/kubernetes/admin.conf` 存在）与 `ensure-kubelet-autostart`（`kubelet` 为 `enabled`）= 已满足；`systemd-run` 不可用即拒绝开窗（[禁止] 无可自动回退的停服窗口）。
- 开窗写动作 = 先安排 `systemd-run --on-active=<ttl>` 定时回退（到点 `service:start kubelet` 并清状态；失败即拒绝开窗、不进入停服）+ `service:stop kubelet` + 窗口状态文件（`STATUS` / `MACHINE` / `SAMPLE_NS` / `TTL_SECONDS` / `OPENED_AT` / 前后 kubelet 态 / `RECEIPT` / `TIMER_UNIT`）；停服后任一步失败 [必须] 取消定时器并立即启回 kubelet。动作 [必须] 留痕（G6：机器 / 范围 / 回执 / 前后 kubelet 状态）。
- 关闭 [必须] 幂等：启回 kubelet + 清状态与定时器 + 末段只读 `check`；已关闭窗口的重入为 no-op。会话中断 / 机器重启由定时回退与 `ensure-kubelet-autostart` 兜底。
- 同一机器同一时点 [禁止] 叠加第二个窗口（已有窗口状态即拒绝开窗）。

**边界（不引入生产破坏面）**：

- 窗口只做 `service:stop` / `service:start` 于机器作用域单元 `kubelet`；[禁止] 创建 workload、写应用对象、删应用制品、向项目域传递写指令。
- 真机 stale 夹具与 `recycle` 属**项目域**，由消费方在自己的分支派生 `ns` 内按「测试验证类受控变更动作」执行；机器域只停 / 启 kubelet。消费方边界见 `./norms/flow/AGENTS-deploy.md` §3.2（该节 [禁止] 复述本节规则）。
- [禁止] 共享测试机 / 生产机开窗；[禁止] 以改系统时间构造 stale；[禁止] 为停 kubelet 申请红线豁免或扩展 `act` 机制闭集（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）。
- 本节的机器窗口规则是**唯一权威**；`./norms/flow/AGENTS-deploy.md` §九 只写样本机声明口径（机器事实、显式 `--machine`、不写项目声明面），[禁止] 在此另立声明面归类。

## 五、不变量地板（确定性，写死 + 可校验）

| 护栏 | 内容 | 守护不变量 |
|------|------|-----------|
| G1 单一归属 | 目标须机器域；命中应用 / git / 他人 → 拒绝；**未归类保守拒绝** | 单一归属 |
| G2 可逆性 | 不可逆动作 → 拒绝并交人 | 不可逆交人 |
| G3 组件路由 | 组件独占数据 且机制=`fs` → 拒绝，改走组件机制 | 数据保全 |
| G4 确认 | 破坏性动作 → 显式确认 | 显式驱动 |
| G5 入口 | 仅 aindops；不下发跨域写指令 | 入口 / 跨域只读 |
| G6 留痕 | 无记录 → 动作失败 | 决定留痕 |
| G7 机主闸门 | 环境级破坏动作 → 确认单（含租户证据）+ 回执两段式，HOLD 拒绝 | 环境破坏经机主知情放行 |

- [必须] 组件独占数据的**保护集合**由**机器自证推导**（`systemctl show … StateDirectory/DataDirectory/LogsDirectory`）叠加声明面，[禁止] 仅靠人工枚举维护。
- [必须] 路径归属只编码**稳定边界**：`~/.aindops/worktrees/*` = **分支域**（有主不碰、无主交孤儿）；`~/.aindops/repos/*` = **机器域，仅 `decommission` 清**（D7）；`~/.aindops/tmp/*` = **一次性域**（项目的一次性工作产物：验证用日志 / 脚本 / 临时 env；用后即清，机器域可整体清）；应用域边界含 `/var/log/pods`、`/var/log/containers`、`LOCAL_PATH_DIR/pvc-*`。
- [禁止] 机器域选择性删除应用制品（应用镜像）。

### 五.1 归属判定的锚与边界（G1 补充）

- [必须] **G1 的判定锚 = `(机制, 操作, 目标)` 三元组**：归属判定 [必须] 对机制闭集（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）可表达的**每个**组合给出确定域（`machine` / `branch` / `app` / `unknown` 之一），[禁止] 因「目标不是路径」而落空；判不出即**实现缺口**，[必须] 停下报告并给出显式原因（[禁止] 以「未归类」静默掩盖）。
- [必须] **判定维度放宽 ≠ 归属放宽**：判不出域（未归类）[必须] 保守拒绝；[禁止] 以「现在能判定了」为由放行**有主**对象。
- [必须] 非路径对象的归属与路径同源——**能自证的自证，不能自证的要求声明，声明缺失即未归类**：
  - **镜像引用**（`runtime:rmi`）：**无 tag** 的悬空镜像（`sha256:<digest>`）= 机器域（机器自证）；**带 tag / digest** = 应用域（节点 / 应用镜像归入口，[禁止] 机器域选择性删除）。
  - **命名空间**：ns 归**应用 runtime 域**（写权见 `./norms/flow/AGENTS-deploy.md` §二.2/§八），机器域对环境层只读；机器域**无权判主**（判主 = 分支台账 × 归属标注，项目域知识）→ 选择性删除**恒拒**，机制闭集**不含**逐个删 ns 的动作；**集群 reset / 机器退役的非选择性清空**不受此限（机器生命周期档，不经 G1 判主）。
  - **单元 / 包**（`service:stop` / `service:disable` / `package:purge`）：命中**机器作用域清单**（机器声明面键 `MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES`，声明面判据 `./norms/flow/AGENTS-deploy.md` §九）= 机器域；清单**缺失或未命中** = 未归类（保守拒绝，[禁止] 猜）。
  - **集群档**（`cluster:reset`）：目标 = 节点集群状态（本 skill 供给）= 机器域；不可逆由 G2 交人处置，不由 G1 拦。
- [禁止] 把域规则写在调用方（观测面 / 执行面各留一份）；域判定 [必须] **单一权威** = `lib/floor.lib.sh` 的 `fl_owner_classify`，观测面与执行面 [必须] 共用。

### 五.2 机主闸门（G7 补充）

[必须] 破坏性动作分两档：**环境级破坏**（集群 reset / 重建、机器退役 / 软拆档等超出单项目作用域或不可在环境层恢复的动作）与普通破坏（G4 档）。环境级破坏 [必须] 过**机主闸门**——确认单 + 回执**两段式**：

- **注册表双轨**：能力单元级 = `capabilities.tsv` 第 4 列 `risk=env`（provision 计划预检，§四.1）；机制动作级 = `lib/floor.lib.sh` 的 `FL_ENV_DESTRUCTIVE_OPS`（act 路径远端 G7 判定；[必须] ⊆ G4 破坏集合，初版空 = 行为不变，闭集扩展位）。机器退役 / 软拆档在回收入口（`scripts/reclaim/retire.sh`）**控制侧直标**，不入 TSV。
- **开关**：机器声明面 `OWNER_GATE`（声明面判据 `./norms/flow/AGENTS-deploy.md` §九）——**未声明 ≡ on**（fail-safe），显式 `off` 才回退既有 G2 / G4 行为；声明面是权威（压过环境临时值）。
- **两段式**：闸门 on 时，环境级破坏动作**任何写流量发出前** [必须] 出**确认单**并**拒绝执行**（HOLD，provision / 回收档退出码 3）。确认单 [必须] 载明：机器、计划范围、后果声明（[禁止] 以「幂等」表述替代，如 [必须] 点名「将 kubeadm reset 并重建集群，抹除全部 ns/workload/PVC 对象」）、**现场租户证据**（非基线 ns = `kubectl get ns` − 基线集合；PVC 宿主占用 = `LOCAL_PATH_DIR` 最近占用；ssh 只读取证，[禁止] 任何写动作）与**回执码**。取证失败 [禁止] 编造——记「未观测（原因）」，**仍 HOLD**。
- **放行**：[必须] 凭**绑定计划范围与当日日期的回执码**（`og-<8hex>`，machine + 排序范围要素 + 当日日期短哈希）二次调用（`--owner-confirm <码>`）；范围或日期变化回执即失效；证据不进哈希（证据给人看，出单现采现印）。一段式 `--yes` **不构成放行**。闸门 on 且回执放行时**吸收**能力集级确认（不双确认）；闸门 off 或无环境级单元走既有确认，但确认文案 [必须] 点名后果。
- **[禁止] 未向人出示确认单前计算或猜测回执码**。回执码是「强制知情 + 强制停顿」的机制化，**不是密码学授权**——绕过人自算回执 = 违反本红线，G6 留痕可审计追责。
- **防疲劳边界**：[禁止] 把入口 ns 级回收（项目前缀 + 归属断言 fail-closed）与 G4 级普通破坏纳入闸门。

## 六、停止纪律

- [必须] 目标机不可达 / 凭据缺失 → 停下报告；[禁止] 臆断。
- [必须] 未归类对象 → 停下报告；[禁止] 加宽通配符自动删（禁规则增生）。
- [必须] 动作失败 → 记原因、继续其他对象（不阻断）；[禁止] 用不可逆手段绕过失败。
- [必须] 破坏性动作未确认 → 停。

## 七、判断指令（AI 裁决循环）

对观测出的每个候选对象：

```
1. owner ?   机器 / 入口(应用) / 看管(git) / 人
     owner != 机器 -> 只报告 + 交接, 不写                      (G1)
1b. 目标形态 ? 路径 / 非路径（单元 / 包 / 镜像引用）—— 判域 [必须] 与执行面同一函数
     路径   -> 按稳定边界判域（保护集合 / 应用域 / 分支域 / 未归类）
     非路径 -> 按形态判域：无 tag 镜像 = 机器域；带 tag/digest 镜像 = 应用域；
               命名空间 = 应用域恒拒（ns 非机器域，选择性删除不在机制闭集）；
               单元 / 包 = 命中机器作用域清单才机器域，否则未归类
     判不出 -> 停下报告（未归类），[禁止] 臆断                (G1)
2. 可逆性 ?  可再生(重下/重建) / 不可逆
     不可逆 -> 提议给人, 不自动执行                            (G2)
3. 机制 ?    哪个平台机制适用
     组件独占数据 -> 用组件原语, 禁 fs                         (G3)
4. 记录 {对象, owner, 机制, 操作, 目标, 依据} -> 确认 -> act -> 报告 (G4/G6)
```

依据来源：**目标（用户意图）+ base-definition（价值序 / 不变量 / 委托边界）+ safety-redlines**。**意图与 `pre`** 见 §八。

## 八、意图词汇（选择型 / 过程型）

**意图**是用户说得出的话（"回收构建缓存" / "清理机器预留" / "退役这台机器"）。
其行为 [禁止] 固化在独立脚本里：

- **选择型意图**：由 AI 依【目标 + 基础定义 + 不变量】**组合 `act`** 兑现（清什么、清哪些、按什么顺序，AI 现场判断并留痕）。
- **过程型意图**：表达为一组**带前置条件（`pre`）的步骤**；真正的依赖顺序写在 `pre` 里，[禁止] 固化为线性脚本；AI 依 `pre` 作拓扑排序（偏序）。

判定依据：本文件 §四（能力面）/ §五（不变量地板）+ `../../../<声明面根>/skills/_shared/references/base-definition.md`。

### 八.1 选择型意图（AI 组合 `act`）

| 意图（用户语） | 典型组合 | 说明 |
|----------------|----------|------|
| 回收构建缓存 | `act runtime prune /var/lib/buildkit` | 经组件 GC（`buildctl prune`）；[禁止] 直删 `/var/lib/buildkit` |
| 回收系统日志 | `act service vacuum-journal /var/log/journal --arg <尺寸>` | 经组件原语；`/var/log/pods`、`/var/log/containers` 属应用域，[禁止] 触碰 |
| 清理机器预留 | observe 出 `machine/intermediate` 项 → 逐个 `act fs rm <path>` | 白名单由 observe 依来源线索判定，非人工枚举 |
| 制品销毁 | `act fs rm <CACHE_DIR>` | 只清机器自证二进制缓存 |
| 孤儿回收 | 悬空镜像 `act runtime rmi sha256:<digest> --intent orphan --yes`；无主 worktree `act git worktree-remove <wt> --intent orphan` | 只收**无主**；有主（分支在 / 镜像带 tag）[禁止] 触碰。**ns 不在孤儿回收口径**（归应用 runtime 域，机器域对环境层只读、无权判主；残留回收走项目侧入口 `recycle`） |
| 脏机器收敛 | 组合 `package` / `service` / `fs`（卸 docker / 旧监控 / GPU 桥接 / ollama …） | 单元 / 包 [必须] 在**机器作用域清单**（`MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES`）内；对象与顺序由 AI 依机器现状判断 |

#### target 形态（非路径对象）

`act` 的目标不都是路径。归属判定按 `(机制, 操作, 目标)` 三元组判域（唯一权威 §五.1）：

| 机制:操作 | target 形态 | 归属 |
|-----------|-------------|------|
| `runtime:rmi` | `sha256:<digest>`（无 tag 的悬空镜像） | 机器域（可回收；破坏性须 `--yes`） |
| `runtime:rmi` | 带 tag / digest 的镜像引用（`<REGISTRY>/…` / `docker.io/…`） | 应用域（归入口，[禁止] 机器域回收） |
| `service:stop` / `service:disable` | 单元名 | 命中机器作用域清单 = 机器域；否则未归类 |
| `package:purge` | 包名 | 同上 |
| `fs:*` / `git:*` / `runtime:prune` / `service:vacuum-journal` | 路径 / worktree | 按稳定边界（保护集合 / 应用域 / 分支域 / 未归类） |

> 例：`machine.sh act --mech runtime --op prune --target /var/lib/buildkit --yes`
> 报告以**机制字段**呈现（owner / 可逆性 / 机制 / 操作 / 目标 / 依据 / 结果）。

### 八.2 过程型意图（`pre` 表达的偏序）

[必须] 每个步骤声明 `pre`；无 `pre` 约束的步骤可任意排序。

#### 意图：`reset-cluster`（重置集群档）

| 步骤 | 动作 | `pre` |
|------|------|-------|
| kubeadm-reset | `act cluster reset` | 存在 `/etc/kubernetes/admin.conf`（集群已初始化） |
| k8s-init | 重新供给集群（能力单元 `ensure-k8s`） | **不存在** `/etc/kubernetes/admin.conf`（即已 reset / 未初始化） |

#### 意图：`decommission`（机器退役）

| 步骤 | 动作 | `pre` |
|------|------|-------|
| stop-services | 停控制面 / 监控 / 运行时 | 无 |
| kubeadm-reset | `act cluster reset` | 存在 `/etc/kubernetes/admin.conf` 或 `kubelet` 在跑 |
| keep-cache | 保留制品缓存（不清 `REGISTRY_DATA_DIR` / `CACHE_DIR`） | 无 |
| retire-clone | 提示可移除 base clone（`~/.aindops/repos/<project>.git`，D7：机器域仅退役清） | 无 |

#### 意图：`stale-sample-window`（专用样本机窗口）

| 步骤 | 动作 | `pre` |
|------|------|-------|
| preflight | 只读核对：显式 `--machine` / `SAMPLE_MACHINE=on` / TTL 有界 / `OWNER_GATE=on` / 租户证据（扣 `--sample-ns`）/ `systemd-run` 可用 / 前置能力 | 无（只读；`ensure-k8s` 与 `ensure-kubelet-autostart` [必须] 已满足，否则拒绝） |
| open-window | 安排定时回退 + `service:stop kubelet` + 写窗口状态 + G6 留痕 | `ensure-k8s` 与 `ensure-kubelet-autostart` 已完成；preflight 通过；G7 回执已到；`systemd-run` 已成功 |
| stale-hold | 窗口保持；消费方在自己的 `ns` 内构造夹具并等 stale；机器域只读观测 | open-window |
| close-window | `service:start kubelet` + 清状态与定时器 + 只读 `check` | open-window（或已关闭）；幂等 |

> 拓扑插入点：作为 `ensure-k8s` 与 `ensure-kubelet-autostart` 这两个既有单元的**下游消费者**，[禁止] 向 `capabilities.tsv` 增节点（`ensure-kubelet-autostart` 是崩溃 / 重启后的回退保证，`ensure-k8s` 是集群存在性前置）。

> [禁止] 把上述顺序固化为线性脚本——顺序由 `pre` 决定，其余交 AI 排序并留痕。

**最后更新**：2026-12-07
**版本**：0.18
**相关文件**：../SKILL.md、`./norms/flow/AGENTS-deploy.md`（部署契约 / 分工边界）、`../../../<声明面根>/skills/_shared/references/base-definition.md`
