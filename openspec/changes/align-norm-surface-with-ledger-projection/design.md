# Design

## Context

台账写链现状（实现侧已落地，change `ledger-write-chain`）：`ledger.py append` 是唯一写入口，`commit_event`（`skills/_shared/scripts/ledger/ledger.py:714`）先 `render_to_files` 重渲染两本投影，再把事件文件 + 两本 md 一次 add + commit（committer = ledger CLI）；`validate_event` 强制 dispatch payload 必含「编号」键。台账文件头 `doc_header`（`ledger.py:777-784`）已完整声明只读投影与单写者口径。规范面 `AGENTS-docs.md` §1.8（:142）仍写「committer = skill」，与实现漂移；`agents-defaults.yaml` `layout.dev_notes`（:128 起）树图缺 `ledger/` 与 `raw/` 物理节点。

依据：proposal.md Why；判据 `norms/AGENTS-skill.md` §四（norms 正文 [禁止] 复述进 skill 产物）、根 `AGENTS.md` §六.3 / §六.7（模态闭集 / 主题单一权威）。

## Goals / Non-Goals

- Goals：§1.8 与实现口径一致（投影 + committer = ledger CLI）；layout 树图补齐两个既有物理节点；`governance-standards.md` 瘦身红线段降为 §八 指针；模态闭集恢复三档。
- Non-Goals：不改 `ledger.py` 实现（写链已由 `ledger-write-chain` 收口）；不动 §1.8 的「台账四 skill」枚举（归 `converge-ledger-close-owner-wording` 裁决，本 change 同行不触碰枚举语义点）；不改治理报告小节结构；不动 raw 外置机制本身（只补图）。

## Decisions

1. **§1.8 回写措辞以实现面为唯一对齐源**：committer / 投影 / 单写者表述照抄 `ledger.py` `doc_header`（:777-784）与 `ledger-standards.md` §九-§十 的既有口径，不在规范里发明第三种说法。替代方案（重新起草更抽象的规范表述）否决——两处权威并存正是本轮要消的漂移，对齐源唯一化优先。
2. **F-135 降指针取「删复述句 + 留一行指针 + 保执行面」**：`governance-standards.md:68` 删除与 §八 逐句对应的三句红线复述，替换为指针（`norms/AGENTS-deploy.md` §八 + 锚），该节保留治理轮执行面（测量器调用步骤 / 报告小节约定）——执行面是 skill 私有产物规则，归属正确（根 `AGENTS.md` §六.8 Q1）。替代方案（把红线全文迁进 §八）否决——权威已在彼处，迁移只会再造一份正文。
3. **F-136 取 `[推荐]`**：`AGENTS-priority.md:61` 原句语义是「建议做法」（D2 取数直接引用 `lineage.count`），非强制亦非禁止，三档中 `[推荐]` 强度对齐；改写句子去模态的方案否决——丢失强度信息，读者判读变差。
4. **layout 补图最小增量**：`ledger/` 与 `raw/` 各一节点 + 一行注释（事件流分片按月 JSONL；raw 为外置原件 + `manifest` 指针面，权威见 `AGENTS-docs.md` §1.8 与 raw-evidence-contract）。不改树图结构（顶层只允许动作类目录的规则不动——两节点是常驻面，与 `issues.md` / `backlog.md` 同类）。

## Risks / Trade-offs

- [§1.8 与 ledger-standards / doc_header 三处口径仍可能未来漂移] → 回写句末保留判据指针（`ledger-standards.md` §九-§十），单一权威在标准文件，规范侧只留位置规则 + 指针。
- [F-114 与本 change 改同一行（§1.8 :142）] → 本 change 的改动范围限定为 committer / 投影语义点，枚举段不动；两 change 在同树内先后实施，admit 合并时同文件顺序提交无冲突面。
- [`[推荐]` 替换后语义判读分歧] → 改后复跑 `check_norms.py`，并在证据列留 diff 锚；语义强度变化在 F-136 关闭行记因。

## Migration Plan

顺序：§1.8 回写 → layout 补图 → governance-standards 降指针 → 模态替换 → 全量守卫复跑（`check_norms.py .`、`ledger.py precommit` 双绿）。回滚 = git revert 单提交粒度（每步独立提交）。

## Open Questions

（无——三个落点的改法均由台账行证据与判据锚定，无待决裁决。）
