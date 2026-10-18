# Design

## Context

动机见 `proposal.md` - Why。本设计只补齐「怎么做」，现状约束如下（均为实读代码/实测结论）：

- 归属判定实现在 `skills/and-machine-manage/scripts/lib/floor.lib.sh`：`fl_owner_of()` 输入是**单个路径**，输出四态 `machine | branch | app | unknown`；`fl_guard()` 用它喂 G1。凡目标不是路径，`fl_owner_of()` 必回 `unknown`，G1 必拒。
- 机制闭集与操作表在 `skills/and-machine-manage/scripts/act/act.sh`（`MECH_OPS`）：`fs:rm` / `service:{stop,disable,vacuum-journal}` / `package:purge` / `runtime:{rmi,prune}` / `cluster:{delete-ns,reset}` / `git:worktree-remove`。其中 `service:stop`、`service:disable`、`package:purge`、`runtime:rmi`、`cluster:delete-ns` 的 target **不是路径**。
- 观测面 `skills/and-machine-manage/scripts/observe/observe.sh` **自带一份**镜像分类（硬编码 `sha256:* -> machine`），与 `floor.lib.sh` 的判定**不共用**——同一对象在两面可得出相反结论（101 实测：观测判机器域可回收，执行 14/14 `DENY|G1|未归类`）。
- 保护集合已由**机器自证 + 声明面**推导（`scripts/lib/floor-set.sh`：`systemctl show -p StateDirectory/DataDirectory/LogsDirectory/CacheDirectory` + `fl_protected_declared`）。
- 上游设计已声明本能力：`recast-and-machine-into-ai-native-capability` D4（保护集合须由机器自证 + 声明面 + **运行时自省（`kubectl` ns/pv、`nerdctl` 镜像引用、`git` 分支存在性）** 合成）、`add-machine-analysis-and-reclaim-hygiene` D3（`nerdctl rmi` 是镜像的正确原语）。

## Goals / Non-Goals

**Goals:**

- 归属判定对**机制闭集可表达的一切 `(机制, 操作, 目标)`** 都能给出**确定域**，消灭「机制集能表达、G1 判不出」的死角。
- 判定规则**单一权威**：观测面与执行面共用同一判定，不再各留一份。
- 保持 G1 的保守语义：真正的未归类对象仍拒绝。

**Non-Goals（设计级边界，不重复 proposal 范围）：**

- 不改机制闭集，不新增机制 / 操作。
- 不引入「按命名空间 / tag 启发式选择性删除应用镜像」的能力（跨仓红线，见 `_shared/references/safety-redlines.md` §二）。
- 不改保护集合的自证方式（沿用 `floor-set.sh` 现有推导，只补 `runtime` 自省输入）。

## Decisions

### D1 · 判定锚从「路径」升为 `(机制, 操作, 目标)` 三元组

**选择**：把 `fl_owner_of(path)` 升为 `fl_owner_of(mech, op, target)`（保留原路径分支不动，新增**按机制解析**的分支）；`fl_guard` 传入三元组。

**理由**：缺口不在「某类对象漏了规则」，而在**判定的输入维度不足以表达对象**——机制集是「对象类型无关」的（单元 / 包 / 镜像 / 命名空间 / 路径），判定却是「路径专属」的。只加特例等于把不变量继续押在枚举上。

**替代**：

- *只给镜像加一条特例* → 否决：同类缺口仍在（单元 / 包 / 命名空间照旧死），且「机制集能表达、G1 判不出」这条不变量仍不成立。
- *把 target 统一编码成伪路径*（如 `image://sha256:…`）→ 否决：改的是调用方输入格式而非判定能力，且观测面已输出裸引用，会引入一层无契约保证的转换。
- *G1 拆两级（路径归属 + 对象归属）* → 与本方案等价，作为实现形态保留。

### D2 · 非路径对象的归属规则：声明面 + 自证，禁止臆断

原则与路径归属一致（`machine-standards.md` §三「声明面是护栏锚」、D4「机器自证」）：**能自证的自证，不能自证的要求声明，声明缺失即未归类**。

| 机制:操作 | target 形态 | 判定 | 依据 |
|-----------|-------------|------|------|
| `runtime:rmi` | `sha256:<digest>`（**无 tag** 悬空镜像） | **机器域** | 无主 / 机器自证（观测面已如此判）；回收走组件原语 |
| `runtime:rmi` | 带 tag（`<REGISTRY>/…`、`127.0.0.1:5000/…`、`docker.io/…`） | **应用域** | 节点 / 应用镜像归入口，机器域 [禁止] 选择性删除 |
| `cluster:delete-ns` | 命名空间名 | **非活动且非基线 → 机器域**（无主孤儿）；**基线或活动 → 应用域**；**取不到集群锚 → 未归类** | 孤儿口径 = 「无主」（`and-machine-manage` spec）；运行态基线 [禁止] 回收；**目标机无 ns↔项目锚点**，故以「活动 / 基线」为「有主」的可判据（见下） |
| `service:stop` / `service:disable` | 单元名 | 在**机器作用域清单**（声明面）内 → 机器域；否则 **未归类 → 拒** | 机器面只装机器作用域参数；不猜 |
| `package:purge` | 包名 | 同上 | 同上 |
| `*` | 解析不出域 | **未归类 → 拒**（不变） | 保守语义保留 |

