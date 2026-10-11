# Design

## Context

动机与范围见 `proposal.md`。本设计固化探索中已确认的裁决与取证（均已在 `101` 实测）：

- **回收范围是"按对象类型枚举"**：`reclaim` 五档（reset-cluster / decommission / purge / cleanup-legacy / orphans）与 `orphans.sh` 的发现段都是固定枚举；`checks/check.sh` 是固定探针。**无 AI 分析层**。
- **枚举漏项实测**：`/root/andops-monitor`(743M，`configure-monitor` 的 `STAGE_DIR`，用完不清)、`/root/andops-k8s`、`/root/k8s-prep`(378M)、`/root/monitor-prep`(271M) 全部落在五档之外。
- **构建缓存无覆盖**：`/var/lib/buildkit` 13.21G，`buildctl du` 自判 **Reclaimable: 13.21GB**；`buildkitd.service` 无 `--config`、无 gcpolicy → 默认策略几乎不回收。
- **入口阻断**：`machine.sh` 分派档脚本只转发 `extra`，**丢掉 `--machine/--repo`**；`common.sh` 的 `am_machine_name` 从 `.opencode/andops.yaml` 读 `active`，而机器指针实为 `.opencode/machines/active`。
- **规范依据**：`AGENTS-skill.md §四`（机械层→脚本 / 推理层→LLM；手段[禁止]写死）；`base-definition.md §三`（触不可逆→写死+交人；可逆且可记账→AI 自主）；`AGENTS-deploy.md §二`（跨域只读：机器域[禁止]操作应用对象）。
- **口径现况**：`machine-standards.md §五`"机器自建对象视为基线"针对的是套件供给的 **ns / 沙箱镜像**（运行态）；host **暂存 / prep** 是一次性中间物，二者现被混在一起。

## Goals / Non-Goals

**Goals:**

- 补**分析层**：AI 自主、只读、以机器**写地点全集**为锚，判定域 / 类型并产出候选清单。
- 补**两个回收档**：`hygiene`（机器自建中间物）与 `buildcache`（构建缓存，组件原语）。
- `provision` 写入 buildkitd **GC 策略**（自管理，治本）+ 供给卫生（用完即清暂存，止未来出血）。
- 修 `machine.sh` **参数转发缺陷**，打通入口级调用。
- 固化"分析 AI 自主 / 清理固化 / 只清机器域"的边界。

**Non-Goals:**

- 不改 runtime / registry / k8s / 监控 / age 的供给逻辑。
- 不引入机器→项目的写通道；不清理应用域（应用镜像 tag / ns / 宿主数据 / 源码）。
- 不在本 change 对 `101` 执行实际清理（运行期动作，由用户显式驱动）。
- 不实现应用域清理（归入口 `prune` / `and-tidy`）。

## Decisions

### D1 分析层：AI 自主 · 只读 · 以写地点为锚

**L0 采集**（脚本，机械：ssh 取数）→ **L1 分析**（AI，推理：判域→判类型→出候选）→ **L2 清理**（固化）。锚 = 静态写地点根（`/root /opt /srv /var/lib /var/cache /usr/local /etc ~/.andops`）∪ 服务自证根（systemd / containerd / registry / buildkit / dpkg / k8s / nerdctl）。

**理由**：枚举式必漏（101 的 staging / prep / buildkit 全被漏）；`AGENTS-skill.md §四` 要求"判断/边缘情况"交 LLM。
**备选**：扩固定枚举 → 否决：永远追不上，且违背三分法。

### D2 域判定与边界

判定优先级（确定性）：git 域（`~/.andops/*`，归 skill）> 应用域（应用镜像 tag / 应用 ns / 有主应用宿主数据 / 应用源码 / 部署产物，只读）> 机器域（基线=保留 / 中间物 / 缓存 / 无主 / 脏）。未归类 → **停下报告**（[禁止] 臆断）。

**理由**：`AGENTS-deploy.md §二` 跨域只读；机器域[禁止]操作应用对象。应用域候选走**线下报告 + 人**。

### D3 清理层原语 = (类型 → 正确原语) 的固化映射

[禁止] 统一 `rm`：**fs 删除**（`rm -rf`，用于 staging/prep、`CACHE_DIR`、PVC 宿主目录）与**组件语义操作**（`buildctl prune` / `nerdctl rmi` / `kubectl delete ns` / `kubeadm reset` / `systemctl disable` + `apt purge`）分属两类。

**理由（取证）**：`/var/lib/buildkit` 有 `buildkitd.lock` 且 daemon active、`cache.db` 引用 snapshots/content → 直删破坏一致性；`buildctl prune --help` 明确其为 "clean up build cache"（daemon GC）。
**备选**：直删底层目录 → 否决（错误原语，需停服务且可能损坏）。

### D4 新增 `hygiene` 档（机器自建中间物）+ 供给卫生

