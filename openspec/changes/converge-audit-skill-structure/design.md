# Design

## Context

audit 家族 5 个 SKILL.md 为 2026-09 老模板（适用范围 / 工作流 / 修复模式 / 输出语言），`./norms/AGENTS-skill.md` 此后新增「正文必含九章」（§三）与 frontmatter 许可集，未回补；守卫 `check_skill_contracts.py` 只查五面 / 旧名 / 指针式，欠账因此历次收口均未被发现。动机与影响面见 proposal.md——Why。

关键现状约束：

- flow 家族（env-* / feature-* / machine-manage）已按九章模板合规，是现成参照系；其章标题使用变体（`## 停止（目标塌）`、`## 需要做的事（义务）`、`## 安全红线（永久 · 不随档位放宽）`）
- `cliHelp` 全仓仅 5 处出现：2 源 SKILL.md + 2 分发副本 + 1 历史 archive 记录，无任何消费者
- 落点表（`AGENTS-skill.md` §六）的 `*-standards.md` 约定有 6 个现存文件与 `AGENTS.md` §二注记背书；`intents.md` / `red-lines.md` 属行外产物类型，不违规
- 本 change 在 feature worktree（opencode 沙箱）生成与实施（`./norms/AGENTS-openspec.md` §六）

## Goals / Non-Goals

**Goals:**

- audit 家族 5 个 SKILL.md 达到 §三「正文含章」合规，同时保持行为语义零变更
- references 命名对齐 §六落点表，spec 指针同步
- frontmatter 回到许可集内，并把「章结构 + frontmatter」纳入机器守卫，欠账面永久闭合
- §四与「LLM 裁量类不变量无法配确定性校验」的现实对齐

**Non-Goals:**

- 不改任何 `references/` 判定标准正文（行为语义零变更，仅文件名）
- 不动已合规的 flow 家族文件（and-env-tidy / and-feature-*）；不统一章标题字面（变体合法）；and-env-ready / and-machine-manage 因守卫口径实测缺章扩入回补（见 D7）
- 不为 `cliHelp` 建消费者（CLI help 输出属未来独立 change，须先有消费者再谈规范准入）
- 守卫只查章存在性与字段许可集，不做章内容质量判断

## Decisions

### D1 章回补：按 flow 家族九章模板重组，Steps 改写为义务条目

原「工作流」Step 0-4 改写为「需要做的事（义务）」章的条目序列，带 `[门禁]` / `[义务]` / `[条件性义务]` 标记，判定细节留在 references（flow 家族同款做法）。领域章（article-validate 的「原语目录」、norm-audit 的「八维度」等）保留为额外章——§三是「含章」（包含要求），非穷举，flow 家族本身即「目标 + 九章」10 节。

*否决的替代*：单样板先行——五个 skill 映射同构，分批只把同一轮 review 拆成两轮，且守卫上马后未回补者立即被抓住，无中间态价值。

### D2 cliHelp：删除，不正名进规范

全仓无消费者（声明无读者）。无消费者的字段写入规范违反 `AGENTS.md` §六.8 准入（空头声明）。顺带修 `and-openspec-upstream-audit` 的 `metadata.requires.bins: [python3]`（运行 `python3 lint.py` 却声明空集，对照 and-article-validate 的正确声明）。

### D3 命名对齐：改文件（→ `audit-standards.md` ×4），不改规范

落点表是既成约定且行文无误，错在 4 个文件名；T1 反正重写全部 SKILL.md（指针更新免费），spec 为纯指针式（delta 即指针行替换），改名的边际成本只剩 4 份 spec delta 与 `check_norms.py` 一处描述字符串。软化规范为 `[推荐]` 会为迁就文件名弱化约定，并永久保留「已知不合规」状态。

### D4 守卫：概念→标题模式 + frontmatter 许可集，占位自我声明豁免

- **章检查**：概念（§三八项）→ 标题模式表（如「含『义务』」「以『停止』开头」），模式表随脚本内注 §三 依据；不做精确标题匹配——否则逼已合规的 flow 家族改标题，纯返工
- **frontmatter 检查**：顶层严格 `{name, version, description, metadata}`；metadata 子键严格 `{requires, distribute}`（后者依据为本次 §二微编辑点名的「仅本仓」标记）；超集报错——本次 `cliHelp` 存活两周即因无此检查
- **豁免**：识别 description 含「占位·未实现」的自我声明（and-version-release），守卫不维护硬编码名单，避免规则增生
- **落点**：`check_skill_contracts.py`（已是 `AGENTS.md` §六注记声明的收口套件组件），配套测试进 `test_check_skill_contracts.py`；本 change 自身收口即被新守卫检查，自我闭环

### D5 规范微编辑：§四澄清句 + §二点名 distribute 标记

§四加一句：守护对象为 LLM 自身裁量行为、无动作路径可卡的不变量（审计只读、不臆断层、不发明豁免等），以「显式 `[禁止]` + 判定标准进 references + 报告留痕供人工覆核」为替代守护；能配确定性校验的仍须配。快照式校验（前后 `git status` 对比）经评估为伪精确，不做。§二点名 `metadata.distribute: false` 为「仅本仓」正式标记，使 D4 许可集中的 `distribute` 有规范依据。两处均按 `AGENTS.md` §六.9 走 skip_specs，不建行为 spec。

### D6 版本与分发

各 SKILL.md version +0.1（minor：编排重组、无行为变更）；`.opencode/skills/` 分发副本不手改，由 `and update` 收口同步；按 `AGENTS-skill.md` §二改名纪律精神，合并前核对在飞 change 无旧文件名引用。

### D7 计划外缺章扩入：and-env-ready 与 and-machine-manage

apply 阶段建立全仓 12 skill 章标题实况表时发现：规划期「flow 家族九章齐全」的判断依据是全文关键词 grep，把正文字面提及误计为章节。守卫口径实测：and-env-ready 缺「执行入口」「与共享模块协作边界」、and-machine-manage 缺「执行入口」（其余 flow 家族齐章）。经人确认扩入本 change：内容从既有正文改写（env-ready 的入口语义现散布于「作用对象 / 对象边界」等章，machine-manage 在「形态」章），章补齐、既有章保留为额外章，version 各 +0.1；不建 spec delta（两者 spec 为指针式，本次不改其 references 标准正文与文件名）。

## Risks / Trade-offs

- [SKILL.md 重组丢内容] → 逐章映射对照老文核对；按 skill 分 commit，review 逐个看
- [守卫模式表误报 / 漏报] → 测试覆盖正反例（flow 家族变体标题 + 各家族缺章样例）；先对全仓 12 skill 空跑通过再收口
- [frontmatter 许可集挡住未来合法字段] → 有意为之的摩擦：新字段须先过 §六.8 准入修订 §三，守卫随规范走
- [改名遗漏引用点] → 引用面已在 proposal 盘点（5 SKILL.md + 4 spec + check_norms.py ×1）；历史 archive 不改；收口终检覆盖分发副本
- [§四澄清被解读为弱化红线] → 措辞锚定「技术上可校验」边界，能配校验的仍须配；与守卫同 change 落地、一起 review

## Open Questions

（无——五条线决议齐备，见 proposal.md 与本文件 D1-D6。）
