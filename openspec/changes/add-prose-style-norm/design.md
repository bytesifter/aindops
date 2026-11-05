# Design：add-prose-style-norm

## Context

查证事实与迁移账单见 proposal.md「Why / What Changes」。影响本设计的既有机制：

- `norms/retired-names.yaml` 旧名台账 + `skills/_shared/tests/check_skill_contracts.py` 扫描器已服役（有 skill 名与标题级改名先例），扫描范围自动排除归档、dev-notes、`.opencode` 镜像。
- `check_norms.py` L63 `SHALL_MUST_EXEMPT_FILES = {"AGENTS-language.md"}` 是改名的唯一硬代码依赖：RFC2119 对照表含 SHALL/MUST 字样，靠豁免常量过检——改名后常量不同步会把规范文件误报为违例。
- `agents-defaults.yaml` 是可迭代默认值的唯一载体（AGENTS.md §六.5），词表属可迭代内容。
- 出处闸门正文权威在 `AGENTS-article.md` §3.4（触发层）；本次只加指针，不动权威（§六.7 主题单一权威）。

## Goals / Non-Goals

**Goals:**

- 词汇/语气层文风纪律获得规范正文（判据 + 豁免面）与机器可查的黑名单默认值。
- `AGENTS-writing.md` 名实相符，全部活跃面引用迁移清零，旧名入台账受扫描器守护。
- 一次 change 付一次审计成本（改名与 scope 变更捆绑）。

**Non-Goals:**

- 黑名单自动检查脚本（靠 and-norm-audit 语义维度 + grep 审计；工具化留待真实痛点）。
- `AGENTS-article.md` 结构禁令改动（§3.2/§3.4/§3.5/§3.8 权威原样）。
- 对话语气的 further 细化（判据已覆盖对话；更多语气细则留待实践反馈）。

## Decisions

### D1 法理定位：出处闸门的第四类推论，非新审美

「总之 X」只复述 X、「值得注意的是」伪装权威却无内容——零信息断言是出处闸门三类归属（可核实/标注观点/文内推理）在**声音层**的表现：既不可核实、也非观点、也无文内推理，第四类皆不属 → 删。备选①独立文风审美标准：拒，无出处、主观、难审计；备选②引用开源中文写作指南：拒其正文，§六.10 引用化原则只收团队增量。

### D2 判据一刀：删词信息不丢 → 删

同一把刀第三次出鞘（article 结构禁令 → 概念文档闸门 → 词汇纪律），可复演、无审美争议。对偶排比等承重修辞删后信息丢失，天然不在射程（见 D4）。

### D3 豁免面五项，防误伤

代码块、日志诊断、RFC2119 对照表（SHALL/MUST 对照属术语引用）、引号提及（谈这个词本身）、语境实义词（如 deploy.md 的「抓手」若承重则留）。豁免面进规范正文，与判据同节。

### D4 不猎杀文学腔

mynewapi A/B 两篇的「无主必须隔离，有主才能共享」式对偶是承重修辞，删之信息丢失——判据（D2）自动保护。规范明文一句「判据猎杀填充不猎杀修辞」，防止执行端滑向词汇猎杀。

### D5 黑名单落 defaults，规范只立判据

词表可迭代 → `agents-defaults.yaml` 新 `prose:` 段（§六.5 默认值分离）；writing.md 新节只写判据、豁免面、法理指针与维护指向，不复述词表（§六.7）。初版词表：总之、综上、值得注意的是、赋能、不难发现、众所周知等纯填充词。

### D6 改名与立法捆绑，一次审计成本

改名最佳时机是 scope 变更时：路由表、优先级声明、豁免常量反正都要过一遍。备选拆两个 change：拒——同文件同主题面，拆开反而两份审计。

### D7 迁移顺序（tasks 主线）

登记 retired-names.yaml → 改 8 活文件 13 处引用 → `git mv` 改名文件（标题 + §9.1 自引用同步）→ `check_norms.py` L63 常量改 `AGENTS-writing.md` → `.opencode` 镜像同步 → 全量校验。台账先入账，中途态即受扫描器守护；校验收尾一次跑全。

### D8 新节落位：writing.md 末尾追加

不打乱既有 § 锚（多处 §9.1 类自引用与跨文件锚依赖节号稳定）；新节追加为末节，节号实施时按既有编号定。

## Risks / Trade-offs

- [retired-names 扫描器对文件名条目的适配性] → 台账匹配用「前后非 [a-z0-9-]」边界，`AGENTS-language.md` 含大写与点号；tasks 中先登记后跑 `check_skill_contracts.py` 验证条目可被扫描、旧名残留能报出；若不适配，回退方案为登记串用 `AGENTS-language`（去后缀）并保留一份 allow 注记。
- [黑名单误伤语境实义词] → 豁免面条款（D3）+ and-norm-audit 语义维度兜底；词表初版只收纯填充词，不带语境歧义词（「抓手」类不进表）。
- [改名后外部分发目标项目持旧名] → and init/update 分发机制自然覆盖；目标项目 norms 是复制件，随下次 update 对齐。
- [与 add-concept-docs-norm 并行编辑 agents-defaults.yaml] → 不同顶层段（`prose:` vs `layout.docs`），合入序互不阻塞；两 change 均合入后各 tasks 已含互查任务。
- [check_norms.py 常量遗漏致全量误报] → 迁移顺序把常量更新列为独立任务且校验在后（D7），误报会当场暴露。

## Migration Plan

规范文件改名（git mv 保留历史）+ 引用批量替换 + 常量与镜像同步；无运行时状态。回滚 = revert 提交。分发面（目标项目）随 and update 继承，无手动迁移。

## Open Questions

无。新节节号（D8）与黑名单字面定稿（D5）属实施细节，落在 tasks。
