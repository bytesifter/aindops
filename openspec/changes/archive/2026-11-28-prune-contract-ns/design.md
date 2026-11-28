# Design

## Context

- 契约测试的 ns 派生链：`BRANCH="contract-<ts>"`（`:46`）→ `ns_derive` → 各用例经 `up` / `test` 实建 ns；同一轮还会临时改写出 `GUARD_BRANCH` / `D6D_BRANCH` / `D6M_BRANCH` / `ITER_BRANCH` 四个分支身份（`:990` / `:1263` / `:1273` / `:1286`），各自派生自己的 ns。
- `cleanup()`（`:68-80`）的回收面只有 `BRANCH` 与 `ITER_BRANCH`；后者在早段退出时为空。
- 入口已有 `prune`，档位闭集 `images|tmp|all`（`deploy.sh:37`、`:1854-1856`）；`_prune_tmp`（`:1792-1837`）已是「年龄门 + dry-run 逐条 + `--yes` 才删 + 非目标机空集」的成熟形态。
- 入口已有 `recycle --ns <ns> --branch <分支>` 显式指认形态（规范 §一 :95），身份来源与派生形态解耦。
- 存量：F-33 实测累积 30 个、最老 3 天。

动机见 proposal.md「Why」，不复述。

## Goals / Non-Goals

**Goals**：① 本轮契约测试零新增泄漏；② 存量可经入口机械收敛（不需人工直连集群）；③ 与运行中的并发契约测试零互踩。

**Non-Goals**：不改 `ns_derive` 派生规则（不改身份链）；不回收非契约形态的 ns（生产 / 迭代 ns 仍走 `recycle --branch`）；不动一次性域（`--scope tmp` 已覆盖）；不做跨机收敛。

## Decisions

### D1 本轮自清走测试侧逐 ns 显式回收，不做 pattern 全删

`cleanup()` 逐个调用 `recycle --env test --ns <ns> --branch <分支>`，ns 列表由本轮已赋值的分支变量派生；变量为空即跳过该条。

- 理由：这些 ns 由本进程创建，身份确定，无需判据；`recycle --ns` 是已存在的合法显式指认形态。
- 备选：cleanup 时按 `andops-contract-*` 前缀全删 —— 否决：本机存在并发会话并行跑契约测试（本轮即有 A 批 / C 批两棵树），前缀全删会误删他人正在使用的 ns。
- 备选：把 `recycle` 的派生形态改成「顺带回收该 feature 名下全部 contract ns」——否决：让一个幂等动词的回收面随历史增长，破坏「回收 = 本分支派生对象」的语义。

### D2 存量收敛落在 `prune --scope ns`，不新增动词

`verb_prune` 的档位闭集扩为 `images|tmp|ns|all`；`_prune_ns` 复用 `_prune_tmp` 的形态（年龄门 / dry-run / yes / not_applicable），判据换成 ns。

- 候选面：只取 `ns_derive("contract-<数字>")` 形态（即 `andops-contract-<ts>`），不做正则泛匹配；
- 年龄门：`deploy.contract_ns_reclaim_age_days`（默认 7），读取方式与 `tmp_reclaim_age_days` 同源（`sed` 取键 + 兜底常量）；
- **活跃性守卫**：候选 ns 内存在 `phase=Running|Pending` 的 pod、或存在未终态 Job 时，记「仍在使用」并跳过——这是并发安全的唯一机械手段（年龄门不能证明无人使用）。
- 理由：`prune` 已是规范定义的「清理抓手」（§一 :97），新增独立动词会扩大 usage 闭集与分发面，收益为零。
- 备选：独立动词 `sweep-ns` —— 否决：同上，且 `prune` 的四态 / 确认门形态可完整复用。

### D3 规范只增面，不改 `recycle` 判据

§3.2 新增一段 `prune --scope ns`：候选由前缀 + 年龄门界定、[禁止] 触碰运行中 ns、`--dry-run` / `--yes` 门、非目标机 `not_applicable`、[禁止] 与镜像候选混判。既有的 `prune` 三条（候选显式指认 / 保留集 / 四态）与 `recycle` 四步原样不动。

- 理由：ns 是集群对象而非 registry 制品，删除判据与「按 digest 判」的镜像面不同；但四态报告与确认门形态可对齐，故只增不改。
- 备选：把 ns 收敛并入 `recycle` —— 否决：`recycle` 的判据面绑定分支身份，存量无主 ns 没有分支身份可用。

## Risks / Trade-offs

- [Risk] 年龄门 + 前缀仍可能命中「闲置超门限但仍在跑」的旧契约 run → 缓解：活跃性守卫（pod / Job 存在即跳过），且默认 `--dry-run` 输出完整 ns 列表供人核。
- [Risk] 分支名以 `contract-` 开头的手工 ns 被误纳入 → 缓解：候选面限定 `ns_derive("contract-<ts>")` 形态（数字后缀），dry-run 逐条展示 ns 全名。
- [Risk] `cleanup()` 逐 ns 回收在高失败率下拖长退场 → 缓解：回收失败只记 stderr 不改变退出码语义（回收是清场不是判定），已有先例形态（`:69-70` 的 `>/dev/null 2>&1`）。
- [Trade-off] 新增一个取值键 → 分发面多一默认值；接受，符合 §六.5 默认值分离（不写死在规范或脚本硬编码）。

## Migration Plan

1. 用例先行：`cleanup` 覆盖面（造两个 ns → 模拟 cleanup → 两 ns 均 absent）；`prune --scope ns`（桩 kubectl：命中 / 年龄门未过 / 活跃 pod / 非目标机四态）；
2. 实现：`cleanup()` 覆盖面 → `verb_prune` 档位扩 + `_prune_ns`；
3. 规范段 + 默认值键；
4. 集成：`deploy/tests/entry-contract.test.sh` 全绿；目标机跑一次 `prune --scope ns --dry-run`，候选清单与存量核对后入验证报告（真实删除交人工确认后执行）。
