# and-machine 机器域行为标准（skill 内部唯一权威）

本文档是 `and-machine` skill 的**行为标准唯一权威**：定义**机器域**（测试机的机器供给 / 修复 / 回收）的判定与动作规则。本文件随 skill 分发，运行时直接引用执行，不依赖项目规范体系。

**边界**：本 skill 只做**机器域**（机器供给 / 修复 / 回收）；项目侧部署归项目 `deploy/deploy.sh`；目标机 git / worktree 的建删归收口 / 看管三件套。本文件 SHALL NOT 定义项目部署或本地对象规则。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `and-machine` skill 分发）
- 执行入口：**仅 andops 仓库**（`.opencode/skills/and-machine/`）；非 andops [必须] 拒绝
- 操作对象：`.opencode/machines/` 声明的机器（由显式 `--machine` 指定）
- 加载条件：执行 `and-machine` 时加载
- 边界：本文件只收机器域约定；`openspec/specs/and-machine` 仅保留采用声明与指针

## 二、分工边界与协调顺序

[必须] 目标机写操作的**分工**（git 归 skill / runtime 归入口 / 机器供给归 and-machine）的**单一权威**见 `./norms/AGENTS-deploy.md` §二、§三，本文件不复述。

协调顺序：**机器就绪（本 skill，人工触发）→ 目标机 git worktree（项目侧 skill）→ 应用 runtime（入口）**。

## 三、机器配置（`.opencode/machines/`）

- [必须] 机器配置落**本仓** `.opencode/machines/<machine>.env`（非密）+ `<machine>.secrets.env.age`（密钥，age 加密）。
- [必须] 机器由调用者**显式指定**（`--machine <名>`）；缺省时列出 `machines/*.env` 供选。[禁止] 默认绑定单一「当前机」。
- [禁止] 读其他项目仓的机器配置（项目内部闭环、禁止跨仓依赖）。
- [必须] 密钥在**目标机**解密；明文 [禁止] 入库。
- [禁止] 把**项目派生项**（如应用镜像前缀 `myagent-`、项目仓库路径、业务配置）写进 `.opencode/machines/`——机器面只装**机器作用域**参数（判据：换一台机器变/换一个项目也变；见 design D14）。
- [必须] 机器**出网事实**在声明面声明：`DNS_SERVERS`（非密，默认 `223.5.5.5 114.114.114.114`，空格分隔多值）与 `PROXY_ENABLE` / `PROXY`；其**应用**（DNS 持久化自愈、出网代理注入）的**唯一权威在本 skill**（见 §四）。

## 四、能力面

### 4.1 机器供给 `provision`

runtime + registry → k8s 集群 → 集群验证 → 监控 → buildkit → age → 就绪判定。[必须] 幂等（重复执行收敛）。

### 4.2 修复 `repair`

制品归位 / 补齐 → 集群重建 → 自启保证（`kubelet enable`）→ 就绪判定。[必须] 幂等。

### 4.3 回收 `reclaim`（显式 · 六档 + 孤儿）

| 档 | 动作 | 边界 |
|----|------|------|
| 集群档重置 | 只重建控制面 / CNI / Ingress / 默认 StorageClass | 不碰 runtime / 制品缓存 / 监控 |
| 机器软拆 | 停 `kubelet`/监控/运行时 + `kubeadm reset` | 保留制品缓存 / registry |
| 制品销毁 | **只清二进制缓存**（机器自证制品缓存） | [禁止] 选择性删除 registry 镜像；**应用镜像清理归入口**（应用制品，经人工确认后） |
| 脏机器收敛 | 卸 docker / 旧监控 / GPU 桥接 / ollama / apt 残留 | 收敛为单一 containerd 基线 |
| 孤儿回收 | 无主残留（见 §五） | 只收"无主" |
| **机器自建中间物回收** | 清 provision 暂存 / 历史 prep（白名单） | 只清白名单，见 §七.2；不碰运行态基线 |
| **构建缓存回收** | 经**组件 GC 接口**回收构建缓存 | [禁止] 直删底层数据目录，见 §七.3 |