- **止未来出血**：`configure-monitor` / `configure-k8s` 用完 `rm -rf` 自己的 `STAGE_DIR`（对齐 `configure-buildkit` / `configure-helm` / `configure-runtime`）。
- **收存量**：新增 `hygiene` 档，清**白名单**机器自建章（`/root/andops-*`、`/root/*-prep` 等）。

**理由**：`§六 标准未覆盖→停下报告`，故必须显式定义；白名单 [必须] 显式，防误删。

### D5 `buildcache` 档 + `buildkitd` gcpolicy，两者并存

- **手动档（兜底）**：`reclaim --tier buildcache` → `buildctl prune`（无 dry-run；以 `buildctl du` 前后对比复评）。
- **治本（自管理）**：`provision`（`configure-buildkit`）写 `/etc/buildkit/buildkitd.toml` 的 `[[worker.oci.gcpolicy]]`。

**理由**：现状是"**从未配策略**"而非"不回收"；daemon 自管理避免人工盯。

### D6 策略值：上限 10GB + 保留 14 天

`--keep-storage 10240`（= `MaxUsedSpace`，单位 MB）与 `--keep-duration 336h`（= `KeepDuration`；Go duration 无 `d`，14天=336h）；gcpolicy 侧 `maxUsedSpace="10GB"` / `keepDuration="336h"`。合并语义 = 保留 `max(10GB, 近14天)`。

**理由**：语境为"止血 13G"，故 10GB 取**上限**；14 天窗口保留热缓存。
**依据**：`client/prune.go` `WithKeepOpt(keep-duration, keep-storage-min, keep-storage, free-storage)` → `KeepDuration / ReservedSpace / MaxUsedSpace / MinFreeSpace`；`buildkitd.toml` 文档同义字段。

### D7 修 `machine.sh` 参数转发 + active 来源对齐

分派 `reclaim/*.sh` / `provision/*.sh` 时透传 `--machine` / `--repo`；`am_machine_name` 优先读 `.opencode/machines/active`（与 `AGENTS-deploy.md §九` 声明面一致），`.opencode/andops.yaml` 的 `active` 仅作回退。

**理由**：实测 `machine.sh reclaim --machine 101` 报 `未读到 active`，入口级不可用。

### D8 `§五` 口径切开：运行态基线 vs 一次性中间物

`machine-standards.md §五` 明确：套件供给的 ns / 沙箱镜像 = **运行态基线（保留）**；provision 暂存 / prep = **一次性中间物（可清）**。

**理由**：不切开则 `hygiene` 与 `§五`"机器自建=基线、不回收"直接冲突。

### D9 `analyze` 输出形态

新增只读动词 `analyze`（`machine.sh analyze [--machine <名>] [--json]`），输出候选清单（域 / 类型 / 占用 / 证据 / 建议原语/档位）+ 应用域只读清单。

**理由**：与写动作物理分离（对齐 `checks/` 只读面）；供人逐项确认。

## Risks / Trade-offs

- **[hygiene 误删]** → 白名单路径显式 + 只清已知机器自建章 + 破坏性须确认 + 复评。
- **[prune 无 dry-run]** → 门禁 + `buildctl du` 前后对比复评 + `keep-storage` 上限兜底。
- **[gcpolicy 与默认策略交互]** → 显式写入单条 gcpolicy；无策略时默认几乎不回收（现状即此）。
- **[入口参数修复影响既有调用]** → 仅补转发 / 对齐 active 来源，不改既有语义。
- **[副本同步]** → `.opencode/skills/and-machine/**` 与 `.opencode/commands/and-machine.md` 由 `check_skill_copy_sync.py` 守护，须同步。
- **[分析主观性]** → 分析只读、只产候选；域外对象不清理；未归类停下。

## Migration Plan

1. andops 侧：改 `references/machine-standards.md`、`SKILL.md`、`scripts/machine.sh`；新增 `scripts/analyze/**`、`scripts/reclaim/{hygiene,buildcache}.sh`；改 `scripts/provision/configure-monitor.sh` / `configure-k8s.sh`（用完清暂存）/ `configure-buildkit.sh`（写 gcpolicy）；同步 `.opencode/` 副本。
2. spec：本 change 的 `and-machine` delta 归档时合入 `openspec/specs/and-machine/spec.md`。
3. 运行期（用户显式驱动，另步）：`analyze` → 人确认 → `hygiene` / `buildcache`；重跑 `provision` 写 gcpolicy。
4. 回滚：纯文本 / 脚本可 revert；gcpolicy 可删；无数据破坏（回收项均为可重建 / 中间物）。

## Open Questions

- **`hygiene` 白名单的具体集合**（`/root/andops-*`、`/root/*-prep` 之外是否含历史脚本 / 日志如 `reset-machine.log`）：属实现细节，不改 spec / 方案 / 任务分解。
- **策略值是否经机器声明面可覆盖**（类 `DNS_SERVERS`）：可延后，默认 10GB / 14天。
- **分析层是否并入 `check` 只读面**：实现细节，倾向独立 `analyze` 动词（见 D9）。
