# Design

## Context

动机与现状见 `proposal.md` Why，此处只列约束实现方式的三条既有事实：

- **执行引擎旁信任锚**：`dev_notes_layout.py` 的 `TEMPLATE_DIR` 指向模块旁 `templates/dev-notes/`，`worktree_merge_check.py` 按此读取（fail-closed），判据语义是「模板变更须先入 master，不随被判 worktree 变化」——三件套位置不可移动。
- **既有迁移先例**：governance / integration 报告 2026-10-06 迁入 `_shared/templates/`（standards 留规则、模板持结构），本次审计家族抽取沿用同一形态。
- **守卫豁免语义**：`check_norms.py` 的 templates 豁免是防「复述检查误伤模板」，不是管辖声明；`check_skill_contracts.py` 的不变式扫描面显式排除 `_shared`（「非 skill」）——新检查须显式扩面。

## Goals / Non-Goals

**Goals:**

- 三面词表成为唯一正典：任何产物的受众问题只需回答「哪三面、落点在哪」。
- 模板从「只给骨架」升级为「骨架 + 受众声明 + 密度示范」，AI 照抄即得人话密度。
- 模板实体收敛为双根：`skills/_shared/templates/`（skill 产物）+ `cli/templates/`（分发），无第三处。

**Non-Goals:**

- 不迁 `dev-notes` 三件套位置、不改 `dev_notes_layout.py` 路径、不改 `worktree_merge_check.py` 判据机制。
- 不改 `deploy.sh` `evidence_emit` 渲染逻辑（test-report 渲染面权威关系维持现状，模板对齐既有产出）。
- 不迁移 localenv-govern / env-ready 的报告口径（只在词表 sweep 中挂指针，结构迁移留后续增量）。
- 不设人读面字数硬线（密度治理走示范句驱动，见 D3）。
- 不动 `cli/` 安装逻辑与 `cli/templates/` 内文件形态。

## Decisions

### D1 三面词表与条款落点：`AGENTS-writing.md` 新章

条款正文落 `norms/AGENTS-writing.md` 新章「§十一 产物受众三面」，定义三面：

| 面 | 消费者 | 载体 | 语言纪律 |
|----|--------|------|---------|
| 机器读面 | 程序（代码解析） | json / fence 块 / jsonl 账本 / `--json` 出口 | schema 稳定；[禁止] 人话化叙述 |
| 交接面 | 下游 AI（交接复判） | 契约小节（独立 `##`）或固定列 + 取值词表 | 小节名 / 列名 / 词表 [禁止] 改名；格子内散文不设限但见 D4 |
| 人读面 | 人（含零上下文作者本人） | 要点 / 结论区 | 短句一句一断言、一单元格一事实、结论先行；指纹 / 机械值 / 长指针不进正文只留锚 |

**为什么是 writing.md 而非别处**：受众纪律是表达纪律的子题，writing.md 已是表达主题单一权威（AGENTS.md §六.7）且横切无条件加载；AGENTS.md §六 是体系元规则（管规范自身，不管产物）；AGENTS-docs.md 管项目文档格式，报告是 skill 产物、跨项目。备选「每份报告模板自带定义」被否：回到七种叫法各自为政。

**旧词映射**（写入条款 + glossary）：两件套 → 机器读面 + 人读面的双文件实现；双面结构 / 两面口径 → 三面声明（原「契约层」归交接面）；机读账本 → 机器读面（账本载体）；机器读面（`--json`）同名正典；双层看板 / 人话索引属内容结构词、不入受众词表、保留不动。

### D2 声明行机制：模板声明，实例跟随

- **报告模板**（4 份 + 审计 5 份）：fence 外说明区增「受众面」声明行（三面 → 载体落点）；fence 内骨架头部增一行 `- 受众面：<同款短语>`，实例报告照抄自带声明。
- **三件套模板**：仅在 fence 外声明，**不进骨架**——`docs_triad` 取 fence 内二级标题集合，fence 外零判据扰动，存量判据机制与测试断言同步即可。
- 报告骨架无机械消费（test-report 渲染面除外且其已有渲染面权威条款），fence 内加行无害。

### D3 人读面密度：示范句驱动，不设字数硬线

模板是人写报告时的 few-shot——`<结论一句话>` 无长度锚是 130 字要点的直接成因。对策：人读区骨架附**填好的示范句**，格式 `<示例：「全链绿：三层证据全过、无阻塞项」>`，并在填写规则区声明「示例只示范密度与句式，[禁止] 照抄内容」。**为什么不用字数硬线**：一条短规则挡不住嵌套从句，且字数线对短报告误伤；示范句给的是可模仿的密度基准，与三件套「模板即事实标准」的既有经验同构。单测断言示范句存在且带「示例：」前缀，防后续被删。

### D4 交接面两种形态正典化；格子执行人读纪律

