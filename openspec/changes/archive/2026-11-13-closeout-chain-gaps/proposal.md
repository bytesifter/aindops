# Proposal：closeout-chain-gaps

## Why

准出 / 准入（`and-feature-qualify` + `and-feature-admit`）是主干交付的必经链路，但这条链路上目前有七处缺口：一处会让准入**结构性必挂**，一处让远端分支**只增不减**（实测 `origin/feature/*` 113 条），其余四处让判定口径、执行通道、能力边界与审计编排彼此脱节。它们不是单点 bug，而是同一条链路的坐标系问题——**评估对象、内容类型、执行载体、skill 职能**都没有统一。

本 change 先把七条**逐条核验**并记账（含证据与判定），再给出修复顺序与设计取向；修复本身按 tasks 分组、逐条独立可交付。

## 七条缺口（已核验）

| # | 缺口 | 判定 | 证据 |
|---|---|---|---|
| 1 | 门禁评估对象是 **worktree** 而非 **ref**，admit 在 master 上评估 feature 分支必然空集 | **成立（结构性，本次 `iteration-as-declared-unit` 引入）** | `worktree_merge_check.py --dir D:\code\andops --branch feature/add-dsh-target` → `carried: []`、`iterations: []`、`docs_triad.requirements: missing`、`allowed: false` |
| 2 | 无「内容类型 → 审计 skill」路由（文章迭代未调用 `and-article-validate`） | 成立 | `and-feature-qualify/SKILL.md` + `and-feature-admit/SKILL.md` 中 `article-validate` 命中 **0** |
| 3 | 同上，规范 / 设计 / 实现 / 上游审计同样未挂接 | 成立 | 两个 `SKILL.md` 中 `norm-audit` / `design-audit` / `upstream-audit` 命中 **0** |
| 4 | 「本地不跑测试」与历史证据矛盾：unit 证据几乎全是本地 `pytest` / `npm test`，声明却是 `carrier: shared-runner` | 成立 | `verification-pipeline.md:29` 禁 skill 自跑；`deploy/project.yaml` 两单位 `carrier: shared-runner`；`dev-notes/**/unit/*/report.md` 记录的是本地命令 |
| 5 | deploy 异步能力已实现，两个收口 skill 未接线 | 成立 | `AGENTS-deploy.md:87`（`test --async`）、`:88`（`wait --job`）、`deploy.sh:592`（异步动词族）；两个 `SKILL.md` 中 `async|wait` 命中 **0** |
| 6 | skill 无「流程类 / 能力类」类型表，定位与边界不清 | 成立 | `AGENTS-skill.md` 只有**单个 skill 内部**的「不变量 / 流程 / 手段」三分，无 skill 间类型划分；14 个 `and-*` 按对象命名、不按职能 |
| 7 | 分支回收能力缺口：远端分支只增不减 | **部分成立（需修正表述）** | 实测本地 `feature/*` 4（2 已并入 / 2 未并入）、远端 `origin/feature/*` **113**；`and-feature-admit` 只删**本地**工作树与分支；`and-feature-discard` 具备 `push --delete`（受控、需授权），但只针对**未合并且人挑**的对象 |

## What Changes

- **评估对象统一为 ref**（#1）：`worktree_merge_check.py` 增 `--ref`；发现迭代 / 携带 change 用 `diff(base...ref)`，证据指纹按 ref 树算；qualify 传 `HEAD`，admit 传 `feature/<迭代>`。
- **内容面路由**（#2/#3）：迭代 README 页脚新增 `**内容面**`（`code` / `article` / `norm` / `design` / `mixed`），qualify 与 admit 据其**强制调用**对应审计 skill，结论入验证 / 收口报告；机械门禁不因此放宽。
- **本地载体正名**（#4）：`carrier` 增 `local` 合法取值；环境无关层（如纯函数 / 脚本单测）由入口在本地派发，仍走 `test --layer` 单通道并出 `summary.json`；`shared-runner` 保留给环境相关层。
- **异步接线**（#5）：两个收口 skill 的长动作（`build` / `up` / `warm` / 长测试）一律 `--async` + `wait --job`，并按 `AGENTS-deploy.md:116` 转述存活与阶段。
- **skill 类型表**（#6）：`AGENTS-skill.md` 增「流程类 / 能力类」判据与禁止项：流程类只做状态推进 + 门禁 + 编排，[禁止] 实现能力细节；能力类单一输入输出、幂等、不推进状态、[禁止] 承担放行判定；入口动词是能力的另一种载体。
- **分支台账与回收**（#7）：新增只读台账能力（并入 `and-worktree-audit` 或独立 `and-branch-reclaim`），逐条分 `A 已并入 master（可删，含远端）` / `B 未合并但有现场（保留）` / `C 孤儿（交 discard 人挑）`，台账必记分支尖端 SHA；`and-feature-admit` 合并后 [必须] 删本次远端分支并留痕。
- 本仓仍 `skip_specs: true`。

## Capabilities

> `openspec/` 不设 specs（根 `AGENTS.md` §六.9）；本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 引擎 | `worktree_merge_check.py`（`--ref`、指纹按 ref）、`worktree_branch_changes.py`（`changed_paths(base, ref)`） | 2 文件 |
| 规范 | `AGENTS-skill.md`（类型表 + 判据）、`AGENTS-test.md` / `AGENTS-deploy.md`（`carrier: local` 与异步消费义务）、`AGENTS-docs.md` §1.8（`**内容面**` 页脚字段）、`AGENTS-openspec.md` §六（评估对象 = ref） | 4 文件 |
| 技能 | `and-feature-qualify` / `and-feature-admit`（ref 传入、内容面路由、异步接线）、`and-feature-discard`（台账消费）、`and-worktree-audit`（分支台账节） | 4 技能 |
| 入口 | `deploy/deploy.sh`（`carrier: local` 派发；`test --async` 已是现成） | 1 文件 |
| 静默债 | 存量 `origin/feature/*` 113 条：按台账 A 类批量回收（逐条记 SHA + 授权） | 一次性运维 |

**风险**：`--ref` 改动会同时改变两处判定（迭代发现 + 证据指纹），需成套改测试；`carrier: local` 若被滥用到环境相关层，会让证据与目标环境脱节——故只允许声明面显式声明 + 入口派发。
