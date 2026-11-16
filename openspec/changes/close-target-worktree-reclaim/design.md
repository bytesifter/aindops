# Design

## Context

动机见 `proposal.md - Why`。已核实的现状：

- `safety-redlines.md` §三 判据① 要求「现场每一件未跟踪 / 忽略 / 已修改文件都须带 `blob-reachable` / `same-path-equal`」；忽略目录 [必须] 二次展开后逐件取 blob。判据② 有例外「工具拥有且不承载人工改动的生成物」，判据① 没有。
- 实测代价：`machines/active` 指向的测试机上 `feature/closeout-chain-hardening` 一棵树含 `node_modules` 248 / `__pycache__` 72 / `.pytest_cache` 4 件（共 324 件缓存）；这些不在 git 对象库，逐件 `same-path-equal` 恒不成立。
- 乙档现行定义：`reclaim-contract.md` §一「已合并载体残留（**无损**）→ 批量清单 + 一次授权 + 全量尖端 SHA」；`discard-standards.md` §二同口径。而实测 20 棵已合并目标机工作树逐棵 3–32 件未跟踪，抽样 `add-capability-unit-selection` 13/13 `ABSENT`、`fix-integration-evidence-integrity` 19 `SAME` / 4 `DIFF` / 6 `ABSENT`（`dev-notes/governance/20261116-211500/report.md:69-92`）。
- 治理报告模板 `## 已合并载体残留（无主）` 的第四列已写「未收敛项（附「可由 git 还原」判据结论）」——判据结论位已存在，只是**乙档的授权形态**没有跟着这个结论走。
- `discard-standards.md` §四 / `safety-redlines.md` §一、§五 规定废弃入口 = master worktree、已合并主回收归 admit：**逐对象删除动作在 feature 侧无权限**。
- 本仓 `openspec/` 不设 specs，`.openspec.yaml` 已声明 `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 判据① 与判据② 对齐：工具生成物有例外，人工内容仍须逐件证据。
- 授权形态由**可还原性**决定：无损才可批量，不可还原必须逐对象。
- 演练有可执行判据（对象选择 / 四态 / path / proof / 失败纪律），执行主体与证据字段固定。

**Non-Goals:**

- 不执行真实删除（入口权限 + 不可逆动作；归准入后的 `and-feature-discard`）。
- 不改 `git worktree remove` 的拒绝语义，不引入 `--force` 兜底。
- 不改 104 条已合并孤儿分支 ref 的乙档形态（无内容风险）。
- 不改应用制品 `prune` 余项（F-53，另轮）。

## Decisions

### D1 判据① 例外：目录白名单 + 三条前提 + 报告列明

**选择**：例外只认**固定目录形态白名单**——`node_modules/`、`__pycache__/`、`.pytest_cache/`、`.ruff_cache/`、`.mypy_cache/`；[禁止] 纳入 `temp/`、`runs/`、`build/`、`dist/` 等可能承载人工产物或证据的目录。命中例外 [必须] 同时满足三条：① 该目录被 `.gitignore` 覆盖（`git check-ignore -q -- <path>` 抽样成立）；② 目录内 [禁止] 含受跟踪文件（`git ls-files -- <dir>` 为空）；③ 报告逐目录列文件数与「工具生成、不承载人工改动」判定依据。判据① 的其余部分（逐件展开、忽略件并入判定、[禁止] `clean -x`）不变。

**理由**：F-64 的代价是「与 git 无关的缓存永远取不到 blob」，不是「不想取证」；白名单 + 三条前提把例外锁在工具生成物上，人工产物目录留在逐件判定面。

**备选**：按文件名 glob（否决：脆弱、跨项目不适用）；把缓存目录整体移出取证面（否决：等于放弃判定，且不同项目生成目录不同）；只给「忽略件」豁免而不管未跟踪件（否决：未跟踪的缓存同样取不到 blob）。

### D2 乙档定义收紧：无损才可批量

**选择**：`reclaim-contract.md` §一 的乙档定义改为「已合并 **且判据① 全部满足（逐件可还原，或命中 D1 例外并已列明）**」；`discard-standards.md` §二 / §三 同步。不满足者 [必须] 走**逐对象授权**（授权形态同甲档），执行仍走通道 3，报告 `path=authorized` + 丢失清单逐条。

**理由**：批量授权的正当性来自「无损」，不是来自「已合并」；F-38 的实证是乙档把 3–32 件未跟踪写成「无损」后批量放行，丢失清单没人逐条看。

**备选**：乙档维持批量但要求逐条丢失清单（否决：批量动作与逐对象确认不可分离，正是 F-38 的失败模式）；把已合并脏载体整体划给 admit（否决：admit 只做本轮生命终点，存量无主对象归 discard）。

### D3 判据树第③支改写

**选择**：`reclaim-contract.md` §五 判据树第③支改为——「内容可由 git 还原？否 → **有不可还原内容**：不可 `force`；经逐对象授权（甲档式）后走通道 3，或保留」。原文「保留 + 记原因（先还原，不开 force）」保留其「不开 force」语义，补上「授权后可收」的出口，避免对象永久悬空。

**理由**：原第③支把「不可还原」等价成「永不处理」，与 safety §四「仅经授权的未合并对象可使用强制删除」的本意不符；补出口让「先还原 / 后授权」两条路径都可用。

### D4 演练判据归本 change，执行归准入后 discard

**选择**：本 change 在 `discard-standards.md` 增「通道分流演练」节，固定：对象选择（通道 1 / 2 / 3 各 ≥1，取自最近治理报告稳定小节）、逐条四态（`已回收` / `已不存在` / `不应删（附因）` / `失败`）、`path`（`clean` / `whitelist` / `authorized`）与 `proof`（`same-path-equal` / `blob-reachable` / `null`）、失败纪律（git 拒绝即该对象停）、证据落点（治理报告 `dev-notes/governance/<ts>/report.md`）。真实删除由准入后的 `and-feature-discard` 执行（对象逐条授权）。

**理由**：`safety-redlines.md` §一 与 §五 把废弃入口限定在 master worktree、已合并主回收归 admit；feature 侧持删除权会越权。9.2 的目标是「证明通道可执行」，其证据字段可由本 change 先固定，执行在正确入口完成。

**备选**：在本迭代内直接执行删除（否决：违反入口 / 归属红线，且不可逆）；只写「由 discard 执行」不固定判据（否决：等于把欠账换个地方挂，F-65 的病根）。

### D5 准入侧交接判据

**选择**：`integration-standards.md` 的回收义务补：已合并载体带不可还原件 → 记 `blocked-human` 并在 `## 已合并载体残留（无主）` 的「未收敛项」栏标注「不可还原（N 件）」，交 discard 逐对象；[禁止] 记「乙档无损」。

