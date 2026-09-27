# Design

## Context

- `validate-article` 已规范驱动（`refactor-validate-article-norm-driven` 已完成，但其 spec delta 尚未 sync 到主 spec）：运行时经项目根 `AGENTS.md` 定位适用规范并抽取规则集，`engine.py` 只执行机械规则，`cache.py` 按内容哈希缓存规则集。
- 评分体系目前是 skill 内置常量（`scoring-rubric.md` 的 35/30/20/15 + S/A/B/C），已与其引用的 CSDN 官方源漂移：B 级下限硬编码 70，源为 60-79；扣分 -5/-2，源为 100 分制扣分表。`engine.py` 本身不含任何评分逻辑，评分全部在 LLM 编排层。
- 动机见 `proposal.md - Why`；需求见 `specs/validate-article/spec.md`。

## Goals / Non-Goals

**Goals:**

- 评分从内置常量改为配置注册的外部源，随源文本运行时抽取，源更新自动跟随。
- 默认模式 = 本地规范校验（findings + triage，无外部评分）。
- 多源 = 每源独立报告，不混合、不汇总。
- 源注册表随 skill 全局部署（`sync.sh` 已拷贝 skill 目录）。

**Non-Goals:**

- 不做多源分数聚合或对比表。
- 不引入项目级源配置覆盖（用户明确：只放 skill 全局）。
- 不改 `engine.py` / `cache.py` / `sync.sh`。
- 不为外部源发明评分——无权重元数据就不打分。

## Decisions

### D1：`sources.yaml` 全局源注册表（替代 CLI `--source <url>`）

`skills/validate-article/sources.yaml` 注册 `name → {type: local|url, url}`，随 skill 版本控制与部署。调用形态：`validate-article <file>`（默认 norm）、`--sources <names>`、`--sources all`（norm + 全部已注册 URL 源）。

- **理由**：URL 易变、多源选择需可复用；注册表随 skill 部署即全项目可用；「全平台审计」只需选 all。
- **备选**：CLI `--source <url>`（用户否决：要简化）；项目级可覆盖配置（用户否决：只放 skill 全局）。

### D2：所有源走同一抽取管线

URL 源由 LLM `webfetch` 抓取，文本落缓存目录下的临时文件，作为「规范文件」传给现有 `cache.py get/put`（key = 内容哈希 + SKILL.md 哈希 + `ISA_VERSION`），再走同一套规则集抽取。

- **理由**：复用既有规范驱动架构与缓存失效逻辑；`engine.py` / `cache.py` 零改动；外部源与本地规范在语义上同为「规则文本」。
- **备选**：为外部源单独写解析器（否决：重复实现且同样会漂移）。

### D3：`scoring` 元数据可选、随源抽取（ruleset schema_version 2）

规则集新增 `source`（type/location/hash）与可选 `scoring`（dimensions 权重 / grades 阈值 / deductions 扣分表）字段，全部由抽取器从源文本读出。报告仅在 `scoring` 存在时打分。

- **理由**：权重/分级/扣分来自源，源更新自动跟随，消除硬编码漂移（实证：B≥70 vs 源 60-79）。源类型天然不同——CSDN 标注标准可打分，掘金规范无权重 → findings-only，报告形态随源自然分叉。
- **备选**：保留内置评分透镜（否决：正是本次要消除的漂移源）。

### D4：每源独立报告、不混合

多源运行时逐源独立执行、独立报告；报告头强制标注源名、来源版本/抓取时间、规则依据。不做跨源汇总。

- **理由**：各源语义不同（CSDN 标注标准 = 评审打分，掘金 = 行为规则），混合即伪精确且误导。用户明确要求「不混合分数」。
- **备选**：并列摘要表（否决：用户明确不混合）。

### D5：外部源抓取/抽取失败降级

某 URL 源抓取失败或抽不出规则 → 该源报告标注「抓取/抽取失败」，不阻塞其他已选源。规则不适用于文章（如 CSDN 标注标准的标注员行为红线：刷量/抄袭/洗稿）→ 抽取器判定为不适用并跳过，必要时记入 `coverage_gaps`。

### D6：红线清单不再由 skill 内嵌

`red-lines.md` 瘦身为「红线映射机制」：红线条款来自适用源（本地规范模式取 `AGENTS-article.md §3.7`；外部源模式取源文本），命中 → hard-fail（按源语义为不可发布/一票否决），删除「降级 C」表述（C 是源的分级，不是 skill 的判定）。

## Risks / Trade-offs

- [外部源文本质量/规则适用性参差] → 抽取器判定适用性，不适用的跳过并记 `coverage_gaps`，不静默丢弃。
- [外部 URL 变动或反爬] → 该源报告降级标注；注册表可随时增删；CSDN 两源已验证且有华为云/百度云镜像兜底。
- [打分语义误读（CSDN 标注标准本是标注员评级）] → 报告强制标注源名/来源版本/抓取时间，分级含义按源自身定义，不附加「可直接发布」。
- [主 spec 过期（refactor delta 未 sync）] → 归档顺序协调：先 sync/归档 `refactor-validate-article-norm-driven`，再归档本 change（两者都 MODIFIED L1）。

## Migration Plan

1. 先 sync `refactor-validate-article-norm-driven` 的 spec delta 到主 spec（或确认其归档顺序在前），消除主 spec 过期状态。
2. 实现：新增 `sources.yaml` → 重写 `SKILL.md`（Step 0 源选择 / Step 1 多源抽取 / Step 5 独立报告）→ 收敛 references（删 `scoring-rubric.md`、瘦身 `red-lines.md`）。
3. 更新主 spec Purpose（直接编辑 `openspec/specs/validate-article/spec.md`，delta 对既有能力的 Purpose 无效）。
4. 归档本 change 时应用 delta。
5. Rollback：git 回滚 `SKILL.md` / `sources.yaml` / references；恢复 `scoring-rubric.md` 即回旧行为（旧 `SKILL.md` 仍在 git 历史）。

## Open Questions

- 掘金小册 URL 的 webfetch 可抓性（实现时 spike 验证；若被反爬拦截，该源暂不注册）。
- 后续是否注册更多平台源（知乎 / 博客园 / 公众号等）——注册表设计已支持，按需添加，不改架构。
