# Proposal

## Why

`and-machine` 的回收范围是**按对象类型枚举**的固定五档，而非**按写地点穷举**；分析能力也未交给 AI（`checks/check.sh` 与 `orphans` 的发现段都是固定探针 / 枚举）。`101` 实测暴露三处后果：

1. **机器自建残留无档位覆盖**：provision 自己的暂存 `/root/andops-monitor`（743M）、`/root/andops-k8s`，以及历史 prep `/root/k8s-prep`（378M）、`/root/monitor-prep`（271M）都落在五档之外 → 约 1.39G 机器域残留无人回收（且 `configure-monitor`/`configure-k8s` 用完不清 `STAGE_DIR`，每轮供给再堆一次）。
2. **构建缓存无档位覆盖**：`buildkit` 缓存涨到 **13.21G（`buildctl du` 自判全部 reclaimable）**。根因是 buildkitd **从未配 GC 策略**（`buildkitd.service` 无 `--config`、无 gcpolicy），默认策略几乎不回收。
3. **入口调用被阻断**：`machine.sh` 分派到档脚本时**丢掉 `--machine/--repo`**，而 `common.sh` 又从 `.opencode/andops.yaml` 读 `active`（机器指针实为 `.opencode/machines/active`）→ `machine.sh reclaim --machine 101` 直接报 `未读到 active`。

现在把机器域治理补成 **分析层 AI 自主（只读、以写地点为锚）→ 清理层固化（每类型一个正确原语 + 门禁）**，并补上被漏掉的机器自建残留与构建缓存。

## What Changes

- **新增分析层 `analyze`（只读）**：以机器**写地点全集**为锚，AI 判定「域（机器 / 应用 / git）→ 类型 → 建议原语」，产出候选清单（机器域候选 + 应用域只读清单）；[禁止] 发任何写动作。
- **新增回收档 `hygiene`**：清**机器自建中间物**（provision 暂存 / 历史 prep；白名单路径，`rm -rf`）。
- **新增回收档 `buildcache`**：`buildctl prune`（机器域**运行时维护**，[禁止] `rm -rf /var/lib/buildkit`）；默认策略 `--keep-storage 10240 --keep-duration 336h`，人工确认。
- **`provision` 写入 buildkitd GC 策略**（`configure-buildkit` 落 `/etc/buildkit/buildkitd.toml`）：`maxUsedSpace = "10GB"` / `keepDuration = "336h"`，自管理 GC（治本），与 `buildcache` 档（显式兜底）并存。
- **口径切开**：`machine-standards.md` §五 区分"机器自建**运行态基线**（套件供给的 ns / 沙箱镜像，保留）"与"机器自建**一次性中间物**（暂存 / prep，可清）"。
- **修 `machine.sh` 参数转发缺陷**：分派档脚本时透传 `--machine/--repo`。
- **确立清理层原语原则**：清理 = (类型 → 正确原语) 的固化映射（fs 删除 vs 组件语义操作），[禁止] 统一 `rm`、[禁止] 绕过组件直删底层文件。
- **边界不变**：应用域 / 目标机 git / 机器基线一律**只读清单，线下报告 + 人**；机器域 [禁止] 写应用对象。

## Capabilities

### New Capabilities

无（本 change 补全既有机器域能力，不引入新的对外能力）。

### Modified Capabilities

- `and-machine`: 采用声明更新——新增**只读分析层**与 `hygiene` / `buildcache` 两个回收档，`provision` 增写 buildkitd GC 策略；确立"分析 AI 自主 / 清理固化"与"只清机器域、应用域只读"的边界。

## Impact

- **机器 skill**：`skills/and-machine/references/machine-standards.md`、`skills/and-machine/SKILL.md`、`skills/and-machine/scripts/machine.sh`、`skills/and-machine/scripts/analyze/**`（新）、`skills/and-machine/scripts/reclaim/{hygiene,buildcache}.sh`（新）、`skills/and-machine/scripts/provision/configure-buildkit.sh`；副本 `.opencode/skills/and-machine/**` 与 `.opencode/commands/and-machine.md` 同步。
- **spec**：`openspec/specs/and-machine/spec.md`（归档时合入 delta）。
- **非目标**：不改 runtime / registry / k8s / 监控 / age；不引入机器→项目的写通道；不在本 change 对 `101` 执行实际清理（运行期动作）；不实现应用域清理（归入口 `prune` / `and-tidy`）。
