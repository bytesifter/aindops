# Design

## Context

现状见 `proposal.md - Why`。本设计需要解决的不是「怎么搬文件」，而是三件相互耦合的事：

1. **归属轴缺失**：根 `AGENTS.md` §二 的「横切 / 程序项目 / 文档项目 / 触发」是**加载条件**，不是**归属**；两者被当成同一张表，导致 business 层无处安放（F-40）、核心契约住在 skill 复制面、默认值不可覆盖。
2. **送达机制与归属混同**：现状 `skills/` 走复制（含 `_shared`，`cli/src/opencode.ts:369`）、`norms/` 走声明（`cli/templates/AGENTS.md.template` 只渲染 `{{ANDOPS_REPO}}/AGENTS.md` 指针）。归属（谁能改）与送达（怎么到项目）是两个正交轴，混同后规范性契约只能借复制通道送达，形成事实双正文。
3. **同层内容漂移**：`readiness-standards.md` 三份（`and-env-fix` 与 `and-env-warm` 字节相同、三份标题都写 `and-env-diagnose`）、`inspection-standards.md` 两份（标题写 `and-env-tidy` / `and-feature-discard`，都被搬进 inspect skill 未改标题）。

约束：

- 本仓 `openspec/` 只作变更工作台、不设 specs（`AGENTS.md` §六.9），本 change 以 `skip_specs: true` 落地。
- 规范 / 标准 / skill 文件 [必须] 遵守 `norms/core/AGENTS-writing.md`（简体中文、术语保留英文、模态三档）。
- 跨体系引用白名单（`openspec/config.yaml` context）：skills → norms 只可指针消费，[禁止] 复述规范正文。
- 本仓 change 工件 [推荐] 含 `## 触碰路径` 小节（`norms/flow/AGENTS-openspec.md` §六）。

## Goals / Non-Goals

**Goals:**

- 让「归属（谁能改）」与「加载条件（何时加载）」成为两个显式维度，根 `AGENTS.md` §二 同时承载、不互相冒充。
- 让核心层规范性契约拥有唯一权威位置，且目标项目可达。
- 让默认值层具备与 business 同款的「模板 → 复制 → 哈希基线 → 覆盖」机制，语言规范六节成为可覆盖默认。
- 消除流程层同标准多拷贝（`readiness` 3 → 1、`inspection` 2 → 1）。

**Non-Goals:**

- 不改任何 skill 的行为语义（`SKILL.md` 的步骤、门、终态不动）；只改它们的引用落点与标准文件组织。
- 不做 skill 目录改名、不新增 skill、不改 mode 声明。
- 不重构 `docs/` 的叙事结构，只按新层模型校正事实性表述。
- 不在此处理 D-33 的「对象 × 层次 × 定制策略」全表（本 change 只定四层与覆盖公式；D-33 由本 change 承接并在准入阶段关闭，见迁移计划）。

## Decisions

### D1 四层归属模型

| 层 | 定义 | 可改性 | 物理根 |
|---|---|---|---|
| 核心层 `core` | 原子能力契约与安全地板：运行时裁决基础、模块契约、安全红线 | [禁止] 任何项目修改 | `norms/core/` |
| 流程层 `flow` | 流程规则：工作台流程、部署流程、定级流程、收口 / 准入 / 看管 / 废弃执行标准 | 步骤与不变量不可改；取值可覆盖 | `norms/flow/` + `skills/*/references/` |
| 默认值层 `defaults` | AndOps 出默认、项目可覆盖：语言 / 栈规范、文档风格、文风、可迭代默认值 | 可覆盖（模板 + 复制件） | `norms/defaults/` + `cli/templates/norms/` |
| 项目扩展层 `project` | 项目自己的约定与声明 | 项目自定 | 项目根 `AGENTS.md` + `openspec/config.yaml` + `<宿主>/andops.yaml` |

- 归位判据：一个文件只属于一层，判据是「谁能改它」。跨两层的文件 [必须] 拆分（如 `AGENTS-code.md` = 核心通用规则 + 默认语言节）。
- 备选：按内容类型归一（「原子能力 / 流程 / 项目」），被否——类型判据对大多数文件歧义（测试规范既含能力定义也含流程）。
- 备选：沿用四层加载轴加 `layer` 列，被否——加载条件与归属不能互推，合并后仍答不出「谁能改」。

### D2 归属层与送达机制解耦

- 归属层回答「谁能改」；送达机制回答「怎么到目标项目」。两轴独立，一张表两列即可，[禁止] 把机制当归属。
- 送达机制沿用现状：`skills/`（含 `_shared`）走复制；`norms/` 走声明（项目根指针 `{{ANDOPS_REPO}}/AGENTS.md`）；`defaults` 走「模板 + 复制件」。
- 因此核心层契约虽在 `norms/core/`（声明侧权威），其送达仍借 skill 快照（D3），机制不改变归属。

### D3 核心层新根 `norms/core/` + 快照同址

