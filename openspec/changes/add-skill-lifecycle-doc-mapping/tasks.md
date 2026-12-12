# Tasks

## 1. 映射行与说明区（唯一涉改文件 `norms/flow/AGENTS-docs-flow.md`）

- [ ] 1.1 §二 映射表新增「skill 新增/退役/重命名」行（内容 = design 裁决 A 原文：判断关键词 `"skill""新增""退役""重命名""SKILL.md"`；目标 = `docs/reference/skill-map.md` §3 加删行 + §5 计数 + `docs/reference/mode-matrix.md` §2 对应行；退役/重命名另登记 `norms/core/retired-names.yaml`，old→new、一行多新名允许）；验证：check_norms rc=0 且新行与既有十行同为 3 列结构
- [ ] 1.2 §二 规则说明区补三条配套句：①skill 行的 mode 清单投影以 `norms/core/AGENTS-skill.md:104` 唯一投影条款为准（mode 行只进 mode-matrix）；②不改 skill 集合的纯内部调整（mode 行修正、references 小改）按 :74 既有豁免声明处理，映射行不新设豁免通道；③退役 / 重命名的 retired-names 登记为硬义务、不在豁免范围；验证：check_norms rc=0 且三条句齐备
- [ ] 1.3 文件元数据 bump：「最后更新」改落地日期、「版本」1.1 → 1.2；验证：check_norms rc=0

## 2. 回归核对与豁免声明

- [ ] 2.1 守卫回归：check_norms rc=0（本 change 触碰面仅 norms/ 一文件纯 Markdown 规则行，check_skill_contracts / check_norm_map 等触碰面为零按「不适用」记录）；验证：rc=0 输出贴附迭代 test-reports
- [ ] 2.2 行文形态核对：关键词列为引号词列表（对齐 :59 形态）、目标列单行多目标串接（对齐 :65/:66 先例）、retired-names 措辞含「old→new，一行多新名允许」（对齐 `retired-names.yaml` :113-125 先例）；验证：逐项比对 design D2 形态清单
- [ ] 2.3 文档影响分析与豁免声明：本 change 不改 skill 集合（纯映射规则行），skill-map / mode-matrix 投影与 retired-names 本体零触碰——映射表对本 change 触碰面零命中，豁免声明落本行；验证：本行声明即验收

## Workflow follow-up

- 归档走 `aind-feature-qualify` → `aind-feature-admit` 主链；D-53 关闭注记交 admit 台账复核。
- 下轮 `aind-project-audit` 复审清单：映射表 skill 行存在性核对；下一个 skill 增删类迭代观察 propose / archive 两阶段映射命中。
