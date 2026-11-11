# Tasks

> 只做记录回填：把 `F-14` / `F-15` / `F-16` 登进问题表，并保持两处一致。不修其中任何一条。

## 1. 表回填

- [x] 1.1 在 `docs/roadmap.md` §7.1 表尾追加 `F-14` / `F-15` / `F-16` 三行（取值见 `design.md` D2），并把表头「状态快照」日期刷新为当次改动日；验证：`Select-String -Path docs/roadmap.md -Pattern '^\| F-\d\d'` 计数 = 16、每行 `|` 数 = 7（6 列），`F-14`/`F-15` 状态为 `待修`、`F-16` 为 `暂缓` 且去向含「复议触发点」
- [x] 1.2 刷新 `docs/roadmap.md` 尾部元数据：`版本` 1.1 → 1.2、`最后更新` 同步；验证：尾两字段存在且日期为本次改动日

## 2. 两处一致

- [x] 2.1 判定 `openspec/changes/record-known-issues` 是否已归档：未归档 → 同步其 `design.md` D2 表至 16 行（只追加同三行，不改列语义）；已归档 → 反之只在 `docs/roadmap.md` 表内加注记「首版设计记录已随归档冻结」；验证：判定与处置在提交信息中留痕
- [x] 2.2 交叉自检：`docs/roadmap.md` §7.1 与 `design.md` D2（或注记）的 `F-xx` 编号、状态、去向三列逐行一致；验证：两处行数相同且逐行取值无差异

## 3. 守卫与迭代

- [ ] 3.1 守卫四项退出 0：`check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_verification_pipeline.py`；验证：四条退出码均为 0
- [ ] 3.2 迭代声明与门禁：在 `dev-notes/feature/2026.11.11-record-known-issues/README.md` 的 `change 清单` 追加 `backfill-known-issues`，重跑门禁；因树变更导致指纹变化，静态检查证据 [必须] 重新产出（经目标机入口 `test --layer static`）；验证：`worktree_merge_check.py --dir . --iteration 2026.11.11-record-known-issues --profile delivery` 输出 `allowed=true` 且 `per_check.shell-syntax=pass`