- [必须] 回收 [必须]**用户输入驱动**（显式动作）；[禁止] 自动触发（无隐式巡检 / 无定时）。
- [必须] 破坏性动作 [必须] 显式确认（如 `--yes`）。

### 4.4 出网 / 网络预处理（DNS 自愈 + 代理注入）

- DNS 取声明面 `DNS_SERVERS`；仅在探测不可解析时注入，且**持久化**（netplan 独立文件声明 `nameservers`，无 netplan 退化 networkd drop-in），保持"先探测、不可解析才注入、幂等"语义。
- 触发点：`provision`（首个出网段前）与 `repair` 均执行自愈；`check` 只判定与提示（不可解析 → FAIL 并提示可经 `repair` 修复），不改配置。
- 代理维持显式开关 `PROXY_ENABLE` + 下载助手"代理失败回落直连"；DNS 与代理同属机器出网事实，声明面键见 §三。

### 4.5 分析 `analyze`（只读）

以机器**写地点全集**为锚 → 判定「域 / 类型 / 建议原语」→ 候选清单（机器域候选 + 应用域只读清单）。判据与白名单、原语映射见 §七。[禁止] 分析发任何写动作。

### 4.6 镜像本地化供给（运行期 / 构建期 / CRI 沙箱）

以**本地 registry** 为运行期 / 构建期镜像的**唯一来源**；机器镜像**本地名 = `<REGISTRY>/<规范路径>`**（把镜像规范引用的源域换成 `<REGISTRY>`、其余路径不变）。三条行为：

- **运行期镜像本地化供给**：k8s 组件 / CNI / ingress 等运行期镜像 [必须] 预置于本地 registry，本地名 `<REGISTRY>/<规范路径>`；运行期 [禁止] 访问公网镜像源，[禁止] 再带额外仓库前缀（仓库前缀机器键已退役）。
- **CRI 沙箱镜像本地化**：containerd `sandbox_image` [必须] 指向本地 registry（tag 与 kubeadm 清单对齐）；[禁止] 令其默认指向公网镜像源（如 `registry.k8s.io/pause`）。
- **构建期镜像本地化供给（buildkit）**：`buildkitd` 配置 [必须] 声明自建 registry 为 plain HTTP（`[registry."<REGISTRY>"] http = true`）；buildkit [禁止] 依赖 containerd 的 `certs.d`（无 `configPath`），[必须] 在 `buildkitd.toml` 自行重申，否则构建期 `FROM <REGISTRY>/…` 按 HTTPS 解析失败。

机器镜像源为**单一权威**：运行期（containerd `certs.d`）与构建期（`buildkitd.toml`）两处 registry 配置 [必须] 从同一机器镜像源派生。

## 五、孤儿回收口径 = 「无主」

- [必须] 孤儿回收只收**无主**残留：无对应分支 / 项目锚点的对象（无主 ns / PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。
- [必须] **有主**（分支仍在）的对象归**分支生命周期**（收口 / 看管三件套），[禁止] 本 skill 回收。
- [必须] **机器自建对象分两类**——
  - **运行态基线**（套件供给出的 ns：`ingress-nginx` / `calico-*` / `local-path-storage` / `monitoring` / `kube-*`，与 **CRI 沙箱镜像** `pause`，不在 pod spec 里）：视为基线，[禁止] 回收；
  - **一次性中间物**（provision 暂存 / 历史 prep，如 `/root/andops-*`、`/root/*-prep`）：用完即弃、可回收，归 `hygiene` 档（白名单见 §七.2），**不算运行态基线**。
- [必须] **孤儿镜像 = 悬空镜像（无 tag）**：有 tag 的非基线镜像属**应用制品**（"无 pod 引用"不能证明它无主——fresh 集群里任何应用镜像都"无 pod 引用"），其清理归**入口**（经人工确认后），机器域 [禁止] 选择性删除应用镜像。
- 意义：直接覆盖测试机（如 `101`）的历史遗漏（无主残留无人收）。

## 六、停止纪律

