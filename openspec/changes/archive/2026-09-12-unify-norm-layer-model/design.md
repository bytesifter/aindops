## Context

动机见 `proposal.md` - Why。当前状态：`AGENTS-article.md` 已被（未同步地归档的）change 升为横切层，但下游未传播——`AGENTS-project.md` 的两张加载表仍只列三个横切层文件，与 `AGENTS-notebook.md` 冲突；上一 change 因 delta 结构错误选择 `--skip-specs` 归档，故主 spec 无 `article-norm`，`writing-norms` 仍含四条文章内容需求与两条层关系需求。约束：规范管要求，不改代码；B1 只处理「层模型 + 元规则 + 文章规范修正」，其余问题留给 B2–B5。

## Goals / Non-Goals

**Goals:**
- 为规范体系立元规则：层归属单一权威、四层（含触发层）、加载规则、元数据、模态标记、引用格式
- `AGENTS-article.md` 从横切层改为触发层
- 修正 `AGENTS-article.md` 内部矛盾与内容正确性问题，并把相应要求落入 `writing-norms`

**Non-Goals:**
- 不解决 `language` 死引用、循环引用（B2）
- 不解决父子规范边界与 `articles/` 三方目录结构（B3）
- 不修语言栈规范内容硬错（B4）
- 不做全量空格/模态替换与样式 sweep（B5）
- 不在本次裁决 validate-article skill 的依赖实现（属后续 skill change）

## Decisions

### 决策1：工具层更名为触发层

**选择**：将「工具层」更名为「触发层」，成员为 article（`articles/` 触发）、feishu（链接触发）、openspec（操作触发）。

**理由**：三者本质相同——命中条件才加载。原「横切层 = 所有项目必须加载」塞入条件适用的 article 造成自相矛盾；归入按条件加载的触发层后矛盾消失。

**替代方案**：新增第五层触发层、保留工具层——否决，层数增多且 article 与工具语义差异不足以另立一层。

### 决策2：层归属权威源为 AGENTS.md，project.md 只管类型→层

**选择**：`AGENTS.md` 的层归属表是成员与触发条件的唯一权威源；`AGENTS-project.md` 仅描述「项目类型 → 加载哪些层」，不复制文件清单；`AGENTS-notebook.md` 等改为指针。

**理由**：漂移根因是同一清单四处复制。职责分离（成员 vs 选择）后复合得出结果，改一处即生效。

**替代方案**：以 `AGENTS-project.md` 为权威——否决，`AGENTS.md` 才是所有项目的入口路由文件，更适合作权威源。

### 决策3：article 归属触发层而非横切层

**选择**：`AGENTS-article.md` 归属触发层，触发条件为「存在 `articles/` 产物或撰写/校验 articles 类文章」。

**理由**：article 按产物触发、不受项目类型限制，文档项目与程序项目均可命中，满足原升层初衷，同时不再宣称无条件加载。

### 决策4：文章内容修正留在 writing-norms，本次不拆 article-norm

**选择**：类型骨架补全、事实纪律、内容质量、发布红线、事实核查纪律写入 `writing-norms` 的 delta；不新建 `article-norm` 能力。

**理由**：主 spec 中文章内容需求当前由 `writing-norms` 承载，直接修改可保持单一来源、避免与 `writing-norms` 重复；能力拆分属结构性整理，留待后续批次。

**替代方案**：新建 `article-norm` 并迁移——否决，会引入两份并存的文章内容需求，正是要消除的重复。

### 决策5：元数据必备「最后更新 + 版本」，模态四档

**选择**：每个 `AGENTS-*.md` 必备 `最后更新`（YYYY-MM-DD）与 `版本`（x.y），可选归属层 / 相关文件 / 参考规范；模态统一为 `[必须]` / `[禁止]` / `[推荐]` / `[参考]`。

**理由**：体检发现 5 个文件缺时间戳、页脚多重复行、三种模态风格并存；以现有 `[必须]/[推荐]/[参考]` 为基础补 `[禁止]` 成四档，改动最小且兼容下游按 `[必须]` 抽取的审计 skill。

**替代方案**：并入「可选」改用「可」——否决，`[参考]` 已在用，保留更平滑。

### 决策6：AGENTS-article.md §一 去除越界表述，不在此裁决 skill 依赖

**选择**：§一 三层模型只描述「规范 / 规划 / 校验」职责与遵循关系，删除「判定标准以本规范为权威依据（运行时从规范文本抽取）」及 `article-norm` 内部名；`writing-norms` 的「层1只管写作，校验独立」需求本次不改。

**理由**：skill 是否依赖规范属 skill 实现决策，由后续 skill change 处理；本 change 只需消除 §一 的自相矛盾与越界，避免与主 spec 的「校验独立」冲突。

**替代方案**：本次一并改 writing-norms 与 validate-article 声明依赖——否决，范围外且会牵连 skill 重构。

### 决策7：事实纪律与事实核查统一

**选择**：在「事实纪律（出处闸门）」中为「公认常识」加豁免；「事实核查纪律」明确「未验证」为可接受标注、不视为无中生有，消除 §3.4 与 §3.7 的冲突；量化词表限定于修饰群体/统计主语。

**理由**：原 §3.4 要求「每个陈述三类之一」且无豁免会误伤常识；§3.7 的「标注未验证」与其冲突；词表含「大量/多数」会误报。

## Risks / Trade-offs

- [改 project.md / notebook 的加载依据影响所有项目] → apply 后逐项核对 `AGENTS.md`/`project.md`/`notebook` 三处口径，并用 `check-spec-consistency.sh` 兜底
- [模态标准本批只定义、B5 才全量替换 → 中期不一致] → 明确 B1 只定义与局部替换，B5 做 sweep，接受过渡期不一致
- [触发层为新概念，读者不熟] → `AGENTS.md` 层归属表加触发条件列并在使用方式中说明
- [改动面覆盖 7 个规范文件] → 逐文件 tasks 化，元数据补齐属机械低风险

## Migration Plan

- apply 阶段：按 tasks 修改 7 个 `AGENTS-*.md`；不触碰 `AGENTS-language.md` 内容（仅可能补元数据）
- 校验：`openspec validate` + `check-spec-consistency.sh` + 人工核对三处加载口径一致
- 归档：sync `norm-layer-model`（新建）与 `writing-norms`（修改）到主 spec
- 回滚：规范文件可 git 还原；主 spec 删除 `norm-layer-model` 增量

## Open Questions

- 文章内容是否/何时从 `writing-norms` 拆出独立 `article-norm` 能力——后续批次决定
- validate-article skill 读取规范的实现方式——由后续 skill change 决定，不影响本 change
