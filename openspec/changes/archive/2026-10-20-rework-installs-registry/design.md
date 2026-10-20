# Design

## Context

动机见 `proposal.md`；行为契约见 `specs/andops-cli/spec.md`。本文件只记录实现取向与取舍。

现状（由只读观测确认，非推测）：

- 登记表 `~/.andops/installs.json` 为 v1：顶层 `version` + `installs[]`，每项含 `path` / `repoRoot` / `registeredAt` / `lastUpdatedAt` / `cliVersion`（`cli/src/installs.ts`）。
- 写入点三处：`and init` 成功后 `upsert`；单项目 `and update` 对"已装未登记"自动 `upsert`；`and update --all` 只 `touch`（`cli/src/commands.ts`）。
- `--all` 逐项判定顺序：`pathExists` → `--skip-worktrees` → `isInstalledProject` → 源校验。`missing` / `not-installed` 只报告、跳过，从不修改登记表。
- 权威 skill 集合为 `skills/` 目录（`cli/src/registry.ts` 已无独立清单），登记表与 manifest 均为运行期产物。

本机实测（解释"为什么会攒死账"，作为设计动机的实证）：

- 5 条登记中 1 条为死账：路径已被回收的 worktree，且其 `repoRoot` 指向它自己（源校验失败）。
- 另外 4 条的 `repoRoot` 全是同一个 `D:/code/andops` —— 源在实践中就是全局唯一值，逐条冗余存储没有带来任何实际收益。
- 两条 worktree 条目由 opencode 会话中的 agent 在执行 `and update`（`--repo .` 或 `--repo <源>`）时经"已装未登记 → 自动登记"写入；managed 仓库把 `.opencode/` 提交进 git，使任何 worktree 一出生就满足"已安装"。

## Goals / Non-Goals

**Goals:**

- 让登记表只有一个源，并把"表里每一项都仍然是一个可维护目标"作为可自愈的不变式。
- 迁移对用户零操作：读兼容 v1，写自动落 v2。
- 清理行为完全落在既有的"计划 → 一次确认"门禁内，不新增 flag、不引入新的状态轴。
- 只读命令（`and list`）保持零写入，包括不触发迁移。

**Non-Goals:**

- 不做目录扫描、自动采纳、目标种类字段或 `disabled` 排除态。
- 不改 `and init` 首次安装语义、skill 分发范围、源可信度校验（`cli/templates/AGENTS.md.template` 判据）。
- 不修"活着的多余副本"（如仍存在的 worktree 条目）：它无害，等它死后由清理收走。
- 不做 git commit/push，不备份/回滚项目文件。

## Decisions

### D1 · schema v2：源提升为顶层唯一字段

```
  v1                                    v2
  { version: 1, installs: [             { version: 2,
      { path, repoRoot, ... } ] }         source: { repoRoot: "..." },
                                          installs: [ { path, ... } ] }
```

**选择**：v2 顶层 `source.repoRoot`（可空字符串→ `null`），登记项只保留 `path` / `registeredAt` / `lastUpdatedAt` / `cliVersion`。

**理由**：源的逐条冗余是本机唯一"偏离项"的来源（那条死账的 `repoRoot` 指向自己），全局化后该失效模式在结构上不存在；且 `and --all` 只需校验一处。

**替代**：保持 per-entry（保留"不同项目来自不同 checkout"的表达力，但实测无人使用，且是死账来源）；另开一个全局配置文件（多一个需要独立声明面/迁移的文件，收益相同而成本更高）。

### D2 · 迁移：读兼容双版本，写一律落 v2

**选择**：`loadRegistry` 接受 `version` 为 1 或 2；v1 在内存中归一化为 v2 形状（`source` 取数组顺序中**第一条通过源可信度校验且不是 linked worktree** 的 `repoRoot`；无则 `null`）。任何写路径（`upsert` / `touch` / `remove` / 新增加清理）序列化时一律写 v2。`and list` 只读，因此 v1 文件在只读场景下保持原样。

**理由**：`installs.ts` 现有契约对"`version` 不受支持"是硬报错且**拒绝静默重建**——若直接 bump 到 2 而不做兼容，本机所有 `and` 命令（含 `and list`）会立刻失败。双版本读取把迁移成本降到"下次写入时"，同时保住 `and list` 的零写入契约（spec「and list」明确要求）。

