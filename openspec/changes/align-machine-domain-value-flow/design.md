# Design

## Context

见 `proposal.md - Why`。现状事实：

- 装载层是唯一"值来源 + 兜底"点：`scripts/lib/common.sh:56-74`（`. "<machine>.env"` 先 source，再 `${X:-默认}` 兜底，仅 `HOST` 必填即 `die`）。
- 守卫在**目标机**执行：`am_pipe_payload`（`common.sh:88-94`）把 `baseline.env` / `netprep.lib.sh` / `teardown.lib.sh` / `floor.lib.sh` / `floor-set.sh` 作为 payload 送过去；env 前缀仅带少量变量（`act.sh:119`、`check.sh:115`、`observe.sh:133`）。
- 路径归属判定消费机器域落点：`floor.lib.sh:55`（`${LOCAL_PATH_DIR:-…}/pvc-*` → 应用域）、`floor.lib.sh:59`（`${CACHE_DIR:-…}`）、`floor-set.sh:40`（`${REGISTRY_DATA_DIR:-…}`）、`floor-set.sh:58` / `floor.lib.sh:44`（`${ANDOPS_HOME:-/root/.andops}`）。
- 机制闭集与默认值混在同一种写法里：`floor.lib.sh:22,24` 的 `FL_IRREVERSIBLE_OPS` / `FL_DESTRUCTIVE_OPS` 也是 `${X:-…}`，但它们是护栏语义。
- 版本默认散在内核脚本：`provision/configure-k8s.sh:15,16`、`provision/configure-buildkit.sh:11`、`provision/configure-helm.sh:10`、`provision/configure-k8s.sh:80,139`（LPP）。
- `norms/` 不随安装分发（`.opencode/.andops-manifest.json` 只有 `agentsMd` / `commands` / `skills` / `declarations` / `machines`）——**脚本无法直接读 `norms/agents-defaults.yaml`**。
- spec 侧：`openspec/specs/and-machine-manage` 的「buildkit GC 策略自管理」把缺省数值内联在 requirement 正文里。
- **实测规模（实施阶段清点）**：`grep '\$\{[A-Z0-9_]+:-'` → **150 处命中 / 57 个变量名 / 19 个脚本**（12 个 `provision/*` + 7 个 lib / 入口）；`norms/agents-defaults.yaml`（156 行）**无元数据字段**（无「最后更新 / 版本」）。
- **两个转发点**：`am_pipe_payload`（`common.sh:88-94`，供守卫 / act / observe）与 `provision/provision.sh:100-103` 的 `AM_EXPORT`（供供给脚本，现状只转 8 项）。

## Goals / Non-Goals

**Goals（设计层边界）：**

- 机器域的**默认值**只有一处落点（`agents-defaults.yaml.machine`），且**消费者（含目标机侧守卫）拿到的值与宿主侧同源**。
- 机器面的**覆盖**语义不变（`<machine>.env` 先声明、默认值兜底），只是兜底值的来源改为一处。

**Non-Goals：**

- 不改 floor 的**机制闭集**与不变量判定逻辑（`FL_IRREVERSIBLE_OPS` / `FL_DESTRUCTIVE_OPS` 等留在原处）。
- 不改机器域 / 项目域之间的跨域只读约束。
- 不为机器面新增模板文件（键集写在 `references/machine-standards.md`）。
- 不引入 YAML 解析器：`agents-defaults.yaml` 的读取仍走"AI 读 → env 注入"。

## Decisions

### D1 收集范围：可迭代默认值，排除机制闭集

**决策**：`machine:` 段收**实测的 42 项**，按 D7 的判据分四类——**A 画像**（落点 / 端口 / 地址 / 网络规划 / 出网事实）、**B 版本与镜像引用**、**C 阈值与策略**、**D 出网解析与加速源**。**不收**护栏语义 / 调用态 / 局部变量（`FL_IRREVERSIBLE_OPS` / `FL_DESTRUCTIVE_OPS` / `AM_*` / `HOST` / `HAS_SECRETS` / 位置参数与局部）。

**理由**：`../AGENTS.md` §六.5 管的是"可迭代默认值"；机制闭集是语义不变量，改了它等于改了守卫的判定域，不属"默认值可迭代"范畴。

