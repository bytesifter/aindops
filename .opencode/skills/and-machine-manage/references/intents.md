# and-machine-manage 意图词汇（回收 / 维护）

**意图**是用户说得出的话（"回收构建缓存" / "清理机器预留" / "退役这台机器"）。
其行为 [禁止] 固化在独立脚本里：

- **选择型意图**：由 AI 依【目标 + 基础定义 + 不变量】**组合 `act`** 兑现（清什么、清哪些、按什么顺序，AI 现场判断并留痕）。
- **过程型意图**：表达为一组**带前置条件（`pre`）的步骤**；真正的依赖顺序写在 `pre` 里，[禁止] 固化为线性脚本；AI 依 `pre` 作拓扑排序（偏序）。

判定依据：`./machine-standards.md`（不变量地板 / observe 契约 / act 契约）+ `../../../.opencode/skills/_shared/references/base-definition.md`。

## 一、选择型意图（AI 组合 `act`）

| 意图（用户语） | 典型组合 | 说明 |
|----------------|----------|------|
| 回收构建缓存 | `act runtime prune /var/lib/buildkit` | 经组件 GC（`buildctl prune`）；[禁止] 直删 `/var/lib/buildkit` |
| 回收系统日志 | `act service vacuum-journal /var/log/journal --arg <尺寸>` | 经组件原语；`/var/log/pods`、`/var/log/containers` 属应用域，[禁止] 触碰 |
| 清理机器预留 | observe 出 `machine/intermediate` 项 → 逐个 `act fs rm <path>` | 白名单由 observe 依来源线索判定，非人工枚举 |
| 制品销毁 | `act fs rm <CACHE_DIR>` | 只清机器自证二进制缓存 |
| 孤儿回收 | 悬空镜像 `act runtime rmi sha256:<digest> --intent orphan --yes`；无主 ns `act cluster delete-ns <ns> --intent orphan --yes`；无主 worktree `act git worktree-remove <wt> --intent orphan` | 只收**无主**；有主（分支在 / 镜像带 tag / ns 活动或基线）[禁止] 触碰 |
| 脏机器收敛 | 组合 `package` / `service` / `fs`（卸 docker / 旧监控 / GPU 桥接 / ollama …） | 单元 / 包 [必须] 在**机器作用域清单**（`MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES`）内；对象与顺序由 AI 依机器现状判断 |

### target 形态（非路径对象）

`act` 的目标不都是路径。归属判定按 `(机制, 操作, 目标)` 三元组判域（唯一权威 `./machine-standards.md` §五.1）：

| 机制:操作 | target 形态 | 归属 |
|-----------|-------------|------|
| `runtime:rmi` | `sha256:<digest>`（无 tag 的悬空镜像） | 机器域（可回收；破坏性须 `--yes`） |
| `runtime:rmi` | 带 tag / digest 的镜像引用（`<REGISTRY>/…` / `docker.io/…`） | 应用域（归入口，[禁止] 机器域回收） |
| `cluster:delete-ns` | 命名空间名 | 基线或活动 = 应用域；非活动非基线 = 机器域（孤儿）；取不到锚 = 未归类 |
| `service:stop` / `service:disable` | 单元名 | 命中机器作用域清单 = 机器域；否则未归类 |
| `package:purge` | 包名 | 同上 |
| `fs:*` / `git:*` / `runtime:prune` / `service:vacuum-journal` | 路径 / worktree | 按稳定边界（保护集合 / 应用域 / 分支域 / 未归类） |

> 例：`machine.sh act --mech runtime --op prune --target /var/lib/buildkit --yes`
> 报告以**机制字段**呈现（owner / 可逆性 / 机制 / 操作 / 目标 / 依据 / 结果）。

## 二、过程型意图（`pre` 表达的偏序）

[必须] 每个步骤声明 `pre`；无 `pre` 约束的步骤可任意排序。

### 意图：`reset-cluster`（重置集群档）

| 步骤 | 动作 | `pre` |
|------|------|-------|
| kubeadm-reset | `act cluster reset` | 存在 `/etc/kubernetes/admin.conf`（集群已初始化） |
| k8s-init | 重新供给集群（能力单元 `ensure-k8s`） | **不存在** `/etc/kubernetes/admin.conf`（即已 reset / 未初始化） |

### 意图：`decommission`（机器退役）

| 步骤 | 动作 | `pre` |
|------|------|-------|
| stop-services | 停控制面 / 监控 / 运行时 | 无 |
| kubeadm-reset | `act cluster reset` | 存在 `/etc/kubernetes/admin.conf` 或 `kubelet` 在跑 |
| keep-cache | 保留制品缓存（不清 `REGISTRY_DATA_DIR` / `CACHE_DIR`） | 无 |
| retire-clone | 提示可移除 base clone（`~/.andops/repos/<project>.git`，D7：机器域仅退役清） | 无 |

> [禁止] 把上述顺序固化为线性脚本——顺序由 `pre` 决定，其余交 AI 排序并留痕。
