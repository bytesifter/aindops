# Design

## Context

探索已收敛三类工作项的分层模型：立项材料（一次性顶层规划）/ 需求（影响项目方向或能力版图，需要立项）/ 问题（现状不对的缺陷与债务）。现状是需求无处常驻（见 proposal.md Why），问题台账 `dev-notes/issues.md` 的单文件两段式（开放表 + 已关闭索引）与最小 checker（`skills/_shared/tests/check_issue_ledger.py`）是可直接复用的结构先例。约束：本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9）；规范语言与产物一律简体中文；规范准入三问（`AGENTS.md` §六.8）决定规则正文落点。

## Goals / Non-Goals

**Goals:**

- 需求获得常驻落点：提出 → 定级 → 立项 → 交付 / 拒绝的全生命周期在一处可查。
- 立项材料归位：roadmap 改名 charter，运营期条目（§七）迁出，此后修订方向不再牵动立项文档版本。
- `AGENTS-priority.md` 一套判据覆盖需求（台账 `D-xx` + 迭代 `R-x`）与问题（`F-xx`）两类对象。
- 与 issues.md 同强度的机械防漂移（checker + 头部指针 + 闭集）。

**Non-Goals:**

- 任务台账（判据已记录：是否需要修改立项材料是任务与需求的分界；将来单独立项）。
- 需求生产者 skill、立项评审流程（roadmap §七 迁出的 5 条中「需求环节生产者」本身作为 `D` 行进池，另行立项）。
- issues.md 的任何结构改动（仅改其头部一处指针的文件名）。
- 归档 change、历史治理报告中的 `roadmap` 引用（历史快照不回改，先例见 add-andops-roadmap-and-architecture-overview D7）。

## Decisions

### D1 需求台账落点 = `dev-notes/backlog.md`

| 备选 | 判定 |
|------|------|
| `dev-notes/backlog.md`（选） | 常驻台账属工作台层，与 issues.md 并列；「常驻台账页」例外条款从唯一扩为两处，改动最小 |
| `dev-notes/requirements.md` | 与迭代三件套 `requirements.md` 同名，必混，弃 |
| `docs/` 下 | docs/ 是顶层规划参照系，常驻台账是运营期过程状态，语义不符，弃 |
| `openspec/changes/` | 变更工作台只承载单次变更，无常驻语义，弃 |

文件定位与列语义、状态闭集、生命周期写在文件自身头部（单一权威，同 issues.md 模式）；`AGENTS-docs.md` §1.8 只加位置与类型规则，不复述 schema。

### D2 编号 = `D-xx`（Demand）

三套编号各管一层：`D-xx` 需求池（全局稳定、不复用、不重排）/ `R-x` 迭代内细化（每迭代重起，门禁判据不动）/ `F-xx` 问题台账。备选 `REQ-xx` 冗长；复用 `R-xx` 全局化会与三件套齐备判据（`AGENTS-docs.md` §1.8「requirements [必须] 带 R-<n>」）和既有门禁撞语义，弃。登记前查重纪律与 issues.md 同款（同方向合并，不重复立行）。

### D3 状态闭集 = 五态，两段式承载

开放表四态：`待立项`（初始态，登记即进池）/ `已立项(<change>)` / `暂缓(<复议触发点>)` / `已拒绝(<理由>)`；终态移入「已交付 / 已拒绝（索引）」段，`已交付` 行记录关闭依据（change / 迭代目录）。比问题台账多「已拒绝」：需求可被否决，且 A+B 履历模型下拒绝也是履历（探索确认）。`暂缓` 必须写可判定复议触发点（复刻 issues.md 纪律）。

### D4 单写者 = 位置约束（仅 master worktree 可写）

issues.md 单写者是「master 侧三个 skill」，因为其登记时机就是收口时刻；需求登记时机是随时的（会话中提出、审计发现、方向演进），没有常态化执行者。故写者规则写成位置约束：[禁止] 在 feature worktree 修改 `backlog.md`（防并发写冲突，与台账文件驻 master 的先例同构）；会话在 feature 侧产生的需求先记入该迭代验证报告的「实施发现 + 待登记清单」或会话记录，由 master 侧动作统一登记。

### D5 roadmap → `docs/charter.md`

「charter（立项书 / 项目章程）」是立项材料的行业标准词；备选 `founding.md` / `prospectus.md` 语义偏且不如 charter 直白。改名用 `git mv` 保历史；**同一提交内**完成改名 + 全部活跃引用面改指（避免悬挂引用中间态）；charter 版本递增、`最后更新` 刷新。§七 删清单改指针（复刻 §7.1 先例）；§六「半建 / 未建」两节的能力现状表述保留——能力现状属立项材料的「现在走到哪」，不属于运营期条目。

### D6 `AGENTS-priority.md` 扩展方式 = 加适用对象 + 语义注记，判据结构不动

五维对三类对象语义可统一解释（D1「不做会怎样」、D2 频率、D3 风险、D4 解锁、D5 成本），跨台账分数不可比原则已在 §十（「分数只在同一台账内比较」），无需为需求单设维度集。改动面：§一 适用对象加 `D-xx`（`dev-notes/backlog.md`）；§六 档位语义由两种扩为三种（问题 P0 = 阻断无在途该开工 / 台账需求 P0 = 下次立项优先 / 迭代需求 P0 = 本次必达）；§九 加载入口表加 backlog.md 头部指针一行；§七 记法补需求台账行的落点（台账行内记法与迭代需求表一致）。

