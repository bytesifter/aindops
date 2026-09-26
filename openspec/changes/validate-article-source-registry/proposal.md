# Proposal

## Why

`validate-article` 目前把 CSDN 四维评分（35/30/20/15 + S/A/B/C）作为 skill 内置常量，已与其引用的官方源漂移（硬编码 B 级下限 70，源为 60-79；扣分 -5/-2，源为 100 分制扣分表），且把外部平台编辑标尺当作默认强制行为，违反规范体系「不发明规范外标准 / 不引入伪精确评分」的既有纪律。CSDN 校验应为可选的外部源，且与本地规范校验一样走运行时抽取。

## What Changes

- **BREAKING**：`validate-article` 的评分不再内置。新增 skill 全局源注册表 `sources.yaml`（`name → {type: local|url, url}`）；默认仅做本地规范校验（findings + triage，无外部评分）。
- 新增多源选择：`--sources <names>` 逐个外部源独立评审；`--sources all` 全平台审计（本地规范 + 全部已注册 URL 源）。每个源独立执行完整校验、独立出报告，**不混合分数、不汇总**。
- 外部源走与本地规范**同一抽取管线**：webfetch → 文本落临时文件 → 规则集抽取（schema 升至 v2，含可选 `scoring` 元数据）→ `engine.py` 执行 → LLM 判定。`engine.py` / `cache.py` 零改动。
- 评分随源抽取：仅当源文本自身定义了维度权重 / 分级阈值 / 扣分规则时才打分；报告标注源名、来源版本/抓取时间，分级含义按源自身定义，不附加「可直接发布」等非源语义。
- 删除 `references/scoring-rubric.md`；`references/red-lines.md` 瘦身为「红线映射机制」——红线清单来自适用源（本地规范默认取 §3.7，外部源取源条款），不再由 skill 内嵌清单提供。
- `AGENTS-article.md` §一 删除「评分权重与分级属校验器自身的评分透镜」表述。
- 主 spec `validate-article`：Purpose 改写；移除「四维加权评分与分级」；新增「源注册与选择」「外部源评审打分」；修改「三层校验完整执行」「L1 格式合规检查」以匹配多源独立报告语义。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `validate-article`: 判定来源从「内置 CSDN 评分 + 本地规范」改为「配置注册的多源（默认本地规范校验 + 可选外部平台标准独立评审）」，每源独立报告、不混合；评分从内置常量改为随源抽取的可选元数据。

## Impact

- 新增：`skills/validate-article/sources.yaml`（seed：norm / csdn / csdn-rules / juejin）
- 修改：`skills/validate-article/SKILL.md`（description、Step 0 源选择、Step 1 多源抽取、Step 5 独立报告模板）
- 删除：`skills/validate-article/references/scoring-rubric.md`
- 修改：`skills/validate-article/references/red-lines.md`（瘦身为映射机制）
- 修改：`AGENTS-article.md` §一
- 修改：`openspec/specs/validate-article/spec.md`（Purpose 直接编辑 + 本 change 的 spec delta）
- 零改动：`engine.py`、`cache.py`、`sync.sh`
- 前置依赖：已完成的 `refactor-validate-article-norm-driven` 的 spec delta 尚未 sync 到主 spec，归档/同步顺序需协调（两者都触碰 L1 需求）。
