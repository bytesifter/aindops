# Design

## Context

机制位置已核实（`skills/_shared/scripts/ledger/ledger.py`）：台账事实 = append-only JSONL 事件流（`dev-notes/ledger/events/`），两本 md 为 `render` 只读投影；`replay_ledger` 的 close / reject 分支（:1989-1996）把开放行 `seen.pop` 后，索引行 cells 全部由关闭事件 payload 经 `_closed_cell`（:1031-1044）重建——依据列只取 payload 键，开放行里已记录的台账交叉引用在压缩时丢失。`validate_event`（:1563）对 close / reject 无依据在场校验；update 分支（:1594-1596）变更列闭集不含依据键，且 replay 对已关闭行的 update 走「未登记即 update，事件被忽略」finding（:1997-1998）。

存量事实（F-206 缺陷本体）：事件流中 D-06 / D-20 均为迁移期存量索引行——`events-2026-11.jsonl:143` 仅 reject、`:147` 仅 close，两行无 register 事件（迁移形态 `ledger.py:2083-2102`：索引行只转索引列，历史开放行文本不入流）；D-20 登记行原文所记「D-06 已拒绝……本轮改判」在现有事件流中已不存在，重放无法凭空恢复。现状投影矛盾见 `dev-notes/backlog.md:29`（D-06 已拒绝）与 `:33`（D-20 已交付）。审计面：C2（`norms/core/AGENTS-audit.md:104`，已验证 issues F-206）、C9（:107，blocked_by=F-206）。

已定案裁决（A 案）：三件一 change，不扩状态闭集——① 契约条款、② 引擎三处 + 测试、③ D-06 / D-20 存量注记经 master 侧收口执行。

## Goals / Non-Goals

**Goals**

- 反转链在台账内可追溯、可机械复核：双向注记格式进契约，投影重建保全。
- 未来 close / reject 压缩不再丢台账交叉引用（写侧显式「关联台账」键 + 读侧确定性追加）。
- 存量 D-06 / D-20 行注记落位且此后每次重放自动保全。

**Non-Goals**

- 不扩 EVENT_TYPES（:1454 闭集不动），不新增「改判」状态（状态闭集 `norms/core/ledger-contract.md:13` 不动，「改判」只作依据列注记语义）。
- 不改两本台账列 schema / checker 结构（投影对拍自动跟随）。
- 不在本 change 直改 `norms/core/AGENTS-audit.md`（C9 格状态复核归下轮 `aind-project-audit`）。
- 不动唯一写入口与单写者纪律（契约 :23-:24、:55 原样）。

## Decisions

**D1 三处机制与落位（ledger.py）**

- **(a) validate_event 空依据校验**：close / reject payload 经 `_closed_cell` 归一（兼容「依据」/「关闭依据」/各册列名精确键，:1036-1039）后依据值为空 → finding「close / reject payload 缺依据」。落位在 `validate_event`（:1563）schema 分支；`validate_event` 只在 append（与 doctor 面）调用，`replay_ledger`（:1927-2010，已核实无 validate_event 调用）不校验 → 存量事件流不受影响，不回溯红。
- **(b) close / reject 显式关联键**：close / reject payload 增可选键「关联台账」（逗号分隔，每项须合 `EVENT_ID_RE` 形态）；replay 构建 close / reject 索引行时，payload 带该键 → 依据列追加「；关联台账：<ids>」（顿号连接，原依据为空时省略分隔符）；无键不动作 → 存量投影零变化。**2026-12-13 lead 裁决修正（方向 A 收窄为显式键承载）**：原设计为「从开放行证据 / 去向列启发式抽 token 追加」，实施探针（events-2026-11/12.jsonl 全量复演）证伪——202 条带 register 的存量关闭行中 115 条证据 / 去向列含台账编号 token（证据列 95、去向列 64、双列 44），多为「查重：F-xx 同族」类叙述噪音；启发式合入 → 115 行存量索引行依据列变化 → render 输出变 → 两本 checker 投影对拍必红（`_render_mismatch` 逐行比对），而恢复对拍绿须重渲染投影，违 `norms/core/ledger-contract.md` :23（[禁止] feature 侧改台账）且涉改面从 proposal Impact 声明的两行扩大到约 115 行。显式键承载机械完备：写侧校验（validate_event 逐项 EVENT_ID_RE）、读侧确定性追加、无键零动作。
- **(c) 终态注记通道**：update 事件允许作用于已关闭行。三段落位：
  - `validate_event`（:1594-1596）：update 变更列判定扩为 `EVENT_CHANGE_KEYS ∪ {依据, 关闭依据}`（payload 用通用键，落位时经 `_closed_cell` 归一到各册实际列「依据（change / 理由）」/「关闭依据（change / commit）」）；
  - `append_event`：新增目标行状态校验（replay 目标册一次）——行开放 → 维持现规则（必须含 `EVENT_CHANGE_KEYS` 至少一列），注记键 [禁止] 用于开放行（防静默忽略漂移）；行已关闭（含存量索引行）→ payload 变更键 [必须] ⊆ {依据, 关闭依据}（+编号），越键报 finding；行不存在 → 维持现行为；
  - `replay_ledger`：close / reject 建行时登记 id → closed 行映射；update 分支对已关闭行改为「定位 closed 行 + 按列名前缀经 `_closed_cell` 写入对应单元格」，:1997-1998 的「未登记即 update」finding 不再命中已关闭行（grade / dispatch 维持拒）。

