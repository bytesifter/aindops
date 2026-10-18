# and-machine-manage 机器域行为标准（skill 内部唯一权威）

本文档是 `and-machine-manage` skill 的**行为标准唯一权威**：定义**机器域**（测试机的**机器供给 / 修复 / 观测 / 执行**）的判定与动作规则。本文件随 skill 分发，运行时直接引用执行，不依赖项目规范体系。

**边界**：本 skill 只做**机器域**（机器供给 / 修复 / 观测 / 执行）；项目侧部署归项目 `deploy/deploy.sh`；目标机 git / worktree 的建删归收口 / 看管三件套。本文件 SHALL NOT 定义项目部署或本地对象规则。

> **形态**：本 skill 是**能力单元 + 观测 + 执行 + 不变量地板**，判断交 AI。判定依据还包括 `../../../.opencode/skills/_shared/references/base-definition.md`（价值序 / 不变量 / 委托边界）与 `safety-redlines.md`。规则按 **不变量 / 流程 / 手段** 三分（见 `./AGENTS-skill.md` §四）：不变量写死并配确定性校验；**手段 [禁止] 写死**，交 AI 依「目标 + 基础定义」决定并留痕。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `and-machine-manage` skill 分发）
- 执行入口：**仅 andops 仓库**（`.opencode/skills/and-machine-manage/`）；非 andops [必须] 拒绝
- 操作对象：`.opencode/machines/` 声明的机器（由显式 `--machine` 指定）
- 加载条件：执行 `and-machine-manage` 时加载

## 二、分工边界与协调顺序

[必须] 目标机写操作的**分工**（git 归 skill / runtime 归入口 / 机器供给归 and-machine-manage）的**单一权威**见 `./norms/AGENTS-deploy.md` §二、§三，本文件不复述。

协调顺序：**机器就绪（本 skill，人工触发）→ 目标机 git worktree（项目侧 skill）→ 应用 runtime（入口）**。

## 三、机器配置（`.opencode/machines/`）

- [必须] 机器配置落**本仓** `.opencode/machines/<machine>.env`（非密）+ `<machine>.secrets.env.age`（密钥，age 加密）。
- [必须] 机器由调用者**显式指定**（`--machine <名>`）；缺省取机器层指针 `.opencode/machines/active`。[禁止] 默认绑定单一「当前机」以外的隐式选择。
- [禁止] 读其他项目仓的机器配置（项目内部闭环、禁止跨仓依赖）。
- [必须] 密钥在**目标机**解密；明文 [禁止] 入库。
- [禁止] 把**项目派生项**写进 `.opencode/machines/`——机器面只装**机器作用域**参数。
- [必须] 机器**出网事实**在声明面声明：`DNS_SERVERS` 与 `PROXY_ENABLE` / `PROXY`；其**应用**的唯一权威见 §四.4。
- [必须] **面向人的服务面开关**在声明面声明：`MONITOR`（监控栈）与 `REGISTRY_UI` / `REGISTRY_UI_PORT`（本地 registry UI）；缺省 `on` / `5001`，off = 该面**整体 no-op 且不播报地址**。对外可达端点 [必须] 满足 §四.7 四闭合。
- [必须] 机器**外部入口寻址**在声明面声明：`BASE_DOMAIN`（基域名）；其**应用**（`*.<基域名>` → 本机地址）的唯一权威见 §四.10。缺声明即**不就绪**，[禁止] 回落项目声明面（`deploy/envs/`）或内置默认。
- [必须] **声明面是护栏锚**：`lib/baseline.env`（机器基线）与 `AGENTS-deploy.md` §五（目录约定）是护栏判定的输入，[必须] 准确（schema 齐、禁项目派生项）。
- [必须] **键集与默认值落点**：本面装**覆盖**；**缺省值**的唯一点是 `./norms/agents-defaults.yaml` 的 **`machine` 段**（按五节组织：`images` / `versions` / `dirs` / `net` / `thresholds`，对应 design D7 的 A–D 四类：画像 / 版本与镜像引用 / 出网解析与加速源 / 阈值与策略；完整键集以该段为准）。调用方（AI）[必须] 读该段并**经 env 注入**。
- [禁止] **脚本自带字面默认**：供给脚本（`scripts/provision/*`）与守卫（`scripts/lib/floor*.sh`）[禁止] 为机器域键提供兜底字面值——缺失即报错（`${X:?…}`）或**不归类**（守卫 fail-safe，见 §五）。值来源唯一在 `agents-defaults.yaml` 的 `machine` 段。
- [必须] **分发契约（两条转发链）**：机器域值经 `am_machine_env_prefix`（守卫 / act / observe 的 payload）与 `provision.sh` 的 `AM_EXPORT`（供给）到达目标机；[禁止] 只补其一。
- [必须] **画像键归本面**：含 `SSH_USER` / `ARCH` / `REGISTRY_PORT` / `REGISTRY_UI_PORT` / `CACHE_DIR` / `REGISTRY_DATA_DIR` / `LOCAL_PATH_DIR` / `ANDOPS_HOME` / `CONTAINERD_ENDPOINT` / `BUILDKITD_ADDR` / `DEPLOY_KEY_PATH` / `MONITOR` / `MONITOR_NS` / `GRAFANA_DATASOURCE_URL` / `GRAFANA_DASHBOARDS_DIR` / `PROXY_ENABLE` / `POD_SUBNET` / `SERVICE_CIDR` / **`STORAGE_CLASS`**。

