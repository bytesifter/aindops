# Tasks

## 1. and-discard 改名

- [x] 1.1 `skills/and-discard/SKILL.md`：`seed 派生` → `分支派生`（description + 执行入口段）
- [x] 1.2 `skills/and-discard/references/discard-standards.md`：`--seed <分支>` → `--branch <分支>`；`seed 派生` → `分支派生`（§操作对象 / §丢失清单 / §回收拆分表 / §相关文件）

## 2. 共享模板

- [x] 2.1 `skills/_shared/templates/governance-report.md`：把 `seed 三对象` → `分支派生三对象`（含变更日志行按需要注明）

## 3. 副本同步与校验

- [x] 3.1 同步 `.opencode/skills/and-discard/**` 与 `.opencode/skills/_shared/templates/governance-report.md`（逐字一致）
- [x] 3.2 运行 `skills/_shared/tests/check_skill_copy_sync.py` 确认为绿
- [x] 3.3 全仓 grep 复核：`norms/ docs/ skills/` 中无「seed 身份词」残留（播种语义的 `seed` 动词 / `SEED_*` 保留）

## 4. 验收留痕

- [x] 4.1 在 change 内记录"身份词收敛"的 grep 证据（改前/改后）
