# Tasks

## 1. 对齐

- [x] 1.1 跑三条命令取当前事实：`skills/` 目录清单、`.dsh/skills/` 副本清单、`.dsh/.andops-manifest.json` skills 清单
- [x] 1.2 `docs/reference/skill-map.md` §3 目标表与 28 个目录逐名一致（改一处必须三面同步）
- [x] 1.3 五环图现状段按最终 skill 名更新（定义 / 实现 / 环境三张）；发布 / 运营留白段保留

## 2. 口径

- [x] 2.1 §4 占位区复核：只写能力，无 `and-` 目录名、无 `/` 命令形态、不计入 `mode-matrix`
- [x] 2.2 §5 命名与计数口径与 `norms/AGENTS-skill.md` §16/§88 一致（动作段动词、一 skill 一 mode）
- [x] 2.3 `docs/README.md` 四处登记复核（已在固化轮完成，不重复添加；如有漂移则修正）

## 3. 验证

- [x] 3.1 `check_docs.py` rc=0；`docs/README.md` 链接无死链
- [x] 3.2 语义对拍：skill-map 表行数 = `skills/` 目录数 = `.dsh/skills/` 目录数 = manifest 项数 = 28
- [x] 3.3 占位区与 `mode-matrix.md` 无交集（占位名不出现在矩阵）