**理由**：交接点的口径必须与授权形态一致，否则 admit 仍会把脏载体当无损交出去（现状即如此）。

## Risks / Trade-offs

- [风险] 白名单被滥用（把人工产物目录塞进去）→ 缓解：白名单固定在本文件、不含 `temp/`，并有测试断言反例缺席；报告要求逐目录列明依据。
- [风险] 乙档收紧让存量处理「看起来更慢」→ 接受：20 棵本就需要逐对象授权；批量只是假快。
- [风险] 演练判据定了但执行继续悬空 → 缓解：F-65 承接行要求准入轮登记执行触发点（下一轮 discard 必跑），且演练判据含四态闭合检查。
- [风险] 标准文本改动触发既有 `check_contracts` / `check_norms` 断言 → 缓解：同组内同步更新断言，禁止只改正文。
- [风险] D2 收紧与 `discard-standards.md` §四「禁止触碰已合并对象」字面张力 → 缓解：§四 的约束对象是「逐对象废弃（甲档）」，乙档是唯一合法批量出口；本 change 在 §三 / §五 显式写「乙档·不可还原 → 逐对象授权 + 通道 3」，不改 §四 红线本体。

## Migration Plan

1. 先改测试断言（红），再改标准文本（绿）；标准改动只在本组内闭环。
2. 逐条跑 `check_contracts.py` / `check_norms.py` / `check_skill_contracts.py` / `test_closeout_standards.py` / `test_governance_report_template.py`。
3. `local_copy_sync.py` 同步镜像 + `check_skill_copy_sync.py`。
4. 回滚：纯文本 + 测试改动，`git revert` 即回退；无数据 / 无集群副作用。

## 执行记录（只读复核，2026-11-16）

对 `dev-notes/governance/20261116-211500/report.md` 所列测试机（`machines/active`）23 棵工作树做了一次**只读**复核（`git status --porcelain --ignored=matching -uall`，未删除任何对象）：

| 项 | 数 |
|---|---|
| 工作树 | 23 |
| 命中判据① 例外的忽略件（工具生成物） | 84 |
| 未跟踪件 | 371 |
| **仍不可还原（不满足例外，需通道 3 逐对象授权）** | **537** |

样例（非缓存、不可还原）：`dev-notes/test-reports/<iter>/latest/checks/shell-syntax.json`、`runs/.../junit.xml` / `rc.txt` / `summary.json`。

**结论**：判据① 例外只消掉缓存面（84 件），**不改变这批对象的核心结论**——剩余 537 件是运行期证据副本，乙档「无损批量」前提仍不成立，[必须] 逐对象授权 + 通道 3。这同时反证了「加缓存例外即可批量清树」的读法，与 §D2 一致。

## Open Questions

- 白名单是否需要按目标项目技术栈扩展（如 Go 的 `vendor/`、Java 的 `target/`）——本 change 只收通用四条；若需扩展，走项目声明或后续 change，不在本 change 猜。
