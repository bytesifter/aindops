# Design

## Context

见 `proposal.md - Why`。补设计所需现状（已核对 `D:/code/andops`）：

- **清理现状**：`cli/src/opencode.ts` 的 `pruneStale`（update 模式）只收集**顶层** stale 项——`.opencode/commands/` 中非源清单的 `and-*.md`、`.opencode/skills/` 中非源清单的 `and-*/` **目录**，以及源完全缺失时的整个 `_shared/`。`copyDir` 逐文件覆盖，不删多余项。故 `_shared/` 内部的单文件删除传不到副本。
- **运行时形态**：`cli/bin/and.js` `import("../dist/index.js")`，`cli/dist/*` 入库且即运行时；改 `src/` 必须 `npm run build` 并提交 `dist/`。
- **测试基座**：`cli/` 下无任何 `*.test.*`、无 test script。验证只能走 E2E 夹具（临时假 repo + 真跑 `and`）。
- **管理面事实**：`.opencode/skills/` 下 `and-*/` 与 `_shared/` 由 CLI 用 `copyDir` 全权写入，是源侧的完整副本；此外的兄弟目录（`openspec-*`、用户自建）不属 AndOps。

## Goals / Non-Goals

**Goals:**

- 让"源仓删除 `_shared/`（或 `and-*/`）内部任意文件/目录"能在下一次 `and update` 同步到副本。
- 消除模板里指向已删文件的悬空注释。

**Non-Goals:**

- 不改 init 首次部署语义、不改声明面键校验、不改 AGENTS.md / command 逻辑。
- 不引入 CLI 测试框架（本次以 E2E 夹具验证）。
- 不主动改写消费仓的既有声明面注释（`deployDeclaration` 只在文件缺失时落模板；已存在文件归项目）。

## Decisions

**D1 清理粒度：管理子树内递归**

把 `pruneStale` 从"顶层目录名比对"改为"管理子树内递归比对"：对每个受管顶层名（`and-*/` 与 `_shared/`），分别取源侧子树与目标侧子树的相对路径集合，目标侧独有者即 stale（文件与目录），收集后统一确认、删除，并清理清空后的父目录。

- 备选：维持目录级、仅对 `_shared/` 加"整目录 hash 比对" → 否决（仍漏单文件；且 `_shared` 与 `and-*` 本质同构，分开处理造成两套逻辑）。
- 备选：把目标侧 `.opencode/skills/` 整体镜像源 → 否决（会误删 `openspec-*` 等非受管兄弟）。

**D2 受管集合 = `and-*` 顶层目录 + `_shared`**

沿用现有命名空间边界，显式化："受管子树"为 `.opencode/skills/{and-*, _shared}` 与 `.opencode/commands/and-*.md`。子树内"源无即删"安全的**不变量**：这些子树由 CLI 全权拥有。子树外一律不碰。

**D3 生成物排除：`__pycache__` / `*.pyc`**

`copyDir` 与递归清理均跳过 `__pycache__` 目录与 `*.pyc` 文件。理由：这些是运行测试产生的派生物，源、副本各自的集合都会漂移；纳入管理面会产生无意义的"每轮都被当残留"噪声。

**D4 模板去悬空指针：删而非改指**

`cli/templates/andops.yaml.template` 删除"契约见 …deploy-contract.md"整句。理由：声明面是项目侧文件，不应承载契约指针；能力来源上一行已写明（标准入口 + `--help` + `check --json`）。备选"改指 `norms/AGENTS-deploy.md`"否决——norms 不随分发旅行，需二次指针解析，对项目文件不合适。

**D5 保留确认门禁**

递归清理沿用既有 `confirm(...)` 门禁：无 `--yes` 先列出将删项请求确认，未确认不删。递归化只扩大"将被列出"的集合，不改门禁语义。

**D6 重编入库**

改 `cli/src/opencode.ts` 后执行 `npm run build`，把 `cli/dist/*` 一并提交（运行时加载 dist）。

## Risks / Trade-offs

- **[风险] 递归删的误伤面扩大**：若有人在受管子树内放入非源手写文件，会被清理 → 缓解：受管子树由 CLI 全权拥有是既有前提，且清理遵守确认门禁；文档/规范已声明 `and-` 为保留命名空间。
- **[风险] 大小写不敏感文件系统**（Windows NTFS）下相对路径比对可能误判 → 缓解：以源侧真实条目名为准做精确比对；不做大小写折叠，保持与 `fs.readdir` 一致。
- **[风险] 空目录清理由递归删除派生**：删文件后父目录可能空 → 缓解：删除后自底向上清理空目录，仅限受管子树内。
- **[风险] 大子树性能**：递归遍历 `_shared/`（含 tests）开销小，可接受。
- **[跨仓时序]** 消费仓需重跑 `and update` 才生效 → 由 `myagent/cleanup-deploy-contract-residue` 承接。

## Migration Plan

1. 改 `pruneStale`（递归化）+ `copyDir`（排除生成物）→ 删模板与源仓声明面悬空注释 → `npm run build`。
2. 验证：E2E 夹具（假 repo 含 `cli/templates/AGENTS.md.template` + `skills/_shared/...` + `skills/and-x/SKILL.md`）→ `and init` 到临时目标 → 源侧删 `_shared` 内一文件 → `and update --yes` → 断言副本该文件消失、`openspec-*` 兄弟目录无损。
3. 回滚：`git revert`（文本 + 编译产物，无数据迁移）。
