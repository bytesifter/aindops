# Design

## Context

缺陷与动机见 proposal.md §Why（台账 F-209；F-207 记法变体声明的处置分支以此为前提）。现状三处机械语义把「项目未建 `norms/project/`」钉死为「未声明」：

- `norms/core/norm-ownership-contract.md` :22（project 住 `<项目>/norms/project/`，aind init 建目录）、:35（项目特例 [必须] 显式声明写入 `norms/project/`）、:44（§四基址树注释「缺目录按「未声明」」）与 :48（[禁止] 把团队层或项目层内容并进指针文件）。
- 根 `AGENTS.md` §2.2 :62（项目层加载条件「项目启动；缺目录按『未声明』处理」）；:63 已给项目根 `AGENTS.md`「项目自己的约定与声明」席位。
- 团队层唯一兜底先例：`norms/team/AGENTS-article.md` §2.2 :71（存量豁免清单未建目录时落 `articles/README.md`）——仅覆盖存量豁免，新增约定无对应通道。

**判定面探查结论（本 design 的关键事实）**：

- `skills/aind-norm-audit/` 已不存在——2026-12-11 change `add-project-audit-system` 将其退役并按格子组迁移（`norms/core/retired-names.yaml` 登记）；归属维度判定面保真迁移至 `skills/aind-project-audit/references/norm-face.md` N1「归属与加载」（norm-face.md:3 声明迁移时「判定口径不变」）。
- 判定形态 = **规则面（AI 读判据文件），非代码**：N1 依据「根 `AGENTS.md` §二 + §六.1 + 加载规则」，语义项判「文件声明的层与路由表 / 加载表一致性」，不合规引 §六.1（norm-face.md:9-17）。机械面 `check_norms.py` 不判项目侧暂落内容——`_PATH_EXTERNAL_LAYERS = ("norms/project/",)`（:120）把外置层跳过（:671），引用可达性检查不触项目仓。
- `norms/core/AGENTS-audit.md:65` N1 格仅载格言摘要（「§二路由表与仓现实一致」），判定细则单一权威在 norm-face.md——本 change 只动 norm-face.md，不在 AGENTS-audit.md 复制第二份判据（§六.7）。
- 核心契约快照：`norm-ownership-contract.md` 属 core 契约，skill 侧快照 `skills/_shared/references/norm-ownership-contract.md` 为生成物（[禁止] 手改）；改权威后跑 `skills/_shared/sync_core_snapshot.py`，再过 `check_core_snapshot.py`。

## Goals / Non-Goals

**Goals:**

- 项目未建 `norms/project/` 时，新增项目级约定有唯一合法暂落通道（裁决案 A：根 `AGENTS.md`「项目约定」标注段或项目规划文档 + 「待迁入」标注）。
- 三处机械语义与暂落通道同步：项目层记账态从二值（声明 / 未声明）扩为三值（已迁入 / 待迁入（暂落 <位置>）/ 未声明）。
- 归属维度对「待迁入」标注形态降级为提示记账，不再判错层；无标注外落仍照判。

**Non-Goals:**

- 不改 `aind init` 建目录行为与 `cli/`（案 B「最小创建路径」已被裁决否决，仅以 :22 现状事实作暂落条款的边界注记）。
- 不改 `norms/team/AGENTS-article.md` 正文（:71 README 兜底与通用暂落条款兼容；是否收编为指针形态留待后续 change）。
- 不落 myllm-example 豁免清单本体（仓外项目；本 change 只交付通道，附带收益见 D5）。
- 不动 `norms/agents-defaults.yaml` 取值面与任何代码。

## Decisions

**D1 暂落点条款落 `norm-ownership-contract.md`（案 A 语义主体）**

- §三「偏离与冲突」:35 条款后新增暂落点条款：项目未建 `norms/project/` 时，新增项目级约定的暂落点 = 项目根 `AGENTS.md` 的「项目约定」标注段或项目规划文档，[必须] 带「待迁入 `norms/project/`」标注；已建目录后 [必须] 迁入 `norms/project/`，暂落态不长期化。
- 备选（案 B 最小创建路径：未建目录即要求当场建目录写入）被裁决否决——`aind init` 只建目录不代写内容（:22 事实），对仓外存量项目无追溯力；案 A 与存量豁免 README 兜底先例（`AGENTS-article.md` §2.2 :71）同构，迁移成本最低。

**D2 `norm-ownership-contract.md` §四基址树增补与 :48 张力消解**

