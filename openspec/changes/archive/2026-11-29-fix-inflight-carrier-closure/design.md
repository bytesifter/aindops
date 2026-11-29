# Design

## Context

- **两套在途派生，同一口径**：事件源入口 `derive_in_flight_from_events`（`skills/_shared/scripts/ledger/ledger.py:340-409`）与 md 兜底入口 `derive_in_flight`（`:307-337`）都把「承接的 worktree 目录是否存在」当唯一载体证据，不在只记 anomaly，**不改状态、不影响候选**。动机见 `proposal.md`「Why」。
- **候选过滤在别处**：`plan_dispatch`（`:412-441`）先按状态过滤（`待修` / `待立项`）再排除 `in_flight`，与载体是否存在无关（`:431-438`）。
- **legacy 是常量级豁免**：`parse_carrier` 见到 `承接: 历史…` 立即 `legacy=True` 且不产 problems（`:289-291`）；`parallel_snapshot` 再跳过一次（`:550-551`）。
- **重派不需要中间态**：事件重放里 `dispatch` 事件直接覆盖 `change` / `carrier` / `status`（`:367-370`），所以对 `stale` 行重派只需一条 `dispatch` 事件，无需先「重置回池」再派。
- **归档可作出口证据**：`openspec/changes/archive/` 以 `<日期>-<change>` 目录形态留存（例：`2026-11-13-closeout-chain-gaps`）。
- 现场事实（2026-11-29 实测）：7 行无载体（5 `stale` / 2 `legacy`），其中 3 条 P1；`in_flight` 11 → 死链占 7。

## Goals / Non-Goals

**Goals**：
- 死链不再永久占用取数名额，判据可解释（每条在途行都能答「为什么在途 / 为什么可重派」）。
- 三类证据（树 / 分支 / change 归档）各归其用：树与分支判**在途**，归档只判**出口**。
- legacy 承接只减不增。

**Non-Goals**：
- [禁止] 自动改台账（单写者 + 人门）；引擎只出 `carrier_state` 与 `recommendation`。
- 不重建、不回收任何工作树或分支（那是 `and-env-tidy` / `and-feature-qualify` 的面）。
- 不动排序、权重与分带数值（`./norms/agents-defaults.yaml` `priority` 段）。
- 不扩到 M / T 册的在途语义（本 change 只覆盖 F / D 册）。

## Decisions

### D1 四分态判定顺序：legacy → live → dangling → stale

判定原料两件：worktree 目录（`<master>/.agents/worktrees/<feat_dir>` 是否 `is_dir()`）与分支（`refs/heads/feature/<feat_dir>` 是否存在）。顺序上先判 legacy（不探载体），再判 live（树在即活），再判 dangling（树不在但分支在），最后 stale（两件都不在）。

- 理由：树在 ⇒ 有人在用；树不在但分支在 ⇒ 工作可能仍在、随时可重树（判死会诱发双派）。
- 备选「只看 worktree」（否决）：会误判「树误删、分支仍在」的行，产生双派。
- 备选「看 change 是否归档」（否决）：归档是收口结果，既不证明载体也不再证明工作状态；归档只配作 D3 的出口证据。

### D2 `in_flight` = `live` ∪ `dangling`；`stale` 入候选且必须带标记

`plan_dispatch` 的过滤条件改为：候选 = 状态可派发（`待修` / `待立项`）∪（`in_flight` ∩ `stale`）。`stale` 行在候选里带 `carrier_state: "stale"`、保留原 `status` 显示、`reason` 写「承接失效（载体已回收）→ 可重派」。

- 理由：状态列仍如实显示「已派发(old)」，标记与理由把判断材料交人，[禁止] 静默混入普通候选（会让人误以为该工作未交付）。
- 备选「先物理重置再取数」（否决）：多一步 master 侧写动作且产生中间态，事件重放本就支持 `dispatch` 覆盖（Context 第 4 条）。

### D3 出口分流 = `recommendation`，只出建议不写台账

`dispatch-plan` 新增 `stale_in_flight` 段，逐条给 `{id, change, archived, recommendation}`：承接 change 在 `openspec/changes/archive/` → `close`（依据 = 归档目录 + merge commit）；不在 → `redispatch`。归档存在性按目录名**后缀**匹配 `<日期>-<change>`，[禁止] 只按日期前缀判。

- 理由：台账写动作归 master 侧单写者与人门（`./skills/_shared/references/safety-redlines.md` §一 / §五）；引擎越权改状态会破坏「事件历史即履历」。
- 备选「引擎自动 close/redispatch」（否决）：`close` 需关闭依据（change / commit / 报告），属语义判断，不是 `is_dir()` 能替代的。