**D2 存量 D-06 / D-20 注记落位——两笔 update 事件（读侧通道）**

读侧保全 (b) 对存量两行不生效（无开放行可 pop，见 Context 事实），「重放后自动修复」的真实路径 = 终态注记通道 (c)：master 侧 `ledger.py append` 两笔 update 事件——D-06 依据列写「改判：D-20 + split-skills-single-mode（……）」（同一单元格保留原拒绝理由句，证伪句不删，改判注记置于句尾）；D-20 依据列写「改判来源：D-06（……）」（保留原 close 依据）。事件落流后每次重放 / 重渲染自动保全，checker 投影 ≡ render 对拍守卫。**对父任务叙述的机械事实修正**：「对存量 D-20 行重放即自动修复」须以注记事件在流为前提，重放本身无法从无开放行的存量索引行恢复历史引用——本设计以此为准（出处：`events-2026-11.jsonl:143` / `:147`）。

备选被拒：① 读侧交叉推导（解析「改判：<ID>」注记回填被指行依据列）——重放跨行隐式改写、双写幂等去重复杂、超出裁决「三处」机制面；② feature 分支直改投影 md——[禁止]（契约 :23-:24，checker 对拍必红）；③ 扩状态闭集加「已改判」态——波及 checker / query / dispatch-plan 全链，注记语义足以承载。

**D3 契约条款落点（ledger-contract.md §三）**

「决策反转可追溯」条款入 §三 生命周期（关闭 / 改判语义所在）：双向注记格式（拒绝行「改判：<编号> + <change>」、交付行「改判来源：<编号>」）+ close / update 压缩与投影重建 [必须] 保全 + 终态注记写入口仍为 `ledger.py append`（[禁止] 直改投影）。机制细则不复述（主题单一权威：引擎在 ledger.py，本文件只立语义），元数据 bump 2.4 → 2.5。

**D4 checker 硬断言不加（裁量）**

「索引行依据含反转引用」硬断言本期不加。记因：两 checker 内嵌投影对拍已机械守卫「投影 ≡ render」，注记保全由重放确定性保证；该谓词对无反转语义的正常关闭行（索引段多数行）过宽，必误报。若下轮审计 C9 复核仍需机械断言，再立台账项评估。

**D5 测试落位与形态**

`skills/_shared/tests/test_workitem_ledger.py` 增补三组用例（形态跟随该文件 :847-860 的 validate_event 用例与 `test_ledger_retype.py:34-40` 的事件流沙箱 `_seed(tmp_path)`）：① validate_event close / reject 依据空 → finding（append 层拒收）；② replay 显式关联键——close / reject payload 带「关联台账」键 → 重放后索引行依据列含「关联台账：」段，键内非法 id → validate finding，无键 → 依据列不变（存量索引行不动作）；③ update 作用于已关闭行——仅注记键通过且落投影、含状态 / 去向等开放行键 append 拒。

## Risks / Trade-offs

- [关联台账键被滥用为随意关联] → 写侧 validate_event 逐项 EVENT_ID_RE 校验，非法编号 append 即拒；replay 只做确定性追加，无键零动作（存量投影零变化，2026-12-13 lead 裁决修正后启发式抽取已移除，查询类引用不会被带走）。
- [update 已关闭行被滥用为改一句话 / 结果列] → append 状态校验键闭集 [必须] ⊆ {依据, 关闭依据}，replay 同闭集落位，越键在 append 即拒，不入流。
- [注记事件与 checker 对拍时序] → 注记经 append 落流（事件落盘即自动提交，契约 :55），render 后两 checker rc=0 才算收口（tasks 5.2 判据）。
- [依据列单元格拉长] → D 册依据列已有长文本先例（`dev-notes/backlog.md:29`）；注记句式固定短前缀，投影仍为单行表格单元格，checker 无列宽断言。
- [并发写] → 沿用 append 现有三防（schema 闭集 / 幂等键 / CAS，ledger.py:1449-1451），无新风险面。

## Migration Plan

零工作负载仓，无部署面。落地序：契约条款（tasks 1）→ 用例先行（2.1，先红）→ 引擎三处（2.2-2.4）→ 存量流对拍与守卫回归（3）→ 收口时 master 侧两笔 update 事件 + 注记对拍（5）。回滚：事件流 append-only，注记可经后续 update 覆写依据列纠正；引擎改动随 feature 分支常规准出 / 准入，无独立回滚动作。

## Open Questions

无（A 案已定案；checker 硬断言已裁量不加，见 D4）。
