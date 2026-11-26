# Design

## Context

现状与动机见 `proposal.md - Why`。本设计要解决的不是「把文件搬到哪里」，而是四件相互耦合的事：

1. **判据缺失**：层模型同时用「内容域」和「可改性」当判据，两者冲突时无裁决规则；证据是 6 份 `AGENTS-*.md` 在两份清单里判得相反。
2. **单一权威被破**：根 `AGENTS.md` §二 是层成员唯一权威（§六.1），契约 §一 另维护一份三类表；两条优先级公式方向相反且各缺一项。
3. **送达与归属混同**：`business` / `defaults` 以副本送达，但副本无指针可达（模板只指回 AndOps 仓）；`team` 若继续复制会重复这个问题。
4. **机械面缺位**：层归属检查只做「§二 ↔ 目录」集合差；跨层引用、旧层名、成员地图均无人对拍。

约束：

- 本仓 `openspec/` 只作变更工作台、不设 specs（`AGENTS.md` §六.9）；本 change `skip_specs: true`。
- 产物 [必须] 遵守 `norms/core/AGENTS-writing.md`（简体中文、术语保留英文、模态三档）。
- 跨体系引用白名单（`openspec/config.yaml` context）：skills → norms 只可指针消费。
- 本 change 工件 [推荐] 含 `## 触碰路径`（`norms/flow/AGENTS-openspec.md` §六），proposal 已含。

## Goals / Non-Goals

**Goals：**

- 层归属只有一个判据（偏离权）和一张表（§二），四层为 `core` / `flow` / `team` / `project`。
- 三层规范全部住在 AndOps 仓、经单源指针送达；项目侧只承载 `project` 特例。
- 历史遗留的悬挂与漂移（17 处断链、16 处旧层名、2 份缺元数据、1 个不存在的脚本）在本 change 内一并收敛为绿。
- 新增一张可复核的规范地图（`docs/reference/norm-map.md`）与三方对拍检查器。

**Non-Goals：**

- 不改任何 skill 的行为语义（`SKILL.md` 的步骤、门、终态不动）；只改它们消费的规范落点与指针。
- 不实现 flow 的「扩充」机制（扩展点、步骤增补的读取面）；本 change 只改定义，机制另立。
- 不重写 `docs/` 叙事结构，只按新模型校正事实性表述并补一页地图。
- 不动 `skills/_shared/references/` 的契约正文（它是生成快照，随 `norms/core/` 重生成）。

## Decisions

### D1 四层 = 四个域 + 一条偏离权

| 层 | 定义（判据） | 主体 | 偏离权 | 基址 |
|---|---|---|---|---|
| `core` | AndOps 核心原则能力：语言政策、路由、skill 产物形态、契约、安全地板 | AndOps | 无 | AndOps 仓 `norms/core/` |
| `flow` | AndOps 内置流程：工作台 / 部署 / 定级 / 收口 / 准入 / 看管 / 废弃 | AndOps | 扩充与调整 | AndOps 仓 `norms/flow/` |
| `team` | 团队约定：飞书使用、开发语言规范、写作与文档文风、测试栈约定 | 团队 | 团队整份改；项目可声明特例 | AndOps 仓 `norms/team/` |
| `project` | 项目特例 | 项目 | 项目自定 | 项目内 `norms/project/` |

- 判据只留一条：**这条规则的主体是谁、项目能偏离到什么程度**。内容域降为列，不再参与分层。
- 备选 1「按内容域分层」被否：同一文件常同时属多个内容域（测试规范既含能力定义又含流程）。
- 备选 2「保留 `默认值层` 与 `business`」被否：两者与 `team` 同主体、同可改性，只会制造第二个名字。

### D2 单一权威：§二 是唯一表，契约 §一 降指针

- 根 `AGENTS.md` §2.1 / §2.2 合并重写为一张六列表：`层 | 主体 | 定义与判据 | 偏离权 | 基址 | 加载条件`；层成员只在此处声明。
- 契约 `norms/core/norm-ownership-contract.md` §一 三类表删除，改为一句指针（「层归属见根 `AGENTS.md` §二」）+ 分发语义；§二 分发算法指 `cli/README.md`（§六.9 工具契约归 CLI）；§三 优先级改写；§五 删去不存在的 `check_business_norms.py`。
- 两条 `>` 公式退场：覆盖不是阶梯，而是**偏离权**；同主题出现两份正文按「配置错误」失败（与既有「冲突即配置错误」口径一致），不排序。
- 备选「保留两条公式并标注方向」被否：方向相反且 flow 缺席，标注只会让读者继续做算术。