**替代**：读取时即就地迁移（破坏 `list` 零写入）；新增 `and registry migrate` 子命令（多一条命令面，且用户不执行就一直卡在报错上）；迁移时"全部条目取众数/最新"（比"首条有效"更难解释，且本机首条恰好就是规范的源）。

### D3 · 清理范围：`missing` 与 `not-installed` 都清

**选择**：两者都从登记表移除；`unreachable` / `blocked` / `skipped` 保留。

**理由**：不变式是"每项都是当前可维护目标"。`not-installed` 的误杀风险（worktree 刚 checkout、部署面被 `git clean` 清掉）救济成本是一次 `and update --repo`，低于长期留垃圾的成本；且清理落在计划确认内，用户看得见。

**替代**：只清 `missing`（清不掉本机那条真实死账，它正是 `not-installed`）；加 `--prune-stale` 显式开关（把一次日常维护拆成两步，与"顺手清理"的目标相悖）；引入目标种类/排除态字段（原设计已明确回避的第二状态轴）。

### D4 · `unreachable`：用卷根判可达性

**选择**：路径不存在时，再取 `path.parse(p).root`（`D:/`、`//server/share/` 等）做一次存在性判定：卷根存在 → `missing`（可清）；卷根不存在 → `unreachable`（不清、报告）。

**理由**：`fs.access` 对"卷未挂载"与"目录已删"返回同一个 `ENOENT`。全局化后一次误清会带走**整张表在一个卷上的全部条目**（本机 `D:` 上就有 3 条），代价远大于多一次 `stat`。这也是"源全局统一"的对称补偿：源变单点，目标误清风险必须收紧。

**替代**：把"卷不可达"也当 `missing` 一起清（一次盘未挂载即清空半个登记表）；枚举系统卷列表（平台相关、复杂）；要求 `--force` 才清（把日常清理变成需要人工决策的动作）。

### D5 · 清理位置与原子性：计划 → 确认 → 单次清理写 → apply

```
   1. 读登记表（双版本归一化）
   2. 逐项判定：missing / not-installed / unreachable / skipped / blocked / 可写
   3. 输出计划（含"将清理 K 项"）+ 一次确认        --yes 跳过 / --dry-run 到此为止
   4. 单次 mutate：批量移除失效项                  <-- 新增，一次锁 + 一次原子写
   5. 逐项 apply + 逐项 touch（保持现状）
```

**理由**：清理是"修复不变式"，与"记录我维护过"（touch）是两种语义，分开两次写比合并成一次更可解释；同时把"登记表写失败即停止后续"这条既有纪律落在**清理**这一步——失败时还没开始任何 apply，没有半成品。

**替代**：把清理与所有 touch 合并成一次末端写（会架空 spec 的"登记表写入失败 SHALL 停止后续 apply"，因为 apply 早已跑完）；清理放在 apply 之后（清理失败时项目已更新，且它本与更新无关）；逐项删登记（N 次锁与 N 次原子写，无收益）。

### D6 · 状态词表：新增 `pruned` 与 `unreachable`，每项按终态计一次

**选择**：`--all` 汇总键为 updated / unchanged / partial / blocked / `unreachable` / skipped / failed / `pruned`（`pruned` 覆盖被清理的 `missing` 与 `not-installed`）。`missing` / `not-installed` 仅在**未发生清理**时出现（即 `--no-register` 抑制清理时）。

**理由**：若同时输出"观察状态"与"终态"，同一个条目会被计两次，汇总不再可核对。`--no-register` 恰好是清理被抑制的唯一路径，因此旧的两个键不至于变成永远为 0 的死键。

**替代**：始终保留 `missing` / `not-installed` 计数并另加一个 `pruned`（同项双计）；用动作字段而非状态表达清理（`--all` 的报表一直是按状态汇总，动作清单只描述部署面）。

### D7 · `--strict` 失败集

**选择**：`--strict` 在 blocked / partial / `unreachable` / failed 时退出 1；`pruned` **不算**失败。

