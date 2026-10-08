# Tasks

## 1. 规范改写（AGENTS-deploy + glossary）

- [x] 1.1 改写 `norms/AGENTS-deploy.md §四`：章节名"git 级身份与 seed" → "git 级身份与分支"；8 条中 `--seed` → `--branch`、`seed` → `分支`；把"派生三对象同生共死"降为一句陈述；**保留**"目标机工作树路径为 `分支` 的纯函数"不变式（验证：§四 全文不再出现部署把手 `seed`，且纯函数不变式仍在）
- [x] 1.2 改写 §三（provision/recycle/清单三处）、§五（目标机目录 `~/.andops/worktrees/<project>/<分支>`）、§六（共享值"env 名 · 分支"）、§八（清理归属）（验证：§三/§五/§六/§八 不再出现部署把手 `seed`）
- [x] 1.3 更新 `norms/AGENTS-glossary.md` 两条——"部署接口规范"（seed 派生 → 分支派生）与"seed 派生三对象"条目名与释义（验证：glossary 中该两条已改名且无部署把手 `seed`）

## 2. skill 行为标准与 SKILL.md（三件套）

- [x] 2.1 `skills/and-qualify/references/verify-standards.md`：§三 step 5、§五 共 3 处 `--seed` → `--branch`、`seed` → `分支`（验证：该文件无部署把手 `seed`）
- [x] 2.2 `skills/and-admit/references/integration-standards.md`：§四 两处 `recycle --seed` / `seed 三派生对象` 改写（验证：该文件无部署把手 `seed`）
- [x] 2.3 `skills/and-tidy/references/governance-standards.md`：§四 一处 `recycle --seed` 改写（验证：该文件无部署把手 `seed`）
- [x] 2.4 三个 `SKILL.md`（and-qualify / and-admit / and-tidy）中的指针句措辞（验证：三个 SKILL.md 无部署把手 `seed`）

## 3. 团队文档

- [x] 3.1 `docs/ops-skills-manual.md`：约 8 处 `--seed` / "seed 三派生对象" / "seed 派生对象" 改写（验证：该文件无部署把手 `seed`）
- [x] 3.2 `docs/process-vision.md`：2 处 "git 级身份与 seed" / "按 seed 建目标机工作树" 改写（验证：该文件无部署把手 `seed`）

## 4. 副本同步与全仓自测

- [x] 4.1 同步分发副本 `.opencode/skills/*`（经 `and update` 或按 CLI 既有机制）（验证：`skills/` 源与 `.opencode/skills/` 副本对同一文件内容一致）
- [x] 4.2 全仓自测：搜索**部署把手** `seed` 确认非 archive 区无残留——需区分同形词：`SEED_DEFAULTS` / `SEED_MODEL` / `seed.sql` / "播种"是**应用域**语义，不属本次范围（验证：`seed` 命中仅落在 archive/历史 或 `SEED_*`/`seed.sql`/播种语义处；本次补正：根 `AGENTS.md` 路由表与 `skills/_shared/templates/*` 亦含把手，已一并改写）
- [x] 4.3 登记外仓承接项到迭代文档（`dev-notes/requirements/`）：入口 `--seed` → `--branch`、目标机工作树路径为分支纯函数（验证：承接项已记录且标明归属 `myagent` 外仓）