### D3 team 单源指针（决策 A）

- team 文件住 `norms/team/`，项目经 `{{ANDOPS_REPO}}/AGENTS.md` 读取；不复制到项目、不生成基线。
- 因此退役：`DEFAULT_NORM_SETS`、`deployDefaultNorms`、`.andops-norms.json`、`--force-norms`。
- `--force-norms` 保留为**接受但空操作**的历史参数（打印一条「已退役」提示），避免破坏既有脚本；参数说明在 `cli/README.md` 与 `--help` 同步。
- 备选「复制 + 哈希」（原方案）被否：副本没有指针可达，等于把规则搬进没人读的目录；且团队统一语义会被 N 份副本稀释。

### D4 project 基址与模板

- `cli/templates/AGENTS.md.template` 增两段：`team` 指针（指 `{{ANDOPS_REPO}}/norms/team/`）与 `project` 指针（指 `./norms/project/`，缺目录时按「未声明」处理）。
- `and init` 脚手架 `norms/project/`（空目录 + 一页 README 说明写法）；`and update` 不写其中任何文件。
- 组合根语义写入 `docs/user-guide/project-owner.md`：core/flow/team 由 AndOps 指针带来，project 由项目自己维护，声明面另列。

### D5 存量迁移

- `and update` 在改为指针送达后，对每个目标项目执行一次性迁移：读 `.andops-norms.json` 基线判定「已改 / 未改」；已改文件 `git mv` 到 `norms/project/` 并改写作「项目特例」，未改文件删除；迁移清单写入部署输出与 `dev-notes/` 报告。
- 基线缺失（历史未入库）时，按内容与模板比对；无法判定即**保留原地并记原因**，不删除。
- 回滚：迁移只产生文件移动与删除，按输出清单可逆；`--dry-run` 可预览。

### D6 归位判据与具体归位

- 归位判据：**这条规则是否被 AndOps 自身的门 / 审计 / 路由消费**。被消费且属原则 → `core`；属流程 → `flow`；写的是给项目的规范产品且不被门消费 → `team`。
- 具体：`AGENTS-code` / `AGENTS-article` / `AGENTS-notebook` / `AGENTS-feishu` → `norms/team/`；`code-*.md` 同批；`AGENTS-test` `/` `AGENTS-docs` 保持「对象与分层、类型与落点」部分在 `core`，计划 / 过程 / 报告在 `flow`，栈约定与文风在 `team`。
- `AGENTS-feishu.md` **整份**归 team、不拆分：用户裁决其安全四句随团队文件走，core 不再为单个外部系统开条款。
- `agents-defaults.yaml` 移到 `norms/agents-defaults.yaml`（`norms/` 根下的唯一取值文件）：它不是任何层的正文，而是各层取值的声明面种子；项目经 `.dsh/andops.yaml` 覆盖。

### D7 命名 = 目录编码层，名字编码主题 + 类型

- 每个 norms 文件头部加一行 `> 类型：规范正文 / 契约 / 标准 / 取值`；`check_norms.py` 的选区改为「`norms/**/*.md` ∩ 有类型元数据」，取代 `AGENTS-*` 前缀判据。
- 保留 `AGENTS-` 前缀（它表示「路由表可加载的规范正文」）；7 份游离契约名（`base-definition` / `closeout-orchestration` / `gate-rubric` / `host-boundary` / `mode-schema` / `safety-redlines` / `verification-pipeline`）不改名，只补 `类型：契约`。
- `code-*.md` 统一为 `AGENTS-code-<lang>.md`（它们确为「按语言触发加载」的规范正文），随搬家一起改；模板源同步。
- 备选「去掉 `AGENTS-` 前缀」被否：18 份文件、上万处引用、零收益。

### D8 规范地图与三方对拍

- 新增 `docs/reference/norm-map.md`：主题 × 权威文件 × 层 × 加载条件 × 消费方；契约族 19 份清单；缺口与规划；阅读路径。层成员**只列一次**且以 §二 为准的指针式表述。
- 新增 `skills/_shared/tests/check_norm_map.py`：`norm-map` ↔ §二 ↔ `norms/` 目录三方一致（存在、唯一、层标签一致、指针可达）。
- 备选「只做主题导航、不列成员」被否：查表价值不足，且契约族 19 份仍无入口。

