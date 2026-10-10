# and-machine 机器域行为标准（skill 内部唯一权威）

本文档是 `and-machine` skill 的**行为标准唯一权威**：定义**机器域**（测试机的机器供给 / 修复 / 回收）的判定与动作规则。本文件随 skill 分发，运行时直接引用执行，不依赖项目规范体系。

**边界**：本 skill 只做**机器域**（机器供给 / 修复 / 回收）；项目侧部署归项目 `deploy/deploy.sh`；目标机 git / worktree 的建删归收口 / 看管三件套。本文件 SHALL NOT 定义项目部署或本地对象规则。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `and-machine` skill 分发）
- 执行入口：**仅 andops 仓库**（`.opencode/skills/and-machine/`）；非 andops [必须] 拒绝
- 操作对象：`.opencode/machines/` 声明的机器（当前取 `.opencode/andops.yaml` 的 `active`）
- 加载条件：执行 `and-machine` 时加载
- 边界：本文件只收机器域约定；`openspec/specs/and-machine` 仅保留采用声明与指针

## 二、三段分工与协调顺序

[必须] 目标机（开发 / 测试机）的写操作按**操作类型**分三段：

| 段 | 归谁 | 内容 |
|----|------|------|
| git | 项目侧 skill（收口 / 看管三件套） | base clone / `fetch` / worktree 建删 |
| 应用 runtime | 项目入口 `deploy/deploy.sh` | `build` / `up` / ns / 镜像 tag / `check` / `smoke` / `recycle` |
| **机器供给（环境初始化）** | **本 skill** | runtime / registry / k8s / 监控 / buildkit / 基础镜像 + 机器回收 |

协调顺序：**机器就绪（本 skill，人工触发）→ 目标机 git worktree（项目侧 skill）→ 应用 runtime（入口）**。

## 三、机器配置（`.opencode/machines/`）

- [必须] 机器配置落**本仓** `.opencode/machines/<machine>.env`（非密）+ `<machine>.secrets.env.age`（密钥，age 加密）。
- [必须] 机器名取 `.opencode/andops.yaml` 的 `active`。
- [禁止] 读其他项目仓的机器配置（项目内部闭环、禁止跨仓依赖）。
- [必须] 密钥在**目标机**解密；明文 [禁止] 入库。
- [禁止] 把**项目派生项**（如应用镜像前缀 `myagent-`、项目仓库路径、业务配置）写进 `.opencode/machines/`——机器面只装**机器作用域**参数（判据：换一台机器变/换一个项目也变；见 design D14）。
- [必须] 机器**出网事实**在声明面声明：`DNS_SERVERS`（非密，默认 `223.5.5.5 114.114.114.114`，空格分隔多值）与 `PROXY_ENABLE` / `PROXY`；其**应用**（DNS 持久化自愈、出网代理注入）的**唯一权威在本 skill**（见 §四）。

## 四、能力面

### 4.1 机器供给 `provision`

runtime + registry → k8s 集群 → 集群验证 → 监控 → buildkit → age → 基础镜像 seed → 就绪判定。[必须] 幂等（重复执行收敛）。

### 4.2 修复 `repair`

制品归位 / 补齐 → 集群重建 → 自启保证（`kubelet enable`）→ 就绪判定。[必须] 幂等。

### 4.3 回收 `reclaim`（显式 · 四档 + 孤儿）

| 档 | 动作 | 边界 |
|----|------|------|
| 集群档重置 | 只重建控制面 / CNI / Ingress / 默认 StorageClass | 不碰 runtime / 制品缓存 / 监控 |
| 机器软拆 | 停 `kubelet`/监控/运行时 + `kubeadm reset` | 保留制品缓存 / registry |
| 制品销毁 | 清二进制缓存 + registry 中**非基线**镜像（回到 seeded 基线；**口径 = 命名空间首段**） | 保留**机器基线清单**内的镜像；**应用镜像清理归项目自身** |
| 脏机器收敛 | 卸 docker / 旧监控 / GPU 桥接 / ollama / apt 残留 | 收敛为单一 containerd 基线 |
| 孤儿回收 | 无主残留（见 §五） | 只收"无主" |

- [必须] 回收 [必须]**用户输入驱动**（显式动作）；[禁止] 自动触发（无隐式巡检 / 无定时）。
- [必须] 破坏性动作 [必须] 显式确认（如 `--yes`）。

### 4.4 出网 / 网络预处理（DNS 自愈 + 代理注入）

- DNS 取声明面 `DNS_SERVERS`；仅在探测不可解析时注入，且**持久化**（netplan 独立文件声明 `nameservers`，无 netplan 退化 networkd drop-in），保持"先探测、不可解析才注入、幂等"语义。
- 触发点：`provision`（首个出网段前）与 `repair` 均执行自愈；`check` 只判定与提示（不可解析 → FAIL 并提示可经 `repair` 修复），不改配置。
- 代理维持显式开关 `PROXY_ENABLE` + 下载助手"代理失败回落直连"；DNS 与代理同属机器出网事实，声明面键见 §三。

## 五、孤儿回收口径 = 「无主」

- [必须] 孤儿回收只收**无主**残留：无对应分支 / 项目锚点的对象（无主 ns / PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。
- [必须] **有主**（分支仍在）的对象归**分支生命周期**（收口 / 看管三件套），[禁止] 本 skill 回收。
- [必须] **机器自建对象视为基线、不算无主**：套件供给出的 ns（`ingress-nginx` / `calico-*` / `local-path-storage` / `monitoring` / `kube-*`）与 **CRI 沙箱镜像**（`pause`，不在 pod spec 里、"无 pod 引用"判据覆盖不到）[禁止] 回收。
- [必须] **孤儿镜像 = 悬空镜像（无 tag）**：有 tag 的非基线镜像属**项目制品**（"无 pod 引用"不能证明它无主——fresh 集群里任何应用镜像都"无 pod 引用"），归 `purge`（显式、机器回基线），[禁止] 在孤儿回收里删。
- 意义：直接覆盖测试机（如 `101`）的历史遗漏（无主残留无人收）。

## 六、停止纪律

- [必须] 目标机不可达 / 凭据缺失 → 停下报告；[禁止] 臆断部署方式。
- [必须] 标准未覆盖某对象 → 停下报告。
- [必须] 回收失败 → 记原因、继续其他对象（不阻断）。
- [禁止] 用不可逆手段绕过失败（如强制删主机数据）。

**最后更新**：2026-10-09
**版本**：0.2
**相关文件**：../SKILL.md、`./norms/AGENTS-deploy.md`（部署契约 / 三段分工）
