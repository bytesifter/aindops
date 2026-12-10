# Tasks

## 1. 链接基址统一（F-178 / F-147）

- [x] 1.1 实现：跨目录 `../x` / `../../x` / `../../../x` 改写为仓根形态（`./norms` / `./docs` / `./skills` / `./AGENTS.md` / `./dev-notes` / `./articles`）
- [x] 1.2 实现：核心契约 skill 副本相对引用改写（`../tests/` / `../worktree_*.py` / `../templates/` / `../_shared/` → `./skills/_shared/...`）
- [x] 1.3 实现：失效路径修正（`mode-system.md` → `mode-system/README.md`；`application.md` → `deployment.md`）；`../SKILL.md` 改文字表述
- [x] 1.4 实现：`skills/aind-article-validate/SKILL.md` 引用统一仓根形态；skill version 0.4.4

## 2. 元数据、快照与复核

- [x] 2.1 实现：42 个规范文件页脚版本递进 + 最后更新 2026-12-10
- [x] 2.2 实现：`sync_core_snapshot.py` 再生 19 份核心快照；`local_copy_sync.py` 同步 `.dsh`
- [x] 2.3 复核：仓根引用 806 条 / **0 断裂**；剩余 `../` 仅两处「禁用相对路径」的散文说明
- [x] 2.4 回归：`check_norms.py .` 0 error / 12 advisory（未新增）；快照 / 副本同步 0 不一致；BOM 0 处
- [x] 2.5 文档影响分析：改动在 `norms/`、`skills/aind-*/SKILL.md` 与生成快照；`docs/` 内容未改；无下游迁移
