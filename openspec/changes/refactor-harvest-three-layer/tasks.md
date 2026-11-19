# Tasks

## 1. harvest 收口

- [ ] 1.1 `references/harvest-standards.md` §二：五轮轮次名改为「规划层 → 迭代层 → 实现层」口径，方法与顺序不变
- [ ] 1.2 `references/harvest-standards.md` §五「消费既有审计报告」整节删除；「[禁止] 调用审计 skill」边界句移入范围或反触发
- [ ] 1.3 `SKILL.md`：义务段去掉「可读既有报告」，明确证据全部自采；反触发保持「不替代审计」
- [ ] 1.4 `SKILL.md` 与 `references/harvest-report.md`：产出改为「候选 + 证据 + 建议类型」，删「D/F 判据」独占表述或改为建议口径

## 2. ledger 承接判型

- [ ] 2.1 `references/ledger-standards.md`：`register` 义务补「最终判型（D → backlog / F → issues）」与「查重（同证据 / 同影响面合并）」
- [ ] 2.2 `SKILL.md` 义务段同步（判型不是 gate，只做写入分类）
- [ ] 2.3 `skills/_shared/references/ledger-contract.md`：交接缝补「harvest 产出候选 → ledger 判型登记」

## 3. 镜像与验证

- [ ] 3.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/` 两 skill 副本
- [ ] 3.2 `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_norms.py <仓库根>` 全绿
- [ ] 3.3 抽验：harvest 标准中无「读既有报告」字样；ledger 标准含「最终判型」「查重」两条
