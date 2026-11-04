# Proposal

## Why

语言规范在**内容面**基本齐备（6 门语言各有代码/测试小节），但**机制面**有四处"声明存在、执行点缺失或口径相反"，使同一件事在 6 门语言上形态各异：

1. **静态检查全链路没有执行点。** `norms/AGENTS-test.md` §4.2 把 ruff / mypy 的执行位置定成「改为 CI 兜底」，但仓内既无 CI 定义（`.github` / `.gitlab-ci.yml` / `azure-pipelines.yml` 均不存在），收口门禁（`skills/_shared/worktree_merge_check.py`）也不执行任何 lint。于是 §3.1 的 ESLint / Prettier、§3.5 的 mypy strict、§3.6 的 golangci-lint 全都没有运行点。这条不是"缺内容"，而是**规范把执行点挂在一个不存在的实体上**，违反本体系 `./AGENTS.md` §六.6「未核实的事实性判断不得作为规则」。
   同时 andops 自身已经用「`pytest` 薄封装 + unit 载体」绕过了它——`deploy/deploy.sh` 的 `UNIT_PY_SCRIPT` 在 ns 内 Job 跑 `pytest skills/_shared/tests`，把 `check_norms.py` 这类静态检查当作测试用例执行。**但这是未写进规范的例外**：规范说静态属性禁止作断言对象，实践却在这样做，且只对 andops 自己成立，目标项目没有对应契约。

2. **测试目录模型少一维。** 义务计量已是「单位 × 层」（`test_units`，§1.1），而目录规则仍是「项目 × 层」（§二 + `agents-defaults.yaml` 的 `layout.test` = 一棵 `tests/{unit,systest,e2e}`）。5 个单位共用一个 `tests/unit/` 物理上不成立：Go 的 `_test.go` 必须与包同目录（语言机制强制，无法改实践）；TS 生态默认共置；Python 包内 `tests/`。结果是 §五 三条「落 `tests/unit/`」的句子与**全部**实践相反。

3. **包管理器与测试运行器被压成一件事。** §3.1「工具链统一 Bun（禁止 npm / pnpm / yarn）」是一条正确的包管理器规则，但 §五 把它延伸成「测试框架遵循 Bun 原生（`bun test`）」。`.vue` 单文件组件上 `bun test` 没有路径（`oven-sh/bun#5967` 未实现，SFC 需经 Vite 插件管线编译），实践用 vitest，且必须写成 `bun run test` 才不会撞 bun 内置 runner。

4. **「junit 从哪来」整格缺失。** 每门语言的证据适配方式不同，其中两种**要求项目仓额外加东西**：go 靠宿主侧 `gotest_junit.py` 转换（项目仓新增文件），java 靠项目侧 Gradle 开 `reports.junitXml`。`evidence.py` 对 junit 缺失判 `fail`（不是 `not_executed`），所以这一格不写进规范，第一个 Java 项目一落地就是假红。

另有第五处较轻的：`agents-defaults.yaml` 的 6 个 `toolchain.*` 版本值**无任何引用点**，与项目声明并存却不写明谁优先。

**为什么现在**：go 栈的欠账已让 gateway 卡在 `allowed=false`；这批机制缺口若不在逐语言补内容之前收口，后面每一门语言都要把这四处重讲一遍。

## What Changes

- **`norms/AGENTS-test.md` 新增 §4.4「静态检查（独立于测试层）」**：定义检查这一类证据的对象边界（源码静态属性，不是运行时行为断言）、执行载体（复用所属单位的 `carrier`，测同一份源码）、产物形态（`checks/<name>.json`，含 rc 与代码树指纹，**不并入** junit 的 `counts`）、与测试层的分工。
- **`norms/AGENTS-test.md` §二 + `norms/agents-defaults.yaml` 的 `layout.test`**：目录模型由「项目 × 层」改为「单位 × 层」，并写入三级落点优先序（① 语言机制强制共置 → ② 生态默认共置 → ③ 单位根 `tests/<层>/`）；删除 §五 三条与本模型冲突的目录句。
- **`norms/AGENTS-test.md` §五**：把「包管理器」与「测试运行器」分家；TypeScript 行由 `bun test` 改为 vitest（并保留 Bun 作为包管理器）；新增「证据适配」列（`native` / `converter:<文件>` / `project-config`）。
- **`norms/AGENTS-code.md` §三**：每门语言补「静态检查工具 + 命令」（供项目声明取用，不写"CI"）；六节各加一句 `toolchain.*` 兜底接线（版本以项目声明为准，未声明取默认）。
- **`norms/AGENTS-deploy.md` §10.1**：在 `test_units` 旁新增 `static_checks` 声明（每项 `name` + `cmd` + `unit`；`unit` 决定复用哪个载体）。
- **`skills/_shared/worktree_merge_check.py`**：`judge()` 新增 `per_check` 维度——声明了但证据缺失 → `not_executed`（阻断）；证据 rc ≠ 0 → `fail`（阻断）；**声明键缺失 → 只进 `notes`，不阻断**（沿用 `test_units` 的退化先例，不给暂无执行点的项目制造红）。
- **`deploy/deploy.sh` + `deploy/project.yaml`**：andops 自己成为首个消费者——载体脚本按声明执行检查、产物落 `/out/checks/`；声明一条零配置的 `bash -n` 语法检查，使机制在本次变更内被真实走通（避免"只定义不消费"的未验证绿）。
- **`norms/AGENTS-openspec.md`** 第 22 行的目录示例同步为新模型。

**不做**（留给后续变更）：供给层栈清单数据化（5 处枚举 → 一行数据）、`stack` 进 `test_units`、建 go 栈、java 栈待启用、逐语言的其余内容补缺（Java 格式化工具 / Java junitXml 义务 / Spring 版本矩阵 / ruff 入 §3.5）、myagent 侧 `run-layer.sh` 与声明实现。

**BREAKING**：无。`static_checks` 缺键不阻断；已有测试证据无需重产。

## Capabilities

### New Capabilities

（无。本仓按 `./AGENTS.md` §六.9 不设能力 spec 目录，纯规范与门禁口径变更，`.openspec.yaml` 置 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- **规范**：`norms/AGENTS-test.md`、`norms/AGENTS-code.md`、`norms/AGENTS-deploy.md`、`norms/AGENTS-openspec.md`、`norms/agents-defaults.yaml`。
- **工具**：`skills/_shared/worktree_merge_check.py` 及其 `tests/test_worktree_merge_check.py`。
- **部署域**：`deploy/deploy.sh`（Job 容器脚本）、`deploy/project.yaml`（新增声明键）。
- **下游项目**：目标项目（myagent 等）在本变更归档后**不会**因未声明 `static_checks` 被阻断（走 `notes`）；启用静态检查需各自变更补声明与载体执行。
- **风险**：`deploy.sh` 的 Job 脚本改动会影响 andops 自身 unit / systest 证据的产出路径，需重跑三层验证；`layout.test` 语义变化会让 §五 三条目录句与 `AGENTS-openspec.md` 示例同时被改，需一并提交以免规范自相矛盾。