- [必须] 目标机不可达 / 凭据缺失 → 停下报告；[禁止] 臆断部署方式。
- [必须] 标准未覆盖某对象 → 停下报告。
- [必须] 回收失败 → 记原因、继续其他对象（不阻断）。
- [禁止] 用不可逆手段绕过失败（如强制删主机数据）。

## 七、分析层（只读 · 写地点为锚）

[必须] 机器域分析 [必须]**只读**：以机器**写地点全集**为锚（静态根：`/root` `/opt` `/srv` `/var/lib` `/var/cache` `/usr/local` `/etc` `~/.andops`；服务自证根：systemd / containerd / registry / buildkit / dpkg / k8s / nerdctl），对对象判定「域 → 类型 → 建议原语」，产出候选清单（机器域候选 + 应用域只读清单）。[禁止] 分析发任何写动作。

### 7.1 域判定函数（确定性优先级）

```text
域(o):
  1) git 域    : o 在 ~/.andops/repos 或 ~/.andops/worktrees           -> 归 skill（只读）
  2) 应用域    : 带 tag 的非基线镜像 / 应用 ns / 有主应用宿主数据         -> 只读清单，交人（清理归入口）
                  / 目标机应用源码 / 部署产物与日志
  3) 机器域    : 其余，且由 provision 供给或机器自建
      3a 基线   : provision 供给的二进制/配置/运行时数据/基线 ns/基线镜像  -> 保留
      3b 中间物 : 已知暂存/prep 章（七.2 白名单）                         -> hygiene
      3c 缓存   : CACHE_DIR（二进制缓存）/ 构建缓存（buildkit）            -> purge / buildcache
      3d 无主   : 悬空镜像 / 无 PV 的 pvc-* / 无锚 ns / 孤儿 worktree      -> orphans
      3e 脏     : docker / 旧监控 / GPU 桥接 / ollama / apt 残留           -> cleanup-legacy
  4) 未归类    : 停下报告（[禁止] 臆断）
```

- [必须] 分析对【已知锚】做机械分类；**未归类**对象停下报告、交 AI 依本节判定，[禁止] 臆断。
- [必须] 应用域 / 目标机 git / 机器基线 [必须] 只进**只读清单**，交付走线下报告 + 人。

### 7.2 `hygiene` 白名单（机器自建一次性中间物）

- [必须] 白名单**显式**、[禁止] 通配越界：`/root/andops-*`、`/root/*-prep`（及同族 mktemp 残留，如 `/root/andops-helm.*`）。
- [禁止] 触碰白名单外路径与隐藏项（`.kube` / `.ssh` / `.docker` 等）与运行态基线。

### 7.3 清理层原语映射（"清理固化" = 每类型一个正确原语）

| 对象类型 | 原语 | 类别 |
|---------|------|------|
| 机器自建中间物（暂存 / prep） | `rm -rf`（白名单） | fs 删除 |
| 二进制制品缓存 `CACHE_DIR` | `rm -rf CACHE_DIR/*` | fs 删除 |
| 构建缓存 | `buildctl prune`（组件 GC） | 组件语义操作 |
| 悬空镜像（无 tag） | `nerdctl -n k8s.io rmi` | 组件语义操作 |
| 无 PV 的 PVC 宿主目录 | `rm -rf` | fs 删除 |
| 无主 ns | `kubectl delete ns` | 组件语义操作 |
| 孤儿目标机工作树 | `git worktree remove` / `rm -rf` | 组件 / fs |
| 脏机器（docker / 旧监控 / GPU / ollama / apt） | `systemctl disable` + `apt purge` + `rm` | 组件 + fs |
| 集群重置 | `kubeadm reset` | 组件语义操作 |
| 整机软拆 | `mt_teardown_machine`（组合） | 组件 + fs |

- [必须] 构建缓存 [必须] 经**组件 GC 接口**回收，[禁止] 直接删除其底层数据目录（daemon 独占 + 引用一致）。
- [必须] 分析层候选 [必须] 携带「建议原语 / 档位」；「类型 → 原语」为**固化映射**，[禁止] 由 AI 自由发挥。

**最后更新**：2026-10-11
**版本**：0.5
**相关文件**：../SKILL.md、`./norms/AGENTS-deploy.md`（部署契约 / 分工边界）