## 四、能力面

### 4.1 能力单元（供给 / 修复）

[必须] 供给与修复**合并**为同一**能力单元集**（`scripts/provision/capabilities.tsv`），每个单元带 **`pre`（前置能力）** 与 **幂等**（已满足即 no-op）语义。[必须] 执行顺序由 `pre` 作**拓扑排序**（**偏序**），[禁止] 固化为线性 workflow。修复 = 按同一能力集重新规划供给。

- 能力清单 [禁止] 遗漏真依赖（containerd 先于 k8s/buildkit；registry 先于 seed；DNS 先于下载）。
- 单步失败即停（收敛过程不盲目继续）；末段跑只读就绪判定 `check`。

### 4.2 执行面 act（机制闭集 + 护栏）

[必须] 机器域写动作以**结构化三元组**（机制, 操作, 目标）表达，经 `act` 执行：

- **机制 [必须] 属闭集**：`fs` / `service` / `package` / `runtime` / `cluster` / `git`；每机制下操作为平台动词。
- [必须] 每个动作先过 §五 六道护栏；命中 `DENY` 即**不动**并报告；不可逆（G2）停电场交人；破坏性（G4）须显式确认。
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

### 4.5 镜像本地化供给（运行期 / 构建期 / CRI 沙箱）

以**本地 registry** 为运行期 / 构建期镜像的**唯一来源**；机器镜像**本地名 = `<REGISTRY>/<规范路径>``。运行期 [禁止] 访问公网镜像源；CRI `sandbox_image` 指向本地 registry；`buildkitd.toml` 自行重申 `<REGISTRY>` 为 plain HTTP（不依赖 containerd 的 `certs.d`）。运行期与构建期 [必须] 同源于机器镜像源。

### 4.6 无界增长对象策略自管理

[必须] 供给为**无界增长对象**写入容量策略：**构建缓存** GC 策略（`buildkitd.toml` 的 `[[worker.oci.gcpolicy]]`）与**系统日志**容量上限（`journald` 的 `SystemMaxUse`）。策略应用 [必须] 幂等；回收经组件语义操作（见 §五 G3）。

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

### 4.8 prepare↔configure 契约（不变量）

机器域的「制品准备」与「配置」两段 [必须] 遵守**缓存契约**（`lib/baseline.env`）：**prepare 保证制品缓存就绪；configure 硬依赖缓存**（`from_cache`）。由此两条不变量：

- **[禁止] 准备段失败静默降级**：`prepare-*` 中制品准备失败 [必须] 使该能力单元 FAIL（`die`），[禁止] 以警告吞掉（`|| log` / `|| { log …; exit 0; }`），由 `单步失败即停` 阻断其后的 configure。合法**免准备**路径 [必须] 只有两条：制品已缓存（`bl_cache_has`），或机器已具备（`bl_satisfied`）；[禁止] 以警告替代失败、[禁止] 写死默认版本兜底。
- **破坏性动作 [必须] 在其稳定性校验之后**：configure 段 [禁止] 在校验前提之前做不可逆清理。校验判据 [必须] 与后续动作**自洽**——「机器已具备」是 **prepare 的免下载豁免**，**不是** configure 的安装前提（安装只从缓存读）；[推荐] **先取后拆**：拿到可装包之后才移除既有安装物。

> 后果：两段失败语义错配（prepare fail-open × configure fail-closed + 破坏性前置）会使幂等从「收敛到基线」退化为「**能力倒退**」——缓存缺时，先拆掉机器上活着的组件，再 `die`。

确定性校验：`tests/prepare-configure-contract.test.sh`（准备段不吞失败 / 清单条目即 die / 校验先于破坏，含负向用例）。

### 4.9 测试/守卫不得写死自身 skill 名（不变量）

skill 内的**测试 / 守卫** [禁止] 以字面量写死 skill 目录路径（如 `${ROOT}/skills/<名>/…`、`.opencode/skills/<名>/…`）；[必须] **由自身位置推导**：

```bash
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
```

> 后果：写死后任何一次 skill 改名都会让测试指向不存在的目录——实测在 `and-machine` → `and-machine-manage` 一次改名中，**2 个新增测试即因此双红**（`grep: …/skills/and-machine/…: No such file or directory`），另有 7 处只是被 git 的目录改名顺带映射过去（下次改名同样会断）。**守卫自身 [必须] 遵守本条**（自推导根路径），否则它会被下一次改名一并打坏。

确定性校验：`skills/_shared/tests/check_skill_self_ref.py`（射程：`skills/and-*/tests/*.test.sh`；含负向用例）。已知覆盖边界：不覆盖 `.py` 用例中以假名做的断言夹具、以及非 `tests/` 的脚本。
### 4.10 外部入口寻址供给（基域名泛解析）

[必须] 供给以声明面 `BASE_DOMAIN` 使 `*.<基域名>` 解析到**本机地址**，令该机全部项目 / 分支的环境名（`host = <ns>.<基域名>`，派生规则见 `./norms/AGENTS-deploy.md`）在无逐条 hosts 记录的客户机上可解析。

- [必须] 缺失 / 非法 `BASE_DOMAIN` → 供给与就绪判定**报告并失败**（原因含键名），[禁止] 回落项目声明面或内置默认。
- [必须] 幂等：配置内容一致即跳过写入与服务重启；重复执行结果一致。
- [禁止] 把基域名写进项目声明面（`deploy/envs/`）——基域名是**机器事实**。
- [必须] 判据只看**结果**：`*.<基域名>` 解析到本机地址；解析服务与监听方式（**手段**）不写死，交 AI 依目标决定并留痕。

## 五、不变量地板（确定性，写死 + 可校验）

| 护栏 | 内容 | 守护不变量 |
|------|------|-----------|
| G1 单一归属 | 目标须机器域；命中应用 / git / 他人 → 拒绝；**未归类保守拒绝** | 单一归属 |
| G2 可逆性 | 不可逆动作 → 拒绝并交人 | 不可逆交人 |
| G3 组件路由 | 组件独占数据 且机制=`fs` → 拒绝，改走组件机制 | 数据保全 |
| G4 确认 | 破坏性动作 → 显式确认 | 显式驱动 |
| G5 入口 | 仅 andops；不下发跨域写指令 | 入口 / 跨域只读 |
| G6 留痕 | 无记录 → 动作失败 | 决定留痕 |

- [必须] 组件独占数据的**保护集合**由**机器自证推导**（`systemctl show … StateDirectory/DataDirectory/LogsDirectory`）叠加声明面，[禁止] 仅靠人工枚举维护。
- [必须] 路径归属只编码**稳定边界**：`~/.andops/worktrees/*` = **分支域**（有主不碰、无主交孤儿）；`~/.andops/repos/*` = **机器域，仅 `decommission` 清**（D7）；`~/.andops/tmp/*` = **一次性域**（项目的一次性工作产物：验证用日志 / 脚本 / 临时 env；用后即清，机器域可整体清）；应用域边界含 `/var/log/pods`、`/var/log/containers`、`LOCAL_PATH_DIR/pvc-*`。
- [禁止] 机器域选择性删除应用制品（应用镜像）。

### 五.1 归属判定的锚与边界（G1 补充）

- [必须] **G1 的判定锚 = `(机制, 操作, 目标)` 三元组**：归属判定 [必须] 对机制闭集（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）可表达的**每个**组合给出确定域（`machine` / `branch` / `app` / `unknown` 之一），[禁止] 因「目标不是路径」而落空；判不出即**实现缺口**，[必须] 停下报告并给出显式原因（[禁止] 以「未归类」静默掩盖）。
- [必须] **判定维度放宽 ≠ 归属放宽**：判不出域（未归类）[必须] 保守拒绝；[禁止] 以「现在能判定了」为由放行**有主**对象。
- [必须] 非路径对象的归属与路径同源——**能自证的自证，不能自证的要求声明，声明缺失即未归类**：
  - **镜像引用**（`runtime:rmi`）：**无 tag** 的悬空镜像（`sha256:<digest>`）= 机器域（机器自证）；**带 tag / digest** = 应用域（节点 / 应用镜像归入口，[禁止] 机器域选择性删除）。
  - **命名空间**（`cluster:delete-ns`）：**基线或活动**（有主）= 应用域；**非活动、非基线** = 无主孤儿 = 机器域；**取不到集群锚** = 未归类。
  - **单元 / 包**（`service:stop` / `service:disable` / `package:purge`）：命中**机器作用域清单**（机器层声明面键 `MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES`）= 机器域；清单**缺失或未命中** = 未归类（保守拒绝，[禁止] 猜）。
  - **集群档**（`cluster:reset`）：目标 = 节点集群状态（本 skill 供给）= 机器域；不可逆由 G2 交人处置，不由 G1 拦。
- [禁止] 把域规则写在调用方（观测面 / 执行面各留一份）；域判定 [必须] **单一权威** = `lib/floor.lib.sh` 的 `fl_owner_classify`，观测面与执行面 [必须] 共用。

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
1b. 目标形态 ? 路径 / 非路径（单元 / 包 / 镜像引用 / 命名空间）—— 判域 [必须] 与执行面同一函数
     路径   -> 按稳定边界判域（保护集合 / 应用域 / 分支域 / 未归类）
     非路径 -> 按形态判域：无 tag 镜像 = 机器域；带 tag/digest 镜像 = 应用域；
               基线或活动命名空间 = 应用域，非活动非基线 = 机器域孤儿；
               单元 / 包 = 命中机器作用域清单才机器域，否则未归类
     判不出 -> 停下报告（未归类），[禁止] 臆断                (G1)
2. 可逆性 ?  可再生(重下/重建) / 不可逆
     不可逆 -> 提议给人, 不自动执行                            (G2)
3. 机制 ?    哪个平台机制适用
     组件独占数据 -> 用组件原语, 禁 fs                         (G3)
4. 记录 {对象, owner, 机制, 操作, 目标, 依据} -> 确认 -> act -> 报告 (G4/G6)
```

依据来源：**目标（用户意图）+ base-definition（价值序 / 不变量 / 委托边界）+ safety-redlines**。**意图与 `pre`** 见 `./intents.md`。

**最后更新**：2026-10-18
**版本**：0.9
**相关文件**：../SKILL.md、./intents.md、`./norms/AGENTS-deploy.md`（部署契约 / 分工边界）、`../../../.opencode/skills/_shared/references/base-definition.md`