**备选**：一律收进 defaults（含 `FL_*`） → **否决**：会让护栏语义变成"可配置项"，削弱 §六.3 之外的又一处硬边界。

### D2 读取机制：单一来源 + AI 注入（机制甲）

**决策**：供给脚本删除内置版本默认，缺失即 `die`（给可操作提示）；值由调用方（AI）读 `agents-defaults.yaml.machine` 后经 env 注入；脚本把已解析的值一并导出，供 payload 与后续步骤使用。

**理由**：`norms/` 不在项目里，脚本无法自行读取；"AI 读 → env 注入"零新增机制，且保持单一权威。

**备选**：① 脚本保留内置默认（双源） → **否决**：两处同值即漂移源，且这就是现状。② CLI 安装期把 `agents-defaults.yaml.machine` 渲染成技能内 shell 片段 → **否决**：新增生成物，且会撞 `check_skill_copy_sync.py`（它校验 `skills/` ↔ `.opencode/skills/` 同步），需额外豁免规则。

**代价（接受）**：漏注入即在供给中途 `die`。可接受——供给本就由 AI 驱动，且失败是显式的。

### D3 覆盖必达守卫

**决策**：`am_pipe_payload` 的 env 前缀**补全全部机器域键**（按 D7 分类的 A–D 键集），使目标机侧守卫与宿主侧同源；随之删除 `floor.lib.sh` / `floor-set.sh` 中重复的默认副本。守卫对**缺失输入** [必须] **fail-safe**：判据不可得即拒绝（不回落内置值）。

**第二处（实测补充）**：`provision/provision.sh:100-103` 的 `AM_EXPORT` 是另一条向目标机转发机器域值的通道（现状只转 `NODE_IP` / `REGISTRY` / `ARCH` / `K8S_VERSION` / `HELM_VERSION` / `MONITOR` / `PROXY_ENABLE` / `PROXY` / `DNS_SERVERS` / `BUILD_HOST` / `HAS_SECRETS`），[必须] 一并补全；[禁止] 只补其中一处。

**理由**：这是本 change 的**真缺陷**所在——覆盖值现在到不了守卫，导致"声明的落点"与"守卫判定的落点"不一致。

**备选**：把 `<machine>.env` 也送到目标机，让守卫自行读取 → **否决**：机器面属仓库声明面（§九 机器作用域），送到目标机等于把声明面复制成第二份，且引入了新的同步面。

### D4 StorageClass 归机器面

**决策**：机器面新增 `STORAGE_CLASS`（默认取 `agents-defaults.yaml.machine.storage_class`）；`checks/check.sh` 的就绪检查与 `provision/configure-k8s.sh` 的默认 StorageClass 注解改读该声明。

**理由**：StorageClass 是**集群画像**属性、随机器变，符合 §九 机器作用域判据；硬编码 `local-path` 是载体画像绑定。

**备选**：保留硬编码、只在文档里说明 → **否决**：换 provisioner 的项目就绪检查会永远 FAIL，且守卫的 `pvc-*` 归属也会对不上。

### D5 spec 缺省值改指针（唯一 spec delta）

**决策**：`and-machine-manage`「buildkit GC 策略自管理」的缺省数值改为指向 `agents-defaults.yaml.machine`；补两个场景（缺省取自规范默认值 / 机器面覆盖默认值）。

**理由**：spec 内联数值与 defaults 文件会形成两处同值。

### D6 YAML 段的形态

**决策**：`agents-defaults.yaml` 新增顶层 `machine:` 段，键名用 snake_case（与文件既有 `layout` / `toolchain` 段风格一致）；版本归入 `machine.versions.*`；GC 策略归入 `machine.buildkit_gc.{max_size,keep_days}`。

**说明**：具体数值 SHALL 从现脚本迁移（**19 个脚本**：12 个 `provision/*` + `lib/common.sh` / `lib/netprep.lib.sh` / `lib/ssh.sh` / `checks/check.sh` / `act/act.sh` / `observe/observe.sh` / `provision/provision.sh`），**不在本 design 内联**，以免二次复制；逐项清单由 `tasks.md` 1.1 的 `grep` 交付并落验收记录。

### D7 分类判据（新增：让默认值有处可依）

**决策**：机器域内的 `${X:-…}` 按下述五问归类，取代"逐项列举"：

