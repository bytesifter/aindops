# Design

## Context

见 `proposal.md` - Why。这里只补设计所需的事实：

- **义务模型已经是「单位 × 层」**：`deploy/project.yaml` 的 `test_units` 每项 `name` + `layers` + `carrier`，由 `skills/_shared/worktree_merge_check.py` 的受限解析器读取（未知键 fail-closed），门禁按此对账。
- **证据模型是「指纹 + 层/单位目录」**：`dev-notes/test-reports/<feature>/latest/<层>/<单位>/`，`FINGERPRINT_EXCLUDES` 只排除证据目录自身，所以改规范正文会让旧证据 `stale`。
- **执行载体只有三值**：`local` / `in-image` / `shared-runner`（`AGENTS-deploy.md` §10.1），`carrier` 只描述执行环境，与语言解耦。
- **andops 已有静态检查的隐性实现**：`deploy/deploy.sh` 的 `UNIT_PY_SCRIPT` 在 ns 内 Job 里跑 `pytest skills/_shared/tests`，`test_check_norms.py` 等薄封装把静态检查裹成用例。产出走 junit，与行为测试混在同一个 `counts` 里。
- **门禁的返回结构**：`judge()` 返回 `allowed` / `reasons` / `notes` / `per_layer` / `task_completeness` / `evidence_source` / `plan_source`；`allowed = len(reasons) == 0`，`notes` 不参与判定。

## Goals / Non-Goals

**Goals**

- 让「静态检查」在体系里有**唯一的合法执行点**，且不新增层、不新增载体、不要求宿主机装项目工具链。
- 让测试目录规则与 `test_units` 的「单位 × 层」模型同构，且能容纳语言机制强制的共置。
- 让「包管理器 / 测试运行器 / 版本源」成为三个可独立判定的决策，而不是一句话里的三件事。
- 让「junit 从哪来」成为每一门语言必须回答的一格，且两种需要项目侧配合的方式被显式标注。

**Non-Goals**

- 不改任何 `toolchain.*` 的**值**（已确认兜底默认语义，值不动）。
- 不把 andops 现有的 `check_*.py` 薄封装从 unit 层迁移出去（迁移会作废已产出的证据，收益低于代价；记为后续）。
- 不给任何项目新增 lint 工具配置（andops 的首个检查选零配置项，见 D8）。
- 不做供给层栈数据化、不建 go / java 栈、不改 myagent 侧脚本。

## Decisions

### D1 静态检查复用所属单位的 `carrier`，不新增层

**选择**：`static_checks` 每项绑定一个 `test_units` 里已存在的单位；执行时复用该单位的 `carrier` 与同一份源码树（`/work`），产物落独立目录。

**为什么不是别的四选一**：

| 候选 | 否决理由 |
|---|---|
| 新增第四层 `lint` | 破三层语义（层按替身边界定义，`lint` 没有替身边界），所有 skill / 门禁 / 计划模板都要改 |
| 放 CI | 不存在（仓内零 workflow） |
| 门禁在宿主机直接跑 | 宿主机只有 git + python3；跑 ruff / eslint / golangci 要求宿主机装全套项目工具链，与「执行机薄基线」方向相反，且把门禁变成机器相关 |
| 裹成 pytest 用例 | 静态属性会成为断言对象（`AGENTS-test.md` §一 明文禁止），且污染 `counts` 五桶 |

**为什么复用 carrier 是对的**：`carrier` 的语义本来就是「用哪套环境跑」，与「跑什么」无关。检查需要的是**工具链齐备的环境 + 被测源码**，这正是 `shared-runner` 提供的两样东西。同理 `local` 单位在目标机本机跑检查也成立。

### D2 声明驱动：缺键只进 `notes`，不阻断

**选择**：`static_checks` 键缺失 → `notes` 记一条「未声明静态检查」，`allowed` 不受影响；键存在且声明了检查 → 证据缺失判 `not_executed`、rc≠0 判 `fail`，两者都阻断。

**两条先例**：