- **机器作用域清单**：新增声明面键 **`MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES`**（`machines/<machine>.env`，机器层、非密），列出机器域单元 / 包名，与供给能力（`provision/capabilities.tsv` 的 `configure-*` 段）对应，由**机器面声明维护**。清单为空 / 缺失 → 该类目标判未归类（**保守拒绝，不猜**）并给出显式原因。**机制侧的自动同步不在本 change 范围**：机器域值的集中与「覆盖必达」归 `align-machine-domain-value-flow` 一条线，本清单届时纳入其统一值集（避免同一事实两处写）。
- **无主判定**（镜像 / 命名空间）走运行时自省：`nerdctl -n k8s.io images`（无 tag）与 `kubectl get ns` + 基线集合比对。

### D3 · 判定规则单一权威：观测面与执行面共用

**选择**：删除 `observe.sh` 中自带的镜像分类（`sha256:* -> machine` 硬编码），改为调用与 `act` 相同的判定函数；观测面只负责**采证据**，域判定只有一处。

**理由**：当前缺口之所以能长期存在，正是因为两面各写一份规则，无一致性校验。共用后，「观测判可回收、执行必拒」在结构上不可能再出现。

**替代**：*两面各留一份，加一致性测试* → 否决：测试只能守护已枚举的用例，规则仍会漂移。

### D4 · 不变量 + 确定性守卫：机制闭集全覆盖

**选择**：新增守卫测试，**遍历 `MECH_OPS` 表**，断言每个 `机制:操作` 组合（含无 target 的 `cluster:reset`）都能返回**显式的四态之一**，且 `unknown` 只能来自「规则判定的未归类」，**不得来自「判定函数不认识该机制」**。

**理由**：不变量「G1 必须能判定机制闭集可表达的每个组合」必须配确定性校验（`base-definition.md` §二要求不变量配机器可判定校验），否则下次新增机制 / 操作又会静默漏。

### D5 · 边界不变：只有「无主 / 无 tag」才进机器域

**选择**：新增规则一律以**无主 / 无 tag** 为前提；有 tag 镜像、活命名空间、未声明单元 / 包一律**不进**机器域。

**理由**：跨仓红线（`safety-redlines.md` §二）与 `and-machine-manage` spec 都要求机器域不选择性删除应用制品。放宽判定维度时，安全边界必须靠**对象形态**收紧，而不是靠调用方自觉。

## Risks / Trade-offs

- **[误删应用镜像]** → 仅 `sha256:*`（无 tag）判机器域；带 tag 一律应用域；每个判定分支配用例，含 `<REGISTRY>/…` 与 `docker.io/…` 反例。
- **[误删活命名空间]** → 命名空间判定 [必须] 叠加「活动 / 基线」事实：**活动或基线一律应用域**；仅**非活动且非基线**判无主孤儿。目标机取不到集群锚（`kubectl` 不可用 / 集群不可达）→ 未归类（保守拒绝）。**已知口径局限**：目标机没有 ns↔项目锚点，「无主」实际退化为「不存在或已回收」，该分支的实操价值有限——本 change 只保证它**判得出域**（不误拒、更不误删），不承诺「可回收无主 ns」。
- **[声明面缺失导致新规则静默失效]** → 清单缺失时判未归类并**留下可观测记录**（不静默放行也不静默拒绝），由 `and-readiness` 的声明面校验面暴露。
- **[放宽判定维度被误读为放宽安全]** → 在 `machine-standards.md` §五 G1 明确写「判定维度放宽 ≠ 归属放宽；未归类仍拒」，并把「机制闭集全覆盖」写成不变量。
- **[部署副本漂移]** → `.opencode/skills/and-machine-manage/**` 与 `skills/and-machine-manage/**` 由 `check_skill_copy_sync.py` 守护，必须同步（历史 change 已把副本同步列为风险项）。
- **[不影响既有可达路径]** → `fs:rm` / `runtime:prune` / `service:vacuum-journal` / `git:worktree-remove` 的判定分支不动，回归由现有 `tests/` 守住。

## Migration Plan

1. 改源：`floor.lib.sh`（判定签名升维 + 非路径分支）、`floor-set.sh`（运行时自省输入）、`act.sh`（按机制传上下文）、`observe.sh`（去硬编码、改共用判定）。
2. 改标准：`references/machine-standards.md`（§五 G1 / §七 判定循环口径）、`references/intents.md`（非路径对象的 target 形态）。
3. 补守卫：`tests/` 新增机制闭集覆盖用例 + 非路径对象正反例。
4. 同步部署副本 `.opencode/skills/and-machine-manage/**`。
5. 复验（在 101）：`observe` 输出的机器域候选可被 `act` 放行（悬空镜像），且 `prune` / `vacuum-journal` / `fs:rm` 无回归。

**回滚**：纯 skill 内文件改动，回退 commit 即可；无数据不可逆动作，无声明面迁移。

## Open Questions

无。（机器作用域清单键名已定为 `MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES`，见 D2；不再作为待定项。）