- **契约小节型**（governance-report）：交接面已是独立 `##` 小节，维持，补声明。
- **固定列型**（qualify / integration 的门禁表、偏差记账表）：列语义即交接面，**不强行拆节**（拆节会让下游 AI 的逐列复判失去表结构）；重排动作是把格子里论证散文改为**锚点 + 短事实**（如「verify-standards §七 记账继续」），完整论证移至该节尾「说明」段（人读区，可自由重排）。效果：表格一单元格一事实（人可扫读），列语义不变（下游 AI 判定输入零变化），论证仍有落点（事后可判「为何没停下」）。

### D5 审计家族结构抽取边界

五家（norm / worktree / upstream / design / implementation audit）各新增一份模板至 `skills/_shared/templates/`（`<skill>-report.md` 命名对齐既有 `*-report.md`）：

- **迁入模板**：报告分区结构、每区列语义、声明行、填写规则（指针型）。
- **留在 standards**：判定标准、判定态词表、rollup 规则、动作词表（worktree-audit）、排版禁令——这些是判定权威不是结构；standards 原结构段改为「结构以 `../../_shared/templates/<x>-report.md` 为唯一权威」指针句（2026-10-06 同款措辞）。
- worktree-audit 的「两面口径」在重排中改写为三面声明（结论页 = 人读面；证据附录 = 交接面 + 机械值转录；`#` 编号回指桥保留——它正是人读面纪律的锚点机制）。

### D6 模板双根归置与声明落点

- **规则正文**一句落 `AGENTS-docs.md`（模板归属权威所在）：skill 产物模板唯一根 = `skills/_shared/templates/`，分发模板唯一根 = `cli/templates/`，[禁止] 第三处模板实体；规范内嵌骨架（openspec config 模板、概念文档四段、文章类型骨架）定位为「骨架即规则正文」，不属模板实体、不迁出。
- **两根各加 `README.md`** 就地声明身份与受众生命周期差异（skill 产物模板：AI 照抄 + 门禁机械读取，随 skill 契约演进；分发模板：渲染进用户项目，随 CLI 发版）——不强行合一的理由就地自解释。
- `docs/architecture/data.md` 的「模板统一」句更新为双根口径。
- **dev-notes 三件套不动**：引擎旁信任锚优先于目录美学（Context 第一条）。

### D7 机械守卫：`check_skill_contracts.py` 新不变式 I8

I8 = 模板受众声明检查：`skills/_shared/templates/**/*.md` 与 `cli/templates/*` 每份模板 [必须] 含受众面声明行（fence 外）。落 check_skill_contracts 而非 check_norms：守卫对象是「随包分发契约的一致性」，与 I1 四面同性质；check_norms 的 templates 豁免语义（防复述误伤）保持不变。扫描面需显式扩到两个模板根（`_shared` 与 `cli/` 均不在既有扫描面内），I8 独立于 I1-I7 的 skill 扫描面、不互相污染。

### D8 旧词入台账

`norms/retired-names.yaml` 登记旧词（双面结构 / 两面口径 / 两件套 → 三面词表），I2 守卫随后在活跃面兜底；sweep 完成后跑守卫，确有合法残留（如引用历史 changelog）按 `allow` + reason 登记。

## Risks / Trade-offs

- [示范句被 AI 照抄成事实] → 「示例：」前缀 + 尖括号语义槽 + 填写规则禁令 + 单测断言；code review 面向人读面抽查。
- [三件套骨架扰动 `docs_triad`] → 声明行 fence 外设计（D2）零扰动；`test_dev_notes_templates.py` 断言同步后全量跑守卫套件。
- [五份审计模板抽取破坏 `§` 锚引用] → 每家 standards 同步改指针后 `grep` 复核全仓 `audit-standards.md` 引用点；守卫套件回归。
- [SKILL.md frontmatter description 改写影响触发语义] → 词表 sweep 只替换概念词、保留触发语义词（反触发句不动）；改后人工过一遍触发边界。
- [双根比单根多一层认知] → 两根受众与生命周期确实不同（渲染进用户项目 vs AI 照抄 + 门禁读），README 就地声明把「为什么不是一根」写成一句话，优于强行合一后 dev-notes 模板失去引擎旁语义。
- [qualify / integration 格子改锚点后论证变薄] → 论证移节尾「说明」段不删除；「事后可判为何没停下」的义务由 standards 继续约束（内容规则不变，只换落点）。

## Migration Plan

实现顺序即合入顺序（单分支，feature worktree）：① 规范条款 + glossary + 台账（词表正典化先行，后续步骤引用它）→ ② 四报告 + 三件套模板重排与测试同步 → ③ 审计家族五模板抽取 + 五家 standards 指针化 → ④ 词表 sweep（standards / SKILL.md / docs）→ ⑤ 守卫 I8 + 全套测试 → ⑥ `local_copy_sync` 同步装配面。回滚粒度 = 步骤级 commit；门禁判据读模板当前态，无状态迁移、无数据迁移，回滚即回退文件。

## Open Questions

- 示范句具体文案、五份审计模板的小节切分：实现期从各 standards 现文抽取定稿，不改变方法与任务分解，不属阻塞性未知。

**最后更新**：2026-11-08
**版本**：0.1