| 判据 | 去向 |
|------|------|
| ① 护栏语义 / 调用态 / 局部变量（`FL_*`、`AM_*`、`HOST`、`HAS_SECRETS`、位置参数、`rc` / `intent` / `sys_time` / `tot`） | **排除**（留在原处） |
| ② 随机器变的落点 / 端口 / 地址 / 网络规划 / 出网事实 | **A 画像** |
| ③ 框架选定的外部件版本与镜像引用 | **B 版本与镜像引用** |
| ④ 阈值与策略（占用上限、保留龄、偏移阈值） | **C 阈值与策略** |
| ⑤ 出网解析器与加速源 | **D 出网解析与加速源** |
| ⑥ 值**含变量**的派生式（实测 17 处：`REGISTRY`＜`${HOST}:5000`＞、`NODE_IP`、`SERVER_IP`、`DASHBOARDS_DIR`、`DNS_SERVERS`、`BUILD_HOST`、`MANIFEST`） | **排除**（表达式留代码；只有其**字面分量**进 defaults，如 `registry_port`） |

**裁决附录（7 项判据判不了的，经人裁决）**：`ARCH` → A；`PROXY_ENABLE` → A；`POD_SUBNET` / `SERVICE_CIDR` → A；`DOCKER_MIRROR` / `GH_MIRROR` / `K8S_IMAGE_MIRROR` → D；`REGISTRY_IMAGE` / `REGISTRY_UI_IMAGE` → B；`SANDBOX_VERSION`（空默认）→ B（记为「空默认」）；`HAS_SECRETS` → **排除**。

**理由**：D1 原为"逐项列举"，实测 42 项时不可维护；判据化后新增默认值可直接归类，无需再改本 change。

**备选**：继续逐项列举 → **否决**：清单随脚本改动漂移，且本次已因列举不全而返工一次。

## Risks / Trade-offs

- [与 in-progress `align-machine-image-reclaim-guard` 重叠] → 该 change 涉机器镜像回收守卫；本 change 只改**取值来源与传递**、不改判定逻辑。实现前核对其改动范围，若触及 `floor.lib.sh` 同一区域，先合并该 change 或标注冲突。
- [机制甲的漏注入] → 脚本 `die` 并给可操作提示（指明键名与 `agents-defaults.yaml.machine`），失败显式、可重跑（供给幂等）。
- [自装副本不同步] → `.opencode/skills/and-machine-manage/**` 须同步；`check_skill_copy_sync.py` 兜底。
- [`machine:` 段与既有 `layout` 段的语义颗粒度] → 段内以"值类型"分组（versions / dirs / net），避免与 `layout`（目录结构）混淆。
- [默认值迁移期的双源窗口] → 迁移与删除内置默认**同一 change 内完成**，不保留过渡态。
- [改动面比设计设想大：**12 个 provision 脚本**而非 3 个] → 按 D7 的分类清单逐脚本推进，每脚本改动后跑其测试（`tests/*.sh`）。
- [`machine:` 段 42 键的可读性] → 按 D7 五类分节（images / versions / dirs / net / thresholds），段内以值类型分组。
- [`REGISTRY_UI_IMAGE` 默认 `joxit/docker-registry-ui:latest` 违反 §十「镜像引用不可变」] → 本 change **只登记、不修改**（见 proposal 非目标）；另案处理，避免把它塞进归位变更。

## Migration Plan

1. `norms/agents-defaults.yaml` 新增 `machine:` 段（值自现脚本迁移）。
2. 供给脚本删除内置版本默认 → 缺即 `die`。
3. `common.sh` 兜底值改为引用默认值来源（经 env 注入）；落点类同改。
4. `am_pipe_payload` env 前缀补全机器域键；删除 `floor.lib.sh` / `floor-set.sh` 的重复默认副本；守卫补缺失输入的 fail-safe。
5. 新增 `STORAGE_CLASS` 声明，改 `check.sh` / `configure-k8s.sh`。
6. `references/machine-standards.md` 补机器面键集与默认值落点。
7. 回滚：`git revert`；无数据迁移（供给幂等）。

## Open Questions

- 机器面是否需要一份**模板文件**（如 `.opencode/machines/example.env`）以让键集可发现？本 change 选择"只写进 `machine-standards.md`"，若可发现性不足可另立 change。