- `base-definition.md`、`safety-redlines.md` 与 17 份 `*-contract.md`（共 19 件）从 `skills/_shared/references/` 迁入 `norms/core/`，成为唯一手改面。
- `skills/_shared/references/` 保留同名文件，降为**生成快照**；文件名与相对路径不变 → skill 内 141 处安全地板引用、其余契约引用**零改动**。
- 快照头部 [必须] 带 `<!-- andops:snapshot from norms/core/<file> @ <sha256-12> -->`，正文与权威逐字节一致（除该行）。
- 备选：新根 `core/` 与 `skills/` 平级并整体复制（M2），被否——新增分发根要改 CLI 与全部分发面，收益仅是物理名词；快照同址已能满足「权威在 norms」。
- 备选：只声明归属不改位置（M1），被否——与「规范性契约不应住在 skill 复制面」的前提冲突。

### D4 快照生成与校验

- 生成：`skills/_shared/sync_core_snapshot.py`（读 `norms/core/` 19 件，写 `skills/_shared/references/` 同名文件，头行写源路径与哈希；幂等，内容未变即不写）。
- 校验：`skills/_shared/tests/check_core_snapshot.py`（双向对拍：权威 → 快照、快照头哈希 → 权威；红即报「快照过期 / 快照被手改」）。
- 纪律：快照 [禁止] 手改；改动一律落在 `norms/core/` 后跑生成。与 `check_skill_copy_sync.py` 同类，纳入收口套件。
- 备选：只在 `and update` 时生成、仓内不入库快照，被否——本仓自己的 skill 运行时也读 `_shared/references/`，仓内必须有快照。

### D5 覆盖公式

`项目扩展 > 默认值 > 流程层 > 核心层`；**核心层不可覆盖**，默认值只在「未被项目修改」时被 `and update` 刷新，流程层只允许覆盖取值（阈值 / 开关 / 枚举），不允许覆盖步骤与门。

- 判据来源：`AGENTS.md` §六.5（默认值分离）+ business 现有语义（未改刷新 / 已改 blocked / `--force-norms` 显式覆盖）。
- 冲突处置：同项在两层给出不同取值时，按公式取上层；核心层与其它层冲突即判配置错误（checker 报红），[禁止] 静默降级。

### D6 流程层去重

- `readiness-standards.md` 三份合并为 `norms/flow/readiness-standards.md`：以 `and-env-diagnose` 版（15,799 B）为基线，`and-env-fix` / `and-env-warm` 各自 `references/` 只留「差异与调用点」薄文件并指针回共享标准。
- `inspection-standards.md` 两份按本职拆回：`norms/flow/governance-standards.md`（看管）与 `norms/flow/discard-standards.md`（废弃），两份 inspect skill 的 references 只留各自入口差异；标题回正。
- 判据：同一流程标准只允许一处正文；skill 私有差异 [必须] 可枚举且不重复正文。
- 备选：保留每 skill 一份、只改标题，被否——三份同源已出现字节级分叉（15,799 vs 15,294），继续保留只会加速漂移。

### D7 默认值层与分发

- `norms/core/AGENTS-code.md` §三 六节（TS / Vue / Java / Spring Cloud / Python / Go）拆出为 `norms/defaults/code-<lang>.md`，每份带 `<!-- andops:default-norm -->` 文件头。
- `norms/business/` 三件与 `cli/templates/norms/business/` 归入默认值层统一机制；`deployBusinessNorms` 泛化为 `deployDefaultNorms`（默认值目录可配置，business 为其中一个）。
- `.andops-norms.json` 口径（F-49）：[必须] 入库。理由：它是「上次部署基线」而非缓存；不入库时新克隆后基线丢失（`{}`），`and update` 会把全部文件判 `blocked`。
- 备选：默认值只在仓内、不复制进项目（像 norms 一样声明），被否——默认值需要基线对拍才能判定「项目是否改过」，声明式无法承载文本级覆盖。

### D8 13 份 `norms/AGENTS-*.md` 归位

| 文件 | 归层 | 说明 |
|---|---|---|
| `AGENTS-writing` / `AGENTS-project` / `AGENTS-skill` / `AGENTS-glossary` | core | 原子规则 / 判据索引，项目不改 |
| `AGENTS-code` | core（通用） + defaults（§三 六节） | 拆两份 |
| `AGENTS-test` | core（分层与对象定义） + flow（计划 / 过程 / 报告流程） | 拆两份 |
| `AGENTS-docs` | core（文档类型与落点） + flow（三件套与报告路径） | 拆两份 |
| `AGENTS-openspec` / `AGENTS-deploy` / `AGENTS-priority` | flow | 工作台、部署、定级流程 |
| `AGENTS-article` / `AGENTS-notebook` / `AGENTS-feishu` | core（能力规则） | 触发条件降为加载列 |
| `norms/defaults/agents-defaults.yaml` / `retired-names.yaml` | defaults（默认值） / core（守卫台账） | 分开归位 |

