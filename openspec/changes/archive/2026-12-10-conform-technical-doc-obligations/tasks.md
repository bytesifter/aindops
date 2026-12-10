# Tasks

## 1. 素材勘察（写决策摘要前置）

- [x] 1.1 逐篇提取正文中已有明确取舍的段落，形成「决策摘要素材表」（每篇 ≥3 条，每条标注正文出处）；验证：素材表每篇条数达标且每条可指认原文位置，无凭空编造
- [x] 1.2 建立 `docs/technical/<topic>/README.md` → `docs/architecture/system-model.md` 章节号对应表；验证：五篇各至少一个可解析 §锚，映射逐条核对

## 2. 五篇补写

- [x] 2.1 五篇各增「决策摘要」组成（结论 / 理由 / 被否替代三要素）；验证：五篇均含该组成、每条三要素齐备、条数未按固定值校验
- [x] 2.2 五篇各补上游架构章节锚引用；验证：每篇 ≥1 处 `` `docs/architecture/system-model.md` §N `` 形态，且 §N 在源文档中存在

## 3. 可复核断言

- [x] 3.1 `skills/_shared/tests/check_docs.py` 增两项断言（决策摘要组成存在 / 上游 §锚存在），触发前置 = 该篇 README 存在；验证：五篇通过；构造无 `docs/technical/` 的夹具目录时判 skipped 而非 error
- [x] 3.2 跑 `check_docs.py` + `check_norms.py`；验证：rc=0，无新增 advisory