- :44 基址树行「（项目特例；缺目录按「未声明」）」增补：「有标注暂落点时按『待迁入（暂落 <位置>）』记账，不再静默未声明」。
- :48「[禁止] 把团队层或项目层内容并进指针文件」后增补一条边界 bullet 消解张力：暂落内容以根 `AGENTS.md` 内显式「项目约定」标注段承载，属 §2.2 :63 已有的「项目自己的约定与声明」席位，不构成把项目层正文并进指针文件的第二份清单；路由表位格不扩（标注段不进 §二 成员表），暂落项目规划文档时根 `AGENTS.md` 保持指针式不动；建目录后迁 `norms/project/`，标注段撤除。
- 元数据 bump（版本 3.1 → 3.2，最后更新改实施日）；改后跑 `sync_core_snapshot.py`。

**D3 根 `AGENTS.md` §2.2 加载条件同步**

- :62 加载条件单元格「项目启动；缺目录按『未声明』处理」增补「；有标注暂落点时按『待迁入』加载」——与契约 §四记账口径逐字对齐，避免两处强度不一（§六.7）。路由表不新增成员行（位格不扩）。
- 元数据 bump（4.19 → 4.20）。

**D4 归属维度判定面降级——实际落点 = `skills/aind-project-audit/references/norm-face.md` N1**

- 探查定案：原目标 `skills/aind-norm-audit/` 已退役，归属维度（原 ①归属）随 `add-project-audit-system` 保真迁移为 norm-face.md N1；判定在规则面而非代码（N1 语义项由 AI 按判据文件读判；机械面 `check_norms` 外置层跳过，不触项目侧）。故本处修改落 norm-face.md，无代码改动。
- N1 增补检查项：项目未建 `norms/project/` 且项目级约定内容按暂落点条款承载（显式「待迁入 `norms/project/`」标注段 / 标注行）→ 记提示「待迁入（暂落 <位置>）」，[禁止] 判错层 / 不合规；无标注的项目层内容外落、或已建目录仍滞留暂落态 → 照判不合规（引 `norm-ownership-contract.md` §三暂落点条款）。
- N1「依据」行补引 `norm-ownership-contract.md` §三暂落点条款——判定面改动是消费更新后的规范正文，非发明规范外标准（守 norm-face.md:3 纪律句）；头行「保真迁移…判定口径不变」描述迁移时点事实，保留不改，新增判据以条款引用形式追加。
- `norms/core/AGENTS-audit.md:65` N1 格言不动（格言只载对象与手段，与降级不冲突；细则单一权威保持 norm-face.md）。
- 元数据 bump（1.0 → 1.1）。

**D5 附带收益留指针（本 change 不实施）**

- 案 A 落地后，myllm-example 可在暂落点一次落「`aNN-` 文件名存量豁免清单」（现状 16 篇 `aNN-<kebab>.md` 无豁免声明每轮 warning）；F-207（引用记法闭集）的项目记法变体声明同时获得落地前提。两者均仓外实施，本 change 只交付通道。

## Risks / Trade-offs

- [暂落态被滥用为永久态（项目长期不建 `norms/project/`）] → 条款写死「已建目录后 [必须] 迁入」；审计提示持续携带「待迁入」记账不衰减；N1 对「已建目录仍滞留暂落态」照判不合规。
- [「项目约定」标注段被误读为路由表新位格] → D2 边界句明写「路由表位格不扩」；N1 语义项仍判「路由表成员两处不一致」为不合规，双保险。
- [改 core 契约后快照漂移报红] → 实施序固定：改权威 → `sync_core_snapshot.py` → `check_core_snapshot` rc=0；[禁止] 手改快照。
- [新增条款引用格式不合规（§六.4）] → 新条款引用一律相对路径 + `§x.y` 锚；`check_norms` rc=0 作为任务验证判据。
- [norm-face.md 头行「判定口径不变」与新增降级判据字面相抵] → 头行保留（描述迁移时点），新增判据以条款引用追加并补依据行；如实施时判语义冲突，仅允许微调头行措辞并在任务行记因。

## 验证面

1. `check_norms.py .` rc=0（含新增条款引用可达）。
2. `sync_core_snapshot.py` 后 `check_core_snapshot.py` rc=0（全量对拍含 norm-ownership-contract）。
3. `check_norm_map.py` rc=0（归属主题行核对，无新增权威文件）。
4. 归属维度样例验证（原 `aind-norm-audit` 归属维度，现落 `aind-project-audit` 规范面 N1）：构造暂落点标注形态样例（根 `AGENTS.md`「项目约定」段带「待迁入 norms/project/」标注）跑一轮——输出为提示「待迁入（暂落 …）」，无错层 finding；同批跑无标注反例确认照判不合规。