### D7 checker 独立脚本 + 配套测试

`skills/_shared/tests/check_demand_backlog.py` + `test_check_demand_backlog.py`（先例 `check_issue_ledger.py`，纯标准库、缺省路径 `dev-notes/backlog.md`）。校验项：`D-xx` 编号格式唯一不重排；状态在闭集内；`暂缓` 行含复议触发点；索引段行有关闭依据。checker 断言[禁止]承载与 AGENTS-priority 相关的档位一致性（该一致性属 `wire-priority-contract-consumers` 的在飞裁决，不越界）。

### D8 引用面改动清单（机械改）

| 落点 | 改动 |
|------|------|
| `norms/AGENTS-project.md` §6.3 | 细化链愿景落点 `docs/roadmap.md` → `docs/charter.md`（含升级流程措辞） |
| `norms/AGENTS-docs.md` | §1.2 目录树 roadmap 条目、§三 变更-文档映射「愿景/路线图变更」行、§1.8 台账例外 +1 |
| `norms/AGENTS-glossary.md` | 指针批量改 + 新增「需求台账」「立项材料」词条（指针式） |
| `norms/agents-defaults.yaml` | `layout.docs` roadmap 行、`layout.dev_notes` 常驻台账行 |
| `openspec/config.yaml` context | docs/ 与 dev-notes/ 两行描述 |
| `skills/and-upstream-audit/lint.py` | 愿景层 `patterns: ["roadmap"]` → `["charter"]` |
| `docs/architecture/business.md`、`docs/getting-started/quick-start.md`、`docs/technical/skill-system/README.md`、`docs/user-guide/ops-skills-manual.md` | 互引改指 |
| 根 `README.md` | docs/ 描述行 |
| `dev-notes/issues.md` | 头部「`docs/roadmap.md` 只留方向与指针」→ charter |
| `dev-notes/README.md` | 常驻台账索引 +1 行 |

### D9 评分列化联动适配（merge master 融合决策，2026-11-13 人拍板）

wire（`c8fdeaef`，已入 master）落地「评分独立列」裁决：问题台账开放表加独立「评分」列（`SCORE_RE = ^\d{1,3} \[\d,\d,\d,\d,\d\]$` 原子记法、证据列只放指针），checker 断言随其升级。本分支 D2/D6 立法的台账需求行记法（「证据列追加总分」）与之矛盾——同主题两种口径违反 `AGENTS.md` §六.7。拍板：**台账需求行跟随评分列化**。

| 融合点 | wire 侧（master 现状） | 本分支原立法 | 融合后 |
|--------|----------------------|--------------|--------|
| §六 档位语义 | 两种语义 + F-34 裁决行（P0 状态合法性） | 三种语义（加台账需求 P0） | **三种语义 ∪ F-34 裁决行**（裁决管问题侧状态合法性，三语义管措辞，互不矛盾） |
| §七 记法 | 问题行 / 需求行均评分列化 | 台账需求行 = 证据列追加式 | 台账需求行改写：`backlog.md` 开放表加「评分」列（位于「影响」与「优先级」，与 issues.md 同位），证据列只放指针 |
| 版本 | 0.2 | 0.2 | **0.3** |

连带改造：`backlog.md` 开放表 7 → 8 列；`check_demand_backlog.py` `OPEN_HEADER` 8 列 + `SCORE_RE` 同款断言；D-01..D-05 五行评分迁移（理由注记留证据列）；测试样例同步。

**时序教训（本轮实证）**：`local_copy_sync` 的 `.dsh/` 镜像产物 [必须] **先于取证**提交定稿——镜像混入证据批提交会使树指纹漂移（`5e0cec3e → 260b9ac`），证据被判「指纹不一致视同未执行」。机制债（`FINGERPRINT_EXCLUDES` 不含 `.dsh`）归 F-27 家族 change，不在本 change 范围；本 change 以时序纪律闭环。

## Risks / Trade-offs

- [改名遗漏引用造成悬挂] → 任务含全仓 grep 校验（活跃面 `roadmap` 归零，归档与历史快照白名单外）；checker 与规范一致性检查器护航。
- [缺陷被登记成需求（台账间边界漂移）] → backlog.md 头部写登记判据一句话：现状不对 = 问题（去 issues.md）；方向 / 能力缺失 = 需求（进本表）——判据即探索确认的「是否影响项目方向或能力版图」。
- [并发登记撞号] → 单写者位置约束（D4）+ 登记前查重 + 编号不复用。
- [五态比四态多一个「已拒绝」，登记者可能漏填理由] → checker 校验 `已拒绝` 行含理由。
- [charter 之后仍被当路线图增补运营内容] → charter 头部定位段显式写「立项材料，运营期条目见 backlog / issues」双指针（同 §7.1 先例的防回流手段）。

## Migration Plan

单分支单提交串完成（无运行时、无部署面，无灰度语义）：① `git mv` 改名 + 引用面同提交改指；② 新建 backlog.md（含 D-01..D-05 初始行，取数 = roadmap §七 5 条 + 探索定级参考 declare-priority-rules §D9 需求校准锚）；③ 规范五文件 + config.yaml + checker + 测试。回滚 = revert 对应提交序列；改名与引用面在同一提交内保证任意前缀回滚不留悬挂引用。

## Open Questions

无——探索轮已收敛全部命名与闭集决策。
