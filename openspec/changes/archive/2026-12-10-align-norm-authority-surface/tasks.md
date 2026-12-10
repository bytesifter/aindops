# Tasks

## 1. F-193 内容面 / host 结构单一权威

- [x] 1.1 实现：`closeout-orchestration.md` §三 声明「本表是内容面取值闭集与审计路由的唯一权威」，AGENTS-docs §1.8 保留单向声明指针
- [x] 1.2 实现：`AGENTS-docs.md` §1.8 的 host 内部结构四类落点改指 `agents-defaults.yaml` 的 `layout.dev_notes.host`，只留「每次动作一个子目录」豁免句

## 2. F-195 轻量通道单源与互斥消解

- [x] 2.1 实现：`AGENTS-workbench.md` §一 白名单 / 阈值 / 排除面取值改引 `admission.lightweight`，本节不复述数值；负向面补「不论规模均免 change」，阈值句改「其余改动」
- [x] 2.2 实现：`AGENTS-project.md` §5.3 轻量通道指针改为「流程口径 workbench §一 + 取值 defaults admission 段」

## 3. F-196 trigger 归属与 norm-authoring 去重

- [x] 3.1 实现：`agents-defaults.yaml` `triggers:` 段头补「机械投影、不构成第二权威」注记（根 §2.3 已声明唯一权威，正文不改）
- [x] 3.2 实现：`AGENTS-norm-authoring.md` §四 删除与 §六.2 重复的必填句，改指针 + 只留文件尾细则

## 4. 快照、镜像与回归

- [x] 4.1 实现：`sync_core_snapshot.py` 再生 `closeout-orchestration.md` 快照；`local_copy_sync.py` 同步 `.dsh/`
- [x] 4.2 回归：`check_norms.py .` 0 error（12 条既有 advisory 未新增）；`sync_core_snapshot.py --check` / `check_skill_copy_sync.py` 0 不一致；`check_bom_free` 0 处
- [x] 4.3 文档影响分析：改动全在 `norms/**` 与生成快照，`docs/` 无对应文档；无下游迁移