**理由**：清理是一次成功的和解，若它让 CI 门禁变红，"修复"与"失败"就同形了。`unreachable` 相反：它是"引用了当下不可达的东西且我们刻意不动它"，正是门禁该报的异常。

**替代**：把 `pruned` 也当失败（自相矛盾）；把 `unreachable` 当正常（门禁失去意义）。

### D8 · 单项目 `--repo` 重钉的是全局源

**选择**：单项目显式 `--repo` 更新成功后，重钉 `source.repoRoot`（影响全部登记项）；`ANDOPS_REPO` 覆盖、`--all --repo`、`--no-register`、`--dry-run` 一律不回写。重钉 SHALL 受 D12 的主 checkout 门禁约束。

**理由**：源既然唯一，重钉的对象也只能是那个唯一源。保留"只有显式 flag 才重钉"这一门槛，把影响面扩大这件事限制在用户明确的动作里。

**替代**：全局化后干脆取消重钉（用户换 checkout 后无处修正）；让 `--all --repo` 也重钉（一次批量迁移会静默改掉全局源，风险最大）。

### D9 · 判定顺序不变，`skipped` 天然不进入清理

**选择**：保持 `pathExists` → `--skip-worktrees` → `isInstalledProject` → 源校验的现有顺序。

**理由**：`--skip-worktrees` 命中的项在到达 `not-installed` 判定前就已 `continue`，因此"主动跳过"永远不会被误当成"死亡"——无需为清理额外加保护逻辑，`--skip-worktrees` 本身就是现成的护栏（spec 已在 `--skip-worktrees 跳过` 场景显式要求"不移出登记表"）。

### D10 · 不加 flag

**选择**：清理是 `and update --all` 的内建行为，不引入 `--prune` / `--prune-stale` 等开关。

**理由**：`--all` 的定位就是"把登记表跑一遍并保持它能用"；`--no-register`（不写表）与 `--dry-run`（零写入）已经完整覆盖"我只想看看"和"别动表"两种诉求。

**替代**：加开关（默认行为仍会攒垃圾，且新增参数组合需扩 `cli/src/args.ts` 的白名单与校验）。

### D11 · 测试取向

沿用既有约定：`node:test` + `node:assert/strict`，测试文件 `cli/test/*.test.mjs`，全部文件系统用例走 `fs.mkdtemp(os.tmpdir())` 并把 `ANDOPS_HOME` 指向临时目录。关键用例：v1→v2 迁移（有序取值 / 无有效源 / list 不迁移）、`missing` 与 `not-installed` 被清理、卷根不可达时不清理（用不存在的盘符构造）、`--no-register` 与 `--dry-run` 不清理、清理写失败不开始 apply、`--strict` 对 `pruned` 与 `unreachable` 的相反口径、JSON 含清理路径。

### D12 · 全局源写入：seed / pin / none 三态 + 主 checkout 门禁

**选择**：写入全局源拆成三种互斥语义，并显式建模（不允许用 `source: undefined` 混指"不写"）：

| 模式 | 触发 | 语义 |
|------|------|------|
| `none` | `--no-register`、`--dry-run`、本次无权威来源 | 不碰 `source` |
| `seed` | `and init`；`and update` 的自动登记 | 仅当 `source` 为空时写入（`--repo` 或 `ANDOPS_REPO` 均可） |
| `pin` | `and update` 的显式 `--repo` | 无条件覆盖 |

**理由**：种子与重钉的授权强度不同。初始化时登记表尚无源，不写就会诞生"有条目无源"的坏表；而覆盖已有源会改变全机行为。把两者合成一个 `source` 参数，会让某条调用路径悄悄重钉。`ANDOPS_REPO` 只允许 seed 不允许 pin：环境变量不应改全局配置。

**门禁**：任何 `seed` / `pin` 前判定源目录是否为 linked worktree（复用 `detectLinkedWorktree`）。是则拒绝写入并警告；`and init` 在"需要 seed 且源是 worktree"时直接报错退出 1（因为继续会建出无源登记表），`and update` 则跳过写入、继续本次更新。

