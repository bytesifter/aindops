# 迭代技术方案：converge-session-lifecycle

- 分支：feature/converge-session-lifecycle
- 批次：2026.12.05

## 背景与约束

- 本迭代承载 6 个 change（批 B / 322 分）；截至 2026-12-06 **全部已立并 apply**（各 change tasks 全 done）。三件套首轮覆盖 `model-child-session-lifecycle` 的需求与决策，其余 5 个 change 的需求 / 决策按增量增补（工件见各自 `openspec/changes/<change>/`）。
- 改动面（`git diff master...HEAD`）：28 文件 / +954 −90；面分布 = `skills/` 10、`.dsh/skills/` 10、`norms/` 4（3 核心契约 + 1 流程层标准）、`openspec/` 4。语义 = 契约 / 守卫 / 模板 / skill 义务，**零运行时行为变更**。
- 数据面现状：全仓 39 个 `lifecycle.json` / 728 个对象行；含聚合分隔符的行仅 2 条（`report` 与 `job`，非 host 对象）；**无一处 `parent_object_id`**（父锚从未落盘）。历史实例是冻结快照。
- 权威落点：契约权威在 `norms/core/*.md`；`skills/_shared/references/` 同名文件是 `sync_core_snapshot.py` 生成的快照（头行带源哈希、`check_core_snapshot.py` 双相对拍，[禁止] 手改）。
- 基线红 2 条（非本轮引入）：① `check_lifecycle_object_list` 存量 1 条——历史 `k8s-ns` 行 `last_action=recycle`（入口动词非 B 动作）；② `check_report_schema --type governance` 对模板 8 条（F-177，模板本身非实例）。本轮验收口径 = **0 新增**。
- 硬约束：历史实例冻结不回写；子会话宿主通道仍 `N/A`（补齐归 F-138）；不改 `dsh_sessions.py` / `worktree_inventory.py`（避免与同批 A 批同文件竞争）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|---|---|---|---|
| D1 | 新增 `object_type = child-session`，不给 `session` 加父字段 | A 表一行承载一组不可拆语义（`produced_by` / `close_disposition` / `identity_kind` 均分叉）；父行动作集是 `archive-session` / `delete-session`，子行只能 `cascade` | `session` 行放宽并加父字段：同一类型两种关闭语义，违反「一 object_type 一规则」 |
| D2 | 新增动作 `cascade`，不把 `archive-session` 的 skip_policy 改成「子会话恒 not_applicable」 | 子会话只能随父发生；若复用 `required` 的 `archive-session`，实际必失败（实证 12/12 not-found）、每行只能记 `failed`；`cascade` 把「随父级联」写成动作，失败态收敛为 `blocked-host` | 复用 `archive-session`：C 行动作集缺一个合法取值，checker 必拒 |
| D3 | C 表加 `parent_object_id` 与实例级 `scope`，把「一行一对象」升为不变量；严格面只对 host 对象 | 父锚是级联可判定与 §4.3 blocked 逐对象推进的前提；严格面窄化避免历史 `report` / `job` 聚合行被误伤 | 全类型禁聚合：为兼容历史被迫开白名单，规则强度反而降 |
| D4 | 治理轮 C 落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`（`scope=governance`），报告为只读投影 | 治理轮无迭代归属；塞进某迭代目录会污染该迭代的冻结 C（§4.3 明禁回改）；报告与机器读面单源才可逐轮推进 | 沿用报告内 C 表：每轮重推、无持久面，正是 F-151 的实证缺口 |
| D5 | 历史实例冻结，不回写 | 冻结快照不可回改；只前向生效，实测历史 host 对象无聚合行 | 回写历史：篡改证据，且违反 §4.3 |
| D6 | 边界表 `child-session` 由「预留」升「对象」，同步摘 `RESERVED` 白名单 | 对象与机械执行归属必须同步；闭集严格后「预留态」不再有语义 | 保留白名单：预留与对象两种读法并存，守卫失效 |
| D7 | 不变引擎，父锚取 `sessions[].parent_id` | 数据面已供父锚与 `archived` 继承，改引擎会与同批 `fix-worktree-session-attribution` 同文件竞争 | 改 `dsh_sessions.py`：同批文件竞争且收益为零 |
| D8 | 契约改动落 `norms/core/` 权威并重生成快照（实施纠正） | 直接改 `skills/_shared/references/` 会被判「快照被手改」且被 `aind update` 覆盖；提案初稿误把快照当正文 | 直接改快照：checker 红 + 分发面覆盖，改动不可持久 |
| D9 | 级联 DAG 边取 `archive-session --> cascade`、`delete-session --> cascade`（非 `handoff --> cascade`） | `handoff` 只出待归档清单，归档 / 删除动作才触发子级联；凭 `handoff` 直连会把因果画错 | 提案初稿的 `handoff --> cascade`：语义错位，级联可能先于归档发生 |
| D10 | stash 身份带机器前缀（`<machine>:stash@{<n>}`）、新增动作 `drop-stash` 不复用 `delete` | 双源（本地树 ∪ 目标机 bare 仓）是既有数据面事实；`stash@{0}` 两侧撞名，机器前缀是唯一性来源；`drop` 是 git 原语，证据需丢件清单 + 回执 | 只用 `ref`：跨机器撞名；复用 `delete`：动作集丢执行面，载体 / 残留二分被污染 |
| D11 | 新建 `aind-feature-abandon`（不扩 discard 模式）+ 新 phase `abandon`；**不新增** C 持久态 | discard 是候选驱动（候选 [必须] 来自报告），abandon 是意图驱动；phase owner 需有落点；「已废弃」由报告 + 台账关闭承载，C 不承载意图 | 扩 discard 增模式：候选门禁冲突；新增 `state=abandoned`：与 §4.3 冻结规则打架且需三段推进 |
| D12 | 子会话随父级联（[禁止] 单独 `archive_session`）+ 孤儿子行父行缺席仅 `blocked-host` 合法 | 实证 13/13 not-found；`archived` 随父继承已由数据面供；父行缺席例外保住父锚可判定性 | 无条件允许父行缺席：级联条件不可复核；补空壳父行：伪造对象事实 |
| D13 | 触发面 = 宿主定时任务 + 会话面增量轮（`inventory_scope=sessions`）；`idle_days` 天数阈值不变 | 宿主 `scheduled_trigger` 槽位已建模；全量 tidy 成本高不适合 6h 频次；过线即收会让临界会话被误归档 | 插件内建：宿主侧不可交付；全量轮：成本高且与别的会话扫描争用 |
| D14 | localenv 唯一键 `skills.aind-localenv` + 退役告警六值闭集 + 测试读 `.dsh` 并 fail-closed | `deny_list` 是 clean / migrate 共用地板，分节必漂移；静默跳过使门禁形同虚设（F-103 实证） | 实现兼容三种旧键：制造多源；保留静默跳过：等于没测 |

## 关键取舍

- 「一行一对象」从 §4.1 一句话升为 §六 不变量，代价 = 聚合行从此非法；历史 2 条 `report` / `job` 聚合依靠「严格面只对 host 对象」豁免，非 host 聚合仍可过（未来另议）。
- 守卫收窄到 host 对象的代价：子会话以外的重复 / 聚合身份不校；换来的是历史零新增红、不被迫开白名单。
- 报告与 C 表单源，代价 = 治理轮多写一个 JSON 文件（空对象也落盘）；收益 = 逐轮可推进、可机械复核。
- 子会话三型细分、`idle_days` 口径、`cascade` 在 discard 阶段的授权形态**本轮不做**（归 F-138），代价 = 通道补齐前子会话终态多为 `blocked-host`（属预期）。
- 权威 / 快照纠正的代价：与同批 A 批在 `inventory-contract.md` / `governance-report.md` 上**真实重叠**（派发时判「零重叠」）；快照头行哈希随权威内容变化，合并后 [必须] 重跑 `sync_core_snapshot.py` 并 rebase。
- 三件套首轮只覆盖 F-151 的需求与决策；其余 5 个 change 已按增量补入 R-8~R-12 / D10~D14（覆盖优先于「首轮不补」的省事口径——否则 admit 的链覆盖复判会记缺口）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `aind update` 的下游项目 | 核心契约与流程层标准随分发刷新（A 表新增对象、B 表新增动作、C 表新增字段与 `scope`、治理轮 C 落盘义务）；旧 `lifecycle.json` 仍合法，但 host 对象上的聚合行会被新版 checker 判红 | 否 | 无 |

**最后更新**：2026-12-06
**版本**：0.1
