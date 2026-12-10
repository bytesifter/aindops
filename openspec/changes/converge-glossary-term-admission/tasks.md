# Tasks

## 1. 词汇登记与消歧（F-192）

- [x] 1.1 实现：`AGENTS-glossary.md` §四 增限定词表（执行载体 / 承载形态 / 承接态 / 行为面 / 迭代载体，5 行 + 权威指针），并加「本地完整表述」导航注记
- [x] 1.2 实现：`safety-redlines.md` §三「选定一个通道」改「选定一种删除执行方式」，与「三条删除通道」分类分开
- [x] 1.3 实现：`readiness-standards.md` 的 `CARRIER` 括注改「应用运行物载体」并加与「执行载体」混用禁令

## 2. 文档表述收敛

- [x] 2.1 实现：`docs/architecture/system-model.md` §3 表列「承载形态」改「落点」，§2/§3 的「内部载体结构 / 内部载体」改「内部结构」；「承载形态」专指 §7 的 skill / entry / CLI
- [x] 2.2 实现：四个文件页脚「最后更新 / 版本」刷新

## 3. 快照、镜像与回归

- [x] 3.1 实现：`sync_core_snapshot.py` 再生 `safety-redlines.md` 快照；`local_copy_sync.py` 同步 `.dsh/`
- [x] 3.2 回归：`check_norms.py .` 0 error / 12 warning（未新增 advisory）；`sync_core_snapshot.py --check` / `check_skill_copy_sync.py` 0 不一致；`check_docs.py .` OK；BOM 0 处
- [x] 3.3 文档影响分析：改动在 `norms/core`、`norms/flow` 与 `docs/architecture`；无代码 / skill 行为改动；无下游迁移
