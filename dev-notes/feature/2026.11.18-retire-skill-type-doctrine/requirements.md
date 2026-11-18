# 迭代需求：2026.11.18-retire-skill-type-doctrine

- 分支：feature/retire-skill-type-doctrine
- 批次：2026.11.18

## 需求清单

- R-1 三处文档不再出现「类型属于 mode，不属于 skill」「类型与环属于 mode，不属于 skill」的否定句；`docs/technical/mode-system.md` §2 标题改为「skill 与 mode（包与格子）」。
- R-2 保留「skill = 一组 mode 的包」这一肯定句，并把 `norms/AGENTS-skill.md` 的禁则收窄为「[禁止] 给 skill 赋单一类型标签」，使 `SKILL_TYPE_LABELS` 断言仍有规范依据。
- R-3 17 份 `skills/*/SKILL.md` 抬头、`skills/_shared/references/mode-schema.md` 模板与 2 处 checker 夹具不再携带该句，`.dsh/skills` 镜像同步一致。
- R-4 全仓（排除 change / dev-notes / articles）`不属于 skill` 与 `类型属于` 零命中，四个守卫检查全绿。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 误导性最强（否定句把标注约定写成事实），且正被 D-06 当作裁决理由 |
| R-2 | P0 | 禁则删除会架空 checker 断言；必须与 R-1 同批落地 |
| R-3 | P1 | 抬头是 17 份文件的实际落点，不删即「半删除」 |
| R-4 | P1 | 零命中与守卫全绿是本轮唯一可机械验收的终态 |

## 判据摘要

- R-1：`git grep -n "不属于 skill"`（排除 change / dev-notes / articles）输出为空；`docs/technical/mode-system.md` 二级标题不再含「类型属于」。
- R-2：`norms/AGENTS-skill.md` 含「给 skill 赋**单一**类型标签」，且不含「把 skill 当作类型」；`check_skill_contracts.py` 仍报 0 处命中。
- R-3：`check_skill_copy_sync.py` 报「0 处不一致」；17 份 SKILL 抬头均为「**模式**（`profile` / `action` 选择）：」。
- R-4：`git grep -n "类型属于"` 输出为空（同排除面）；`check_skill_contracts` / `check_docs` / `check_norms` 全绿。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（本仓文档措辞，不涉分发契约） | 否 | 无 |