1. `test_units` 未声明 → 退化为「整项目一个单位」，不阻断（`AGENTS-test.md` §1.1）。
2. 机器就绪按**本机声明**对账，不按已知全集对账（`check.sh` 的教训）。

**替代方案**：缺键判 `not_executed` 阻断。否决——那会在本变更归档的瞬间让所有未改造的项目变红，重演 go 栈那种「需求未到、供给未到，先红」的局面，而这次的缺口连一个等待中的消费者都没有。

**已知代价**：牙齿来自「声明之后」，不来自「未声明」。补偿手段是两个：规范写 `[必须]` 声明（可为空列表），以及 andops 自己成为第一个声明者。此弱点记录在 Risks。

### D3 检查证据独立成文件，不并入 junit 的 `counts`

**选择**：`dev-notes/test-reports/<feature>/latest/checks/<name>.json`，字段 `{name, unit, cmd, rc, fingerprint, ts}`；寻址与新鲜度复用现有 `code_fingerprint`。

**为什么**：`counts{cases,passed,failed,errors,skipped,not_executed}` 的语义是「测试用例五桶」。把 lint 结果并进去，`17/21` 这类数字立刻失去意义——无法区分「行为测试通过」与「没有语法错误」。

**替代方案**：并进 `summary.json` 的新键（否决：`summary` 是层粒度，检查不是层）；塞进 junit 的 `<system-out>`（否决：语义不可机械解析）。

### D4 目录模型改为「单位 × 层 + 三级落点优先序」

**选择**：`AGENTS-test.md` §二 与 `layout.test` 统一表述为——

1. **语言机制强制共置**：Go 的 `_test.go` 必须与包同目录（编译单位即包）。
2. **生态默认共置**：TypeScript `*.test.ts` 与源同目录；Python `<package>/tests/`。
3. **其余**：单位根 `tests/<层>/`。

`layout.test` 的树保留，但标题改为「单位内测试目录（无 ① ② 约束时的默认）」。

**为什么不改成「每语言 layout 各带测试目录」**：测试主题的单一权威是 `AGENTS-test.md`（§六.7），把测试目录拆进 5 个语言 layout 会造出第二处权威。

**为什么不要求 `tests/unit/` 唯一**：Go 不可行；且 5 个单位共享一个目录在物理上不成立——`test_units` 已经是多单位模型。

### D5 「包管理器 / 测试运行器 / 版本源」三事分家

**选择**：

- `AGENTS-code.md` §3.1 的措辞由「工具链统一 Bun」改为「**包管理器**统一 Bun（禁止 npm / pnpm / yarn）」——一词之差，去掉歧义源。
- `AGENTS-test.md` §五 TypeScript 行改为：测试运行器 vitest；并注明「用 Bun 作包管理器时须写 `bun run test`，`bun test` 会命中 Bun 内置 runner」。
- 版本源：§三 六节各加一句「语言/运行时版本以项目声明文件为准；未声明取 `agents-defaults.yaml` 的 `toolchain.<lang>`」。

**依据**：`.vue` SFC 需经 Vite 插件管线编译，`bun test` 无此路径（`oven-sh/bun#5967` 未实现）；Vitest 官方文档专门警告 `bun test` 与 `bun run test` 的撞名。实践（`console/package.json` + `bunx vitest run`）已经是正确分层。

**替代方案**：把实践改回 `bun test`。否决——先要 `console` 里 5 个测 SFC 的用例能跑，而这条路不存在。

### D6 「证据适配」作为 §五 表格的新增列

**选择**：不新开小节，在语言专项表加一列，值域三值：`native` / `converter:<仓内相对路径>` / `project-config`（须写明配置项）。

**为什么**：选框架与出证据是同一个决策的两半，分开写必然漂移（现在就漂了）。

**为什么 `project-config` 必须显式**：`evidence.py` 对 junit 缺失判 `fail`。Java 的 junitXml 是项目侧 Gradle 的配置义务，镜像管不着；不写进规范，第一个 Java 项目拿到的是假红。

### D7 `static_checks` 的 schema 形状

