# Proposal

## Why

`and-machine-manage` 的执行面（`act`）声明了机制闭集（`fs` / `service` / `package` / `runtime` / `cluster` / `git`），但归属判定（G1 的输入）只认**文件系统路径**：判定函数对任何不是路径的目标一律返回「未归类」，而 G1 对未归类**保守拒绝**。于是机制闭集里凡目标不是路径的操作——**单元名、包名、镜像引用、命名空间名**——都被恒定拒绝：

- `intents.md` 里写明的「脏机器收敛」（组合 `package` / `service` / `fs` 卸 docker / 旧监控）**整条不可达**；
- `cluster:delete-ns`（应用命名空间回收）不可达；
- `runtime:rmi` 不可达。

这不是新缺陷，而是**设计与实现脱节**：上游已把「镜像的正确原语」和「运行时自省」写进设计——`2026-10-11-add-machine-analysis-and-reclaim-hygiene` 的 D3 固化「`nerdctl rmi` 是镜像的正确原语」、D9 让分析面输出可回收候选；`recast-and-machine-into-ai-native-capability` 的 D4 声明保护集合须由「`systemctl` 自证 + 声明面 + **运行时自省（`kubectl` ns/pv、`nerdctl` 镜像引用、`git` 分支存在性**）」合成。但实现里 `fl_owner_of()` 从未落地这些非路径输入。

现场证据（`101`，2026-10-16）：观测面把 **14 个悬空镜像**列为机器域可回收候选（`owner=机器`、`mechanism=runtime`、`reversible=yes`），执行面 14 次全部返回 `DENY|G1|未归类（保守拒绝，[禁止]臆断）`。观测与执行对同一对象给出相反结论——**观测面判可回收、执行面必拒**，契约自相矛盾。

## What Changes

- **归属判定从「路径锚定」改为「对象类型无关」**：按 `(机制, 操作, 目标)` 三元组判定对象域，路径与非路径目标同等可判。
- **补非路径对象的归属规则**：
  - `runtime:rmi` —— 镜像引用：**无 tag 的悬空镜像**（`sha256:<digest>`）判**机器域**（可经组件原语回收）；**带 tag 的节点 / 应用镜像**判**应用域**（归入口，[禁止] 机器域回收），维持既有边界。
  - `cluster:delete-ns` —— 命名空间名：应用命名空间归应用域（回收归入口 / 集群语义判定）；套件供给的运行态基线 [禁止] 回收。
  - `service:stop` / `service:disable` —— 单元名：机器域单元的收敛动作放行；归属未定的单元保守拒绝。
  - `package:purge` —— 包名：同上。
- **建立不变量**：**G1 必须能判定机制闭集可表达的每一个 `(机制, 操作, 目标)` 组合**；判不出即视为实现缺口（而非默默拒绝）。
- **补确定性守卫**：为机制闭集的每个 `机制:操作` 至少一条「归属判定可给出确定域」的用例，防止再次出现「机制集能表达、G1 判不出」的死角。
- **兑现 `recast` D4**：让归属判定的输入（运行时自省的镜像引用 / 命名空间）与设计声明一致。

**非目标（Non-goals）**：

- 不改机制闭集（不新增机制 / 操作）。
- 不放宽 G1 的保守语义——**真正未归类**的对象仍 [必须] 停下报告、拒绝。
- 不改应用域 / 入口域边界；不引入「按命名空间启发式删应用镜像」的能力。
- 不动已可达路径（`fs rm` / `runtime prune` / `service vacuum-journal` / `git worktree-remove`）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。本次为 skill 内部**行为标准 + 实现**变更，不改变采用声明的范围枚举（悬空镜像 / 孤儿回收本已在册）。按 `openspec/specs/and-machine-manage/spec.md` 的 `Scenario: 行为标准变更不同步 spec`，本变更 SHALL NOT 产生 spec delta；`.openspec.yaml` 声明 `skip_specs: true`。

## Impact

**改动面（源仓库 `skills/`，须同步部署副本 `.opencode/`）**

| 文件 | 改动 |
|------|------|
| `skills/and-machine-manage/scripts/lib/floor.lib.sh` | 归属判定改为按 `(机制, 操作, 目标)` 判定；补非路径对象规则 |
| `skills/and-machine-manage/scripts/lib/floor-set.sh` | 运行时自省输入（镜像引用、命名空间）与设计 D4 对齐 |
| `skills/and-machine-manage/scripts/act/act.sh` | 按机制传递归属判定所需的上下文（如适用） |
| `skills/and-machine-manage/references/machine-standards.md` | §五 G1 / §七 判定循环：写明「对象类型无关」与「机制闭集全覆盖」不变量 |
| `skills/and-machine-manage/references/intents.md` | 明确非路径对象的 target 形态（镜像 / 单元 / 包 / 命名空间） |
| `skills/and-machine-manage/tests/` | 新增归属判定用例（机制闭集覆盖守卫） |
| `.opencode/skills/and-machine-manage/**` | 部署副本同步（`check_skill_copy_sync.py` 守护） |

**不改**：CLI（`cli/`）、`openspec/specs/**`、其他 skill、机器声明面（`.opencode/machines/`）。

**风险**：G1 是机器域唯一的安全闸门，放宽「非路径对象可判」时若把有主对象误判为机器域，将导致误删（如误删带 tag 的应用镜像 / 活命名空间）。缓解：新增规则只管**无主 / 无 tag** 形态；带 tag 镜像与活命名空间仍判应用域或保守拒绝；每个新增规则配守卫用例。