**替代**：让 init 也 pin（一次安装顺带改全机源，惊讶值最高，且会推翻刚完成的 v1→v2 迁移选源）；只在源为空时写且不校验 worktree（把一次性目录种成全局源，影响面从 1 条变成全表 blocked）；把源写入完全移出 CLI、只允许手改 JSON（失去可发现性）。
## 多项目业务流程

**首次接入（N 个项目，一个源）**：第一个 `and init --repo <稳定 checkout>` 部署并登记，同时种下全局源；后续 init 只部署登记、不改源（同值无提示）。存量已装项目用 `and update --repo <稳定 checkout>` 自动登记（空源时同样种下）。之后 `and list` → `and update --all --dry-run` → `and update --all`。

**日常更新**：`--all` 读表（v1 只在写时迁移）→ 校验全局源（无效且无覆盖即退出 1）→ 逐项判定 → 一次确认（含清理项）→ 单次批量清理 → 逐项 apply + touch → 按终态汇总。

**新增单项目**：源相同静默；源不同则部署登记但保留原源，并警告"本次安装自 X、后续用 S"——收敛方式只有两条显式动作：`and update --repo X`（全机换源）或 `--no-register`（一次性安装）。

**换源**：`and update --repo <新>` 重钉（受 D12 门禁）；`--all --repo` / `ANDOPS_REPO` 只覆盖本轮。换源后各项目 `AGENTS.md` 指针仍是旧源，靠下一次 update 的 refresh 收敛；被 blocked 的项目不会跟着改。

**项目消失 / worktree**：`missing`（卷可达）与 `not-installed` 在 `--all` 中被清理；`unreachable` 保留；worktree 批量维护用 `--skip-worktrees`，worktree 内自同步用 `and update --repo . --no-register`。

## Risks / Trade-offs

| 风险 | 缓解 |
|------|------|
| 误清 `not-installed`（worktree 刚 checkout / 部署面被 `git clean` 清掉） | 清理出现在计划与结果中；恢复成本是一次 `and update --repo <源>`；`--skip-worktrees` 与 `--no-register` 是现成护栏 |
| 卷不可达被误判为 `missing`，一次清空该卷全部条目 | D4 的卷根判定；`unreachable` 永不清且在 `--strict` 下报警 |
| 单项目 `--repo` 重钉影响全部登记项（影响面大于从前） | 只有显式 `--repo` 才重钉；`ANDOPS_REPO`、`--all --repo`、`--no-register`、`--dry-run` 均不回写；重钉写在同一份文档化契约里 |
| v1 迁移丢弃与首条不一致的 `repoRoot` | 只丢弃"与首条不同"的值；本机无此类损失；`and list` 在迁移前仍按 v1 原样可读 |
| 全局源成为单点（坏源挡住整批） | `--repo` / `ANDOPS_REPO` 一次性覆盖；错误信息要求显式提供源；`--all --repo` 不回写以免污染 |
| 旧版 CLI 读到 v2 登记表 | 旧实现按"版本不受支持"硬报错且不覆写（不静默重建），无数据损坏；升级顺序在发布说明中提示 |
| 空壳目录（无 `.git` 的残留 worktree）无法被 worktree 判据识别 | 不依赖 worktree 判据清理：它按 `not-installed` 走清理路径 |
| 首次种源即定型：首个 init 用的 checkout 决定全机源 | 种子只在源为空时发生；源不同时警告并给出 `and update --repo X`；不做静默覆盖 |
| 门禁误判（非 git 目录、submodule） | 只拦 linked worktree；非 git 目录与 submodule 按主 checkout 放行，不额外限制 |

## Migration Plan

1. 代码合入后在 `cli/` 执行 `npm run build`（`and` 的 npm link 指向该构建）。
2. 无需手工迁移：本机首次发生登记表写入时自动落 v2。
3. 手动核对顺序：`and list`（确认 v1 只读展示、不迁移）→ `and update --all --dry-run`（确认计划报出将清理项）→ `and update --all`（确认清理后汇总为 `pruned`）。
4. 回滚：`installs.json` 是用户级文件，可手工改回 v1 形状（保留 `path` 即可）或删除后由项目内 `and update --repo <源>` 重新登记；CLI 不备份、不改项目文件。