### D4 legacy：清单化 + 写入口拒收回新增

`dispatch-plan` 新增 `legacy_in_flight` 段（逐条带原去向文本）；`validate_event` 扩一条：`dispatch` 事件的 `payload.去向` 以 `承接: 历史` 开头 → `invalid`（写入口拒绝）。存量按 D3 同款证据分流（F-08 / F-09 的 `closeout-chain-gaps` 已归档 → `close`）。

- 理由：`承接: 历史…` 是没有时间维度的永久豁免，只对迁移前存量成立；新增会让死链再次静默（当前 7 条里 2 条就是这么来的）。
- 备选「彻底删掉 legacy 分支」（否决）：会拒掉迁移前的历史事件重放语义（`parse_carrier` 仍须能读旧事件）。

### D5 `parallel` 批批次集合 = `live` ∪ `dangling`

批批次构成排除 `stale` / `legacy`；`dangling` 批次带 `tree_missing: true`，其余结构不变；`suggestion` 语义不变（`undeclared` 仍只提示、不阻断）。

- 理由：`dangling` 的工作可能随时恢复，冲突面按「仍含该批」保守计；`stale` / `legacy` 已无工作可冲突，计入只会污染路径集。
- 备选「维持现状跳过树缺失批次」（否决）：正是它让在途侧路径集为空、2026-11-29 批判 `undeclared`。

### D6 单一实现：`_classify_carrier`，解析与探测职责分层

`parse_carrier` 保持「结构解析」（三段 / 占位值 / branch 前缀形态），新增 `_classify_carrier(master_root, info)` 只做「载体探测 + 状态分类」；两个在途派生入口都调它，[禁止] 各自再写一段 `is_dir()` 判断。

- 理由：现状两处同款判断已经在漂（一处 `is_dir()` 记 anomaly，另一处 skip），这份 change 的价值之一就是收回单点。
- 实现约束：分支全集用**一次** `git for-each-ref --format=%(refname:short) refs/heads/feature/` 拉取后逐条比对，[禁止] 对每条行开一次 `git` 子进程。

## Risks / Trade-offs

- [Risk] `dangling` 长期悬挂（分支残留在、工作已废）会持续算在途，拖延取数 → 缓解：anomaly 文案固定给两条出口（「重建树」/「回收分支」，后者归 `and-feature-discard` 乙档），治理轮按 anomaly 处置。
- [Risk] 归档存在性用目录后缀匹配，change 名与目录前缀耦合（`2026-11-13-closeout-chain-gaps`）→ 缓解：匹配规则写死「`<任意日期>-<change>` 且目录存在」，并把命中的目录路径写进 `recommendation` 供人复核。
- [Risk] `stale` 行进候选后可能被重派一个「实际已交付但 change 未归档」的对象 → 缓解：候选强制 `carrier_state` + 原状态 + 理由三件；人在门可改判为 `close`，且关闭需给依据。
- [Trade-off] `in_flight` 收窄为 `live` ∪ `dangling` 后，`stale` 不再阻止重派——若人误判「还在做」而实际载体只是暂时移走，会双派 → 缓解：`stale` 判定要求**树与分支都不在**，只移走树（分支在）仍判 `dangling` 保持在途。

## Migration Plan

1. **用例先行**：临时仓构造「树在/树无分支在/两者皆无/legacy」四种现场，对 `dispatch-plan` 断言四态、候选标记、`stale_in_flight`、`legacy_in_flight`、`parallel` 过滤；
2. **实现**：`_classify_carrier` → 两入口接入 → `plan_dispatch` 过滤 → `parallel_snapshot` 过滤 → `validate_event` 拒新增 legacy；
3. **标准面**：`./skills/and-workitem-register/references/ledger-standards.md` §八.1（四态与候选口径）、§十（legacy 拒收）；`./skills/and-workitem-dispatch/SKILL.md` 取数义务补「先看 `carrier_state`、`stale` 行按 `recommendation` 处置」；
4. **存量处置（master 侧，不在本 change 内执行）**：本 change 产出 7 行处置清单（5 `redispatch` / 2 `close`），交 master 侧 `and-workitem-dispatch`（重派）或 `and-workitem-close`（关闭）执行；[禁止] 在 feature 侧写台账；
5. **回滚**：读面 + 写面新增校验，回滚 = revert 实现提交；本 change 不写台账，故无台账回改。