- 拆分判据：文件内同时含「不可改定义」与「可覆盖取值 / 流程步骤」时 [必须] 拆；拆后每份文件头写唯一归属。
- 备选：只加文件头 `layer:` 不拆，被否——`AGENTS-code.md` §三 与其余章节可改性不同，同一文件无法既不可改又可覆盖。

### D9 加载条件表达

- §二 新表列：`归属层 | 文件 | 加载条件 | 可改性`。加载条件沿用现有四值（横切 / 程序项目 / 文档项目 / 触发），作为列值而非层。
- 触发层文件仍保留原触发条件描述（`articles/` 产物、飞书链接、openspec 操作等），[禁止] 因归位而丢失。
- 根 `AGENTS.md` §二 仍是层归属与加载条件的**唯一权威**（§六.1 不变）。

### D10 M3 降级口径

- 目标项目跨机 / 仓被移导致 `{{ANDOPS_REPO}}/AGENTS.md` 悬空时：以 skill 快照为唯一可读面，报告记 `snapshot-only`；核心层权威仍为 `norms/core/`，[禁止] 把快照当可改面。
- 判据落点：`check_core_snapshot` 的 `--snapshot-only` 分支（跳过权威对拍，只校验快照自洽）。

### D11 术语撞车

- `docs/architecture/compatibility.md` §2 的「扩展层」指 Port / Adapter / Declaration / Conformance；本模型「项目扩展层」指项目约定。两处 [必须] 加限定语（「架构扩展层」/「规范项目扩展层」）并在对方文档互指，[禁止] 同名不加区分。

### D12 D-33 承接

- 本 change 是 D-33（「内核 / 业务定制 / 原子能力复用 / 规范类」通用性分层）的实际权威：四层 + 覆盖公式 + 归位判据。
- 准入阶段由 `and-feature-admit` 在归档时关闭 D-33 并写关闭依据（本 change + 四层表锚），[禁止] 两侧各留一套判据。

### D13 本迭代内顺序

- 先 4 个小 change（F-125 / F-130 / F-144 / F-62），再本 change（搬布局 + 批量重写），最后 F-104（扫描面按新根配置）。
- 理由：小件在现路径上改内容，重写脚本顺带处理其引用；F-104 的扫描面必须按搬完后的新根配。

## Risks / Trade-offs

- [Risk] 快照与权威漂移 → 生成脚本 + `check_core_snapshot` 双向对拍纳入收口套件；快照头带源哈希，手改即红。
- [Risk] 618 处 `norms/AGENTS-` 引用批量重写误伤 → 重写脚本只匹配仓库根相对路径与 `../norms/` 两种形态，改完跑全仓可达性断言（`check_norms.py` 的 `resolve_ref`）。
- [Risk] 拆分 `AGENTS-code.md` / `AGENTS-test.md` / `AGENTS-docs.md` 导致 skill 引用 §锚失效 → 拆分时保留原 §号映射表（旧 § → 新文件 + §），并在 `check_norms.py` 加「迁移映射」断言。
- [Risk] 默认值复制机制扩展改 CLI 行为 → 先在 business 现有链路等价迁移（业务行为不变），再扩目录；`cli/test` 各自回归。
- [Risk] 目标项目跨机读不到 `norms/core/` → `snapshot-only` 降级口径（D10），报告标因，不阻断。
- [Trade-off] 快照让「同一正文两份」在仓内存在 → 接受：快照是生成物、带哈希、有守卫；比让 skill 直接读仓库路径（目标项目不可达）更安全。
- [Trade-off] 一次 change 含语义 + 200 文件 → 接受：按 D13 与任务分阶段提交，每阶段独立验收，失败可定位到阶段。

## Migration Plan

1. **阶段 1｜核心层搬家**：建 `norms/core/`；搬 19 件；写 `sync_core_snapshot.py` 生成快照；写 `check_core_snapshot.py`；跑绿。引用零改动。
2. **阶段 2｜根路由与文件头**：根 `AGENTS.md` §二 重写为四层表；13 份 `AGENTS-*.md` 文件头归属行改写；`docs/architecture/system-model.md` 层表述校正。
3. **阶段 3｜分层迁移**：按 D8 拆 `AGENTS-code` / `AGENTS-test` / `AGENTS-docs`；其余文件入 `core/` / `flow/` / `defaults/`；重写脚本处理 618 处引用；保留旧 § → 新 § 映射。
4. **阶段 4｜流程去重**：`readiness` 3 → 1、`inspection` 2 → 1；skill references 只留差异。
5. **阶段 5｜默认值分发**：`deployBusinessNorms` → 默认值分发泛化；模板与 `cli/test` 回归；`.andops-norms.json` 入库口径写入 `cli/README.md` 与默认值 README。
6. **阶段 6｜复审**：`check_norms.py` / `check_skill_contracts.py` / `check_core_snapshot.py` / `check_docs.py` 全绿；全仓引用可达；D-33 关闭依据留档。

回滚：每阶段一个独立提交；阶段 1–2 可直接 revert；阶段 3 需回滚重写脚本（脚本记录映射表，可逆）。

## Open Questions

无。
