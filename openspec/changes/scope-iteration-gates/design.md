# Design

## Context

- `judge()` 先解析当前迭代（`iteration`），再调 `iteration_binding(dirpath, review_base, profile, ref)`；后者用 `touched_iterations()` 汇总本分支触碰的全部迭代，作为 `declared` 的来源。
- 门 9 在 `verify-standards.md` §三 固定为 `check_lifecycle_object_list.py <仓库根>`（全仓递归），历史实例违规即红。
- 历史实例（`2026.11.22-docs-restructure`、`2026.11.25-norm-tier-and-authority`、`2026.11.26-align-norm-four-layers`）曾用 `-` / `->` 作终端标记、部分 owner / lifetime 与 A 表不符；本轮已按 A 表合法化，但「修复历史数据」本身又会把历史迭代拉进第 4 门。

## Goals / Non-Goals

**Goals**：门禁判定面 = 当前迭代；历史债的记录 / 修复不阻塞后续迭代；保留审计面的全仓校验能力。

**Non-Goals**：不改 A / B / C 契约与状态闭集；不把历史修复搬进门禁；不引入「跨迭代携带」新语义（一条分支仍只对应一个迭代）。

## Decisions

### D1 `iteration_binding` 只判当前迭代

新增 `iteration: str | None = None`：非空时 `iters = [iteration]`；为空时保持旧行为（兼容非 judge 调用）。`judge()` 传其已解析的 `iteration`。

- 理由：分支↔迭代是一对一身份链（`feature/<feat_dir>` ↔ `<YYYY.MM.DD>-<feat_dir>`）；把「顺手改到的其他迭代目录」纳入判定面必然产生假违规。
- 备选：只排除「仅 lifecycle.json 变更」的迭代——否决：仍是按路径特判，新形态的历史数据修复还会复发。

### D2 第 9 门加迭代过滤，而不是关掉全仓校验

`check_lifecycle_object_list.py` 增 `--iteration <名>`（只校该迭代目录）；缺省全仓保持，供审计 / 治理面统一修复时使用。

- 理由：门禁只要自己的；审计面仍要全仓能力，二者共用同一实现。
- 备选：门禁侧改跑「按迭代目录传参」——否决：checker 契约是以仓库根为参数，传迭代目录会改变语义。

### D3 历史债记录口径

历史实例不合规 → 登记台账（缺少证据时由 `and-workitem-register` 统一登记）+ 审计面统一修复；门禁不再以它们判红。本轮已顺手合法化的 3 份实例保留修复（合规即绿）。

## Risks / Trade-offs

- [Risk] 当前迭代若真的改了别的迭代目录，门禁不再提醒 → 缓解：`docs_triad` 与审计面仍可见（第 5 门只看当前迭代是既定口径）；跨迭代改动由审计 / 治理面发现。
- [Trade-off] 历史债不再有门禁兜底 → 接受：由台账与审计面统一收口，避免「老债永久阻塞新迭代」。

## Migration Plan

1. 引擎：`iteration_binding` 参数 + `judge` 传参（先加用例）；
2. checker：`--iteration` 过滤 + 用例；
3. 标准：第 9 门命令与口径句；
4. 镜像同步 → 本迭代重跑门禁（应恢复 `iteration_binding=ok`，其余门不受影响）。
