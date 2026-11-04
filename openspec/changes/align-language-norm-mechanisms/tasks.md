# Tasks

## 1. 测试计划与目录模型

- [x] 1.1 新建 `dev-notes/test-plans/align-language-norm-mechanisms/README.md`：写机器读表态段（` ```test-stances `）三层表态，`systest` / `e2e` 若判 `not_needed` 必须带非空 `reason`（纯规范与门禁判定变更、无部署行为变化），并写决策摘要。验证：`python skills/_shared/worktree_merge_check.py --dir . --change align-language-norm-mechanisms` 输出 `plan_source` 非 null，且 `per_layer` 三层都有取值（无 `null`）。
- [x] 1.2 改 `norms/agents-defaults.yaml` 的 `layout.test`：标题改为「单位内测试目录（无 ① ② 约束时的默认）」，树保持 `tests/{unit,systest,e2e}`，并在注释里写三级落点优先序（语言机制强制共置 → 生态默认共置 → 单位根 `tests/<层>/`）。验证：`python skills/_shared/tests/check_norms.py .` errors=0 且 warnings 不增加；`grep -n "单位内" norms/agents-defaults.yaml` 命中。
- [x] 1.3 改 `norms/AGENTS-test.md` §二：目录规则由「项目 × 层」改为「单位 × 层」+ 三级优先序，并写明「存量项目无需搬迁，仅新代码遵循」（目录是默认值不是强制，证据寻址只依赖指纹）。验证：§二 不再出现「测试代码直接写入 `tests/` 对应层级目录」这类项目级表述；`check_norms.py .` errors=0。
- [x] 1.4 改 `norms/AGENTS-test.md` §五 三条冲突的目录句（Vue `tests/unit/`、Python `tests/unit/`、Spring `tests/systest/`）：改为对齐 1.3 的三级口径（Go 行补一句「`_test.go` 必须与包同目录」）。验证：`grep -n "落 \`tests/" norms/AGENTS-test.md` 无输出；`check_norms.py .` errors=0。
- [x] 1.5 改 `norms/AGENTS-openspec.md` §二 的目录示例行（`tests/unit/user-auth.test.ts`）：改为共置形态并保持示例简短。验证：`grep -n "tests/unit/user-auth.test.ts" norms/AGENTS-openspec.md` 无输出；`check_norms.py .` errors=0。

## 2. 概念分家与版本接线

- [x] 2.1 改 `norms/AGENTS-code.md` §3.1：「工具链统一 Bun」→「**包管理器**统一 Bun（[禁止] npm / pnpm / yarn）」，并加一句「Bun 指包管理器与运行时；测试运行器见 `./norms/AGENTS-test.md` §五，两者独立」。验证：`grep -n "包管理器统一 Bun" norms/AGENTS-code.md` 命中，且同一行组内不含「测试框架」字样。
- [x] 2.2 改 `norms/AGENTS-test.md` §五 TypeScript 行：测试运行器改 vitest，并注明「以 Bun 作包管理器时须写 `bun run test`，`bun test` 会命中 Bun 内置 runner」。验证：§五 表格 TypeScript 行含 `vitest` 且含 `bun run test`；`grep -n "bun test" norms/AGENTS-test.md` 仅命中该备注句。
- [x] 2.3 给 `norms/AGENTS-test.md` §五 表格新增「证据适配」列，六行按值域填 `native` / `converter:<相对路径>` / `project-config`（Java 行写明 Gradle `reports.junitXml`；Go 行写明转换器路径）。验证：表格六行该列均非空；`check_norms.py .` errors=0。
- [x] 2.4 给 `norms/AGENTS-code.md` §三 六个小节各加一句版本接线：「语言 / 运行时版本以项目声明文件为准（`go.mod` / `pyproject.toml` / `package.json` / `build.gradle*`）；未声明时取 `./norms/agents-defaults.yaml` 的 `toolchain.<lang>`」。验证：`grep -c "toolchain\." norms/AGENTS-code.md` ≥ 6；`check_norms.py .` errors=0。

## 3. 静态检查：规范与声明面

- [x] 3.1 在 `norms/AGENTS-test.md` 新增 §4.4「静态检查（独立于测试层）」：写对象边界（源码静态属性，不是运行时行为断言）、执行载体（复用所属单位的 `carrier`、同一份源码）、产物形态（`checks/<name>.json`，含 rc 与代码树指纹，**不并入** junit 的 `counts`）、与测试层的分工、以及「`cmd` 由项目自选，规范只给推荐命令（见 `./norms/AGENTS-code.md` §三）」。验证：`check_norms.py .` errors=0；§4.4 存在且被 §4.2 指针引用。
- [x] 3.2 改 `norms/AGENTS-test.md` §4.2 那句「原 pre-commit 中的 ruff、mypy 等改为 CI 兜底」：删掉「CI」这个不存在的执行点，改为指向 §4.4。验证：`grep -n "CI 兜底" norms/AGENTS-test.md` 无输出；`grep -n "§4.4" norms/AGENTS-test.md` 命中。
- [x] 3.3 给 `norms/AGENTS-code.md` §三 每门语言补「静态检查工具 + 推荐命令」（TS/Vue：eslint + prettier；Java：spotless 或 google-java-format；Python：ruff + mypy；Go：golangci-lint；Spring 继承 Java）。验证：六节每节至少一行含工具名；`check_norms.py .` errors=0。
- [x] 3.4 给 `norms/AGENTS-deploy.md` §10.1 补 `static_checks` 声明 schema：位置（`test_units` 之后）、形状（受限解析、两空格平铺、未知键 fail-closed）、`unit` 必填且须存在于 `test_units`、`cmd` 工作目录恒为 `/work`、`[]` 与缺键的语义差。验证：§10.1 含 `static_checks` 段且写明三条语义；`check_norms.py .` errors=0。

## 4. 静态检查：门禁判定

- [x] 4.1 先写用例：`skills/_shared/tests/test_worktree_merge_check.py` 新增五类断言——① 合法声明 + 证据 `rc=0` → `per_check[name]=pass`、`allowed` 不变；② 声明了但证据缺失 → `not_executed` 且 `allowed=false`；③ 证据 `rc≠0` → `fail` 且 `allowed=false`；④ 声明键缺失 → 只出现在 `notes`、`allowed` 仍为 true；⑤ 畸形（未知键 / `unit` 引用不存在的单位 / 折叠标量）→ fail-closed 且报行号。验证：`pytest skills/_shared/tests/test_worktree_merge_check.py -k static -q` 出现失败（红灯，判定未实现）。
- [x] 4.2 实现 `skills/_shared/worktree_merge_check.py`：新增 `static_checks_of(dirpath)` 受限解析（与 `test_units_of` 同风格、同 fail-closed 语义）与 `checks_status()` 证据读取（复用 `code_fingerprint` 做新鲜度），在 `judge()` 返回值新增 `per_check`，声明有证据缺 → 进 `reasons`（`not_executed`），rc≠0 → 进 `reasons`（`fail`），键缺失 → 进 `notes`。验证：`pytest skills/_shared/tests/test_worktree_merge_check.py -k static -q` 全绿。
- [x] 4.3 全量回归门禁用例，确认既有语义零改动（`per_layer` / `task_completeness` / `evidence_source` / `plan_source` 字段与判定不变）。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿，用例数不少于改动前。

## 5. 静态检查：andops 自身成为首个消费者

- [x] 5.1 在 `deploy/project.yaml` 的 `test_units` 之后新增 `static_checks:`，声明一条零配置检查（`name: shell-syntax`、`unit: andops`、`cmd: bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh`；原拟的 `scripts/*.sh` 在本仓不存在，改为覆盖本仓实际存在的 18 个 shell 脚本——`scripts/` 目录缺失会让 glob 不命中、`bash -n` 收到字面量而失败）。验证：门禁解析通过（`python skills/_shared/worktree_merge_check.py --dir . --change align-language-norm-mechanisms` 不报声明面损坏）。
- [x] 5.2 改 `deploy/deploy.sh` 的容器脚本（新增分支，不改写既有 pytest 行）：按声明的 `static_checks` 逐条在 `/work` 下以 `bash -c` 执行，结果写 `/out/checks/<name>.json`（`{name, unit, cmd, rc, ts}`），全部执行完仍以 0 退出（判定归收集方）。验证：Job 跑完后 `/out/checks/shell-syntax.json` 存在且 `rc` 为 0；原 `junit.xml` 与 `rc.txt` 产出不变。
- [x] 5.3 打通证据落点：收集方把 `/out/checks/*.json` 落到 `dev-notes/test-reports/<feature>/latest/checks/<name>.json` 并补 `fingerprint`（与层证据同一 `code_fingerprint`）。验证：证据目录存在 `latest/checks/shell-syntax.json`，其 `fingerprint` 与当前代码树指纹一致。
- [x] 5.4 重跑 andops 自身三层证据并确认门禁放行。验证：`python skills/_shared/worktree_merge_check.py --dir . --change align-language-norm-mechanisms` 输出 `allowed: true`、`per_check.shell-syntax = pass`。

## 6. 集成验证

- [x] 6.1 体系守卫全绿。验证：`python skills/_shared/tests/check_norms.py .` errors=0、`python skills/_shared/tests/check_skill_contracts.py` 退出码 0、`python -m pytest skills/_shared/tests -q` 全绿。
- [x] 6.2 反向验证 D2（声明驱动而非缺失驱动）。验证：临时移除 `static_checks` 段后跑门禁，`allowed` 仍为 true 且 `notes` 含「未声明静态检查」；恢复后 `per_check` 重新出现。
- [x] 6.3 规范自洽抽查：`norms/AGENTS-test.md` §二 / §4.4 / §五 三处对「单位 × 层」「静态检查不是测试层」表述一致，无相互矛盾的目录句或证据口径。验证：`python skills/_shared/tests/check_norms.py .` errors=0 且 warnings 不增加；`grep -n "tests/unit/" norms/*.md` 仅剩合规示例。
- [x] 6.4 变更校验。验证：`openspec validate align-language-norm-mechanisms --strict` 通过。

## Workflow follow-up

- 归档前核对 `openspec/config.yaml` 的 `context` 目录结构描述与现状一致（本变更不改目录结构，预期无改动）。
- 归档后把「逐语言内容补缺（Java 格式化工具 / Java junitXml 义务 / Spring 版本矩阵 / ruff 入 §3.5）」与「供给层栈数据化 + go 栈」分别作为后续变更提出。
- 归档后通知目标项目（myagent）在本变更契约下补 `static_checks` 声明与载体执行，属其自身变更范围。
