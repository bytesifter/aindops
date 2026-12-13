# Tasks

## 1. 核心契约：暂落点条款（norm-ownership-contract.md）

- [x] 1.1 `norms/core/norm-ownership-contract.md` §三「偏离与冲突」:35 条款后新增暂落点条款（案 A）：项目未建 `norms/project/` 时，新增项目级约定暂落点 = 项目根 `AGENTS.md`「项目约定」标注段或项目规划文档，[必须] 带「待迁入 `norms/project/`」标注，已建目录后 [必须] 迁入；引用一律相对路径 + `§x.y` 锚；验证：check_norms rc=0
- [x] 1.2 同文件 §四基址树 :44 行增补「有标注暂落点时按『待迁入（暂落 <位置>）』记账，不再静默未声明」+ :48 条款后增补边界 bullet（显式标注段 = 根 AGENTS.md §2.2 :63 已有席位内容、路由表位格不扩、建目录后迁移并撤标注）；验证：check_norms rc=0 且两处增补与 design D2 逐字对齐（引号风格从 design 文本的『』统一为文件内既有「」，「:63」行号引用按 §六.4 换为 `./AGENTS.md` §2.2 锚 + 行指称，语义逐字一致）
- [x] 1.3 同文件元数据 bump（版本 3.1 → 3.2，最后更新改实施日）+ 跑 `skills/_shared/sync_core_snapshot.py` 再生成快照（[禁止] 手改快照）；验证：check_core_snapshot rc=0——**元数据 bump 已完成（3.2 / 2026-12-13）；快照同步交 lead 统一执行（apply 会话 [禁止] 跑 sync_core_snapshot.py），未跑，本条保持未勾**。**lead 收口补记（2026-12-13）：sync_core_snapshot.py 已跑（权威 19 件更新 2 件：ledger-contract / norm-ownership-contract），check_core_snapshot rc=0；.dsh 镜像两份快照同步，check_skill_copy_sync rc=0，补勾。**

## 2. 根 AGENTS.md 加载条件同步

- [x] 2.1 根 `AGENTS.md` §2.2 :62 项目层加载条件单元格增补「有标注暂落点时按『待迁入』加载」，与 1.2 记账口径逐字对齐（§六.7 权威间不得强度不一）；验证：check_norms rc=0 + 与 norm-ownership-contract §四口径人工比对一致（术语「待迁入」与「（暂落 <位置>）」记账形态逐字一致；引号按文件内既有「」风格落）
- [x] 2.2 根 `AGENTS.md` 元数据 bump（版本 4.19 → 4.20，最后更新改实施日）；验证：check_norms rc=0（元数据格通过）——**记因：并行 change pin-doc-footer-semantics 已把页脚 bump 至 4.20（本任务起草时的目标值），按硬约束顺延为 4.20 → 4.21；「最后更新」维持 2026-12-13（本日内容行变更，新判据口径下日期不变）**

## 3. 归属维度判定面降级（aind-project-audit 规范面 N1）

- [x] 3.1 `skills/aind-project-audit/references/norm-face.md` N1 增补检查项：项目未建 `norms/project/` 且内容带「待迁入 `norms/project/`」显式标注（标注段 / 标注行）→ 记提示「待迁入（暂落 <位置>）」，[禁止] 判错层 / 不合规；无标注外落、已建目录仍滞留暂落态 → 照判不合规；依据行补引 `norm-ownership-contract.md` §三暂落点条款，头行「判定口径不变」保留（语义冲突时仅微调头行措辞并在本行记因）；验证：check_docs rc=0
- [x] 3.2 同文件元数据 bump（版本 1.0 → 1.1，最后更新改实施日）；验证：check_docs rc=0
- [x] 3.3 归属维度样例验证：构造暂落点标注形态样例与无标注反例（样例落本轮迭代 `test-reports/`，样例本体不入规范面），跑一轮 `aind-project-audit` 规范面 N1（原 `aind-norm-audit` 归属维度）——样例出提示「待迁入（暂落 …）」且无错层 finding，反例照判不合规；验证：两判定行在报告中可指认（样例 `declare-project-tier-fallback-n1-sample.md` + 判定报告 `declare-project-tier-fallback-n1-verdict.md`，判定行 A / B 均可指认）

## 4. 集成回归与对账

- [x] 4.1 全套守卫回归：check_norms / check_norm_map / check_core_snapshot / check_docs / check_skill_contracts / check_skill_copy_sync 全 rc=0；验证：逐条贴输出——**check_norms rc=0 / check_norm_map rc=0 / check_docs rc=0 / check_skill_contracts rc=0 / check_skill_copy_sync rc=0 均已达成；check_core_snapshot rc=1 属预期红（norm-ownership-contract.md 快照过期 = 本 change 改权威待 sync + ledger-contract.md 快照过期 = 并行 change 遗留，与本 change 无关）；lead 统一跑 sync_core_snapshot.py 后复跑确认全绿，本条保持未勾**。**lead 收口终跑（2026-12-13）：check_core_snapshot rc=0（快照 19 件）+ check_skill_copy_sync rc=0，六守卫全绿，补勾。**
- [x] 4.2 文档影响分析：`docs/reference/norm-map.md` 归属 / 基址主题行核对（预期零命中——无新增权威文件；若命中补指针不复制正文）；验证：check_norm_map rc=0 + 核对结论记录本行——**核对结论：零命中。本 change 未新增 / 删除权威文件；norm-map.md :68 norm-ownership-contract.md 行「归属 / 基址 / 分发契约 | core | CLI；全部 skill」主题定位不变（暂落点条款属归属域内细则）；check_norm_map rc=0（成员 50 件；地图 50 行）三方对拍一致**
- [x] 4.3 `norms/team/AGENTS-article.md` §2.2 :71 README 兜底与新暂落条款兼容性核对（预期不改文；若实施中发现需收编为指针形态，另行登记 change 不在本批扩面）；验证：核对结论记录本行——**核对结论：兼容，不改文。①场景不重叠：:71 管存量不合规文件的豁免清单落点（项目未建 norms/project/ 时落 articles/README.md），新条款管新增项目级约定的暂落点（根 AGENTS.md「项目约定」标注段 / 项目规划文档）；②:71 兜底自带「注明依据本节」显式标注要求，与新条款「显式标注、不静默」精神一致；③两通道落点分歧（豁免清单按 :71 落 README 而非通用暂落点）属领域细则特例，是否收编为指针形态留后续 change，不在本批扩面（与 design Non-Goals 一致）**

## Workflow follow-up

- 归档走 `aind-feature-qualify` → `aind-feature-admit` 主链。
- F-209 关闭注记交 admit 台账复核（本 change 承载修复，去向列注记）。
- 附带收益实施不在本 change：myllm-example 在暂落点落「`aNN-` 文件名存量豁免清单」与 F-207 项目记法变体声明，仓外另行执行。
- 下轮 `aind-project-audit` 复审清单：N1 降级生效抽查（暂落点样例）。