```yaml
static_checks:
  - name: shell-syntax
    unit: andops
    cmd: bash -n scripts/*.sh
```

- 位置：`deploy/project.yaml` 顶层，紧随 `test_units`。
- 形状：与 `test_units` 同一受限解析器（两空格平铺、无锚点 / 流式 / 折叠；未知键 fail-closed）。
- `unit` 必填，且必须存在于 `test_units`（引用不存在的单位 = 声明面损坏，fail-closed）。它表示「用哪个载体跑」，**不表示检查哪个目录**——`cmd` 的工作目录恒为 `/work`（整棵源码树）。
- `cmd` 在容器内以 `bash -c` 执行，仅凭 rc 判定，不解析 stdout。
- `static_checks: []` = 显式无检查（放行）；键缺失 = 未表态（notes）。

**替代方案**：把 `checks` 作为 `test_units` 每项的子键。否决——单位与检查是多对一，且会让「一条检查只绑一个载体」这个约束变得不直观。

### D8 andops 自己成为首个消费者，且首个检查选零配置项

**选择**：`deploy/project.yaml` 声明一条 `bash -n` 语法检查（绑 unit `andops`，载体 `shared-runner`），`deploy/deploy.sh` 的容器脚本按声明执行并落 `/out/checks/`。

**为什么不用 ruff 当首个消费者**：andops 没有 `pyproject.toml` / ruff 配置，引入会带出未知规模的存量告警，把一次规范变更变成代码清理。`bash -n` 的价值不在覆盖率，而在**把「声明 → 载体执行 → 证据 → 门禁判定」这条链路在本次变更内真实走通**，避免又一次「只定义不消费的未验证绿」。

## Risks / Trade-offs

- **[改 `deploy.sh` 的 Job 脚本会影响 andops 自身 unit / systest 证据]** → 新增分支而非改写既有 pytest 行；改完重跑三层并重产证据。
- **[缺键不阻断 → 可能永远没人声明]** → 规范 `[必须]` + andops 首个消费者 + 列入审计口径；本变更不假装它已经解决。
- **[`layout.test` 语义变化让人误以为要搬测试]** → 目录是默认值不是强制；证据寻址只依赖指纹，不需重产；在 §二 写明「存量项目无需搬迁，仅新代码遵循」。
- **[§五 改 vitest 后 §3.1 的 Bun 措辞仍在，读者可能再次混淆]** → 两处在同一任务内改完，§3.1 明确限定为「包管理器」。
- **[`static_checks` fail-closed 解析与 andops 自身声明耦合]** → andops 的 `project.yaml` 与解析器在同一变更内改完；解析器用例覆盖「引用不存在的 unit」「未知键」「折叠标量」三类畸形。
- **[`bash -n` 首个消费者价值偏低，可能被读成"静态检查就是语法检查"]** → 在 §4.4 明确 `cmd` 是项目自选工具，规范只给**推荐命令**（§三）。

## Migration Plan

1. 规范层：`AGENTS-test.md`（§二 / §五 / 新增 §4.4）、`AGENTS-code.md`（§三 六节）、`AGENTS-deploy.md`（§10.1）、`AGENTS-openspec.md`（§二 示例）、`agents-defaults.yaml`（`layout.test`）。
2. 判定层：`worktree_merge_check.py` 新增 `static_checks_of()` 与 `per_check` 维度 + 用例（先红后绿）。
3. 执行层：`deploy/deploy.sh` 容器脚本 + `deploy/project.yaml` 声明。
4. 验证：`pytest skills/_shared/tests -q`、`openspec validate --all`、andops 自身三层证据重产、门禁 `allowed` 恢复 true。
5. 回滚：删 `static_checks` 声明即退回旧行为（门禁走 notes）；`per_check` 维度可独立 revert；规范改动无运行时依赖。

## Open Questions

- 目标项目启用静态检查时，是「一项目一条聚合命令」还是「一语言一条」——不影响本变更的契约，留给各项目的内容变更。
- andops 是否引入 ruff 配置（会带出存量告警清理）——不影响契约，可后置。