### D9 引用与旧层名重写

- 引用基址统一为「仓库根相对」（既有口径，`safety-redlines.md:5` 已声明）；跨层引用改为新基址：core → team、defaults → team、flow → core。
- 17 处断链按新基址重写并断言可达；16 处旧层名（触发层 / 横切层 / 程序项目层 / 文档项目层）改为「加载条件值」表述，不再称层。
- 重写用一次性脚本 + 可达性断言（`check_norms` 的引用检查扩到全部 norms 文件），脚本记录映射表以支持回滚。

### D10 文档投影口径

- `docs/reference/contracts/README.md` 与各契约投影的权威指针统一改到 `norms/core/`；skill 侧快照只作「运行时读面」说明，不再称权威。
- docs 中 75 处 `skills/_shared/references/` 引用逐条判定：只有「权威在快照」的句子改，运行时说明保留。
- 重写 2 份（`reference/contracts/norm-ownership.md`、`technical/norm-ownership/README.md`）、实质改写 2 份（`user-guide/project-owner.md`、`reference/objects.md`）、微调 4 份（`architecture/system-model.md`、`architecture/compatibility.md`、`reference/contracts/README.md`、`architecture/technology.md`）、新增 1 份地图、`docs/README.md` 三处登记。

### D11 执行顺序

1. **模型成文**：§二 合并表 + 契约降指针 + 四层定义（先让判据唯一）。
2. **归位与搬家**：文件移入 `norms/team/`、`agents-defaults.yaml` 移位、命名统一。
3. **送达改造**：模板指针 + CLI 退役 + 存量迁移 + `andops.yaml` 取值口径。
4. **引用与旧名收敛**：17 处断链、16 处旧层名、2 份元数据。
5. **文档与地图**：docs 重写 / 微调 / 新增、`check_norm_map` 接入。
6. **复审**：全套 checker 绿、`openspec validate` 绿、目标项目迁移演练。

## Risks / Trade-offs

- [Risk] 层名与目录改名是破坏性变更，下游项目升级即遇目录消失 → 交付口径写入 `docs/architecture/compatibility.md`；`and update` 迁移幂等、`--dry-run` 可预览、失败即停并记因。
- [Risk] checker 选区从 `AGENTS-*` 扩到全 norms 会暴露存量违规 → 在同一 change 内修绿（元数据 2 份、引用若干），否则收口红。
- [Risk] team 走指针后，跨机 / 无 AndOps 仓的目标项目读不到 team（core 有 `snapshot-only` 降级，team 没有）→ 报告口径记 `N/A（无源仓，team 不可读）`，[禁止] 静默当作无规则；是否给 team 加快照留作后续项。
- [Risk] 存量迁移误伤「已改副本」→ 先按基线取证、判不了即保留；迁移清单落报告，可逐项复核。
- [Risk] 引用重写误伤（数百处）→ 脚本记录映射表，重写后跑可达性断言与全量 checker。
- [Risk] `norm-map` 成为第四份会漂移的清单 → 三方对拍检查器纳入收口套件。
- [Trade-off] 保留 7 份游离契约名（不改名）换成本：命名仍不齐；收益：避免 1200+ 处引用与快照重生成的破坏面。

## Migration Plan

1. 阶段 1｜模型成文（§二 表 + 契约改写 + 文件头归属行）。
2. 阶段 2｜搬家与命名（`norms/team/`、`agents-defaults.yaml`、`code-*` 改名、模板源同步）。
3. 阶段 3｜送达（模板两段指针、CLI 退役与参数空操作、存量迁移、`norms/project/` 脚手架）。
4. 阶段 4｜引用收敛（断链、旧层名、元数据、契约 `check_business_norms.py` 删除）。
5. 阶段 5｜文档与地图（4 份重写改写、4 份微调、1 份新增、`docs/README.md`；`check_norm_map` 落盘并接入）。
6. 阶段 6｜复审（`check_norms` / `check_core_snapshot` / `check_norm_map` / `check_skill_contracts` / `check_docs` 全绿；`openspec validate --change align-norm-four-layers`）。

回滚：每阶段一个独立提交；阶段 2 / 3 的文件移动由脚本映射表可逆；CLI 退役可用一次性 revert 恢复。

## Open Questions

- flow 的「扩充」要落到什么机制（扩展点声明、skill 读取面、扩充是否回灌团队）——本 change 只把定义改成「可调整与扩充」，机制另立，不阻塞本次收口。
