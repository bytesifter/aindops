# Design：指纹排除面收敛

## Context

动机见 `proposal.md`。当前事实（均为实读）：

- 指纹 = `git ls-tree -r --full-tree <ref>` 剔除排除段后取 sha256（`skills/_shared/worktree_merge_check.py:317`），按**路径段**匹配（`:342`）。
- 现有 5 段各有其据：`test-reports` / `governance`（证据与治理报告自身）、`archive`（归档 change 是时间点快照）、`docs` / `articles`（F-27：交付内容、非被测对象）。
- 被测面 = 产品本体：`skills/` / `norms/` / `cli/` / `deploy/` 等。
- 三件套计入是既有裁决（`faf43de`，见 `norms/AGENTS-test.md:139`「被验证对象已变而证据照旧即诚实性损失」）。
- 本迭代 3 个 change 同树，排除面变更后本迭代首轮取证即为新基线。

## Goals / Non-Goals

**Goals**

- 勾任务、写 change 工件、对齐 C 表都不再使证据过期；证据只随被测代码变。
- 排除面在规范与实现之间只有一种读法，下游对拍不再二次漂移。

**Non-Goals**

- 不改指纹算法本身（仍是树 sha256），不改证据寻址（仍按 `code_fingerprint` 相等匹配）。
- 不排台账单文件（`dev-notes/issues.md` / `backlog.md`）：当前无实测失败，保持引擎注释里的 considered-deferred。
- 不排迭代三件套（`faf43de` 不回退）。
- 不改 `cli/` / `deploy/` 的任何行为判据。

## Decisions

### D1 用路径段扩展，不引入前缀匹配

新增两段 `changes`、`lifecycle.json`，继续沿用「任一段命中即排除」。

- 备选：给 `code_fingerprint` 加路径前缀黑名单——否决：为两个对象引入第二套匹配语义，读判据要分两处。
- 代价：任何名为 `changes` 的目录、任何 `lifecycle.json` 都会退出指纹树。已核仓内无第二处（`openspec/changes/` 是唯一 `changes` 段，`lifecycle.json` 仅迭代 C 表使用），该约束写进引擎注释。

### D2 活跃 change 目录整体排除

排 `changes` 段，一次覆盖 `proposal.md` / `design.md` / `tasks.md` / specs delta。

理由：change 工件是变更工作台的**加工/引用层**（`norms/AGENTS-docs.md:154`），不是被测对象，且迭代期间本就在持续变化。

### D3 迭代 C 表排除

`lifecycle.json` 是运行清单（durable 但非被测代码）。F-79 的判据是「证据绑定被测代码而非台账对齐」，与 `norms/AGENTS-test.md` §3.2 的自指防堵同向。

- 备选：把 C 表移出迭代目录——否决：`lifecycle-object-contract.md:123` 已定 C 表随迭代目录入库，搬迁要改契约与全部历史迭代。

### D4 三件套不回退，且禁止按文件名排除

若按文件名排 `design.md`，会同时排掉 `dev-notes/feature/<迭代>/design.md`，与 `faf43de` 直接冲突。故排除面只加目录段 `changes` 与文件段 `lifecycle.json`；三件套三个文件名 [禁止] 进入排除面。

### D5 规范向实现对齐（`docs/` / `articles/` 不计入）

三选一里选「改规范」：

- F-27 已落地并被测试断言冻结；
- `docs/` / `articles/` 是交付内容，G3 判定面与全部测试不消费它们；
- 反向（把 docs 计入）会让每轮收口回填 charter / 系统概览时使 T2 证据失效，正是 F-27 要解的循环。

`skills/` / `norms/` / `cli/` / `deploy/` 保持计入——它们是产品本体。

### D6 排除面变更即重定基线

排除面变了，指纹值必变。本迭代准出首轮取证即作为新基线，不追求与旧证据互认；下游项目下一轮准出同样重取。

## Risks / Trade-offs

- [排除面过宽：真被测代码藏进 change 目录] → 本仓 change 目录只放规划工件（`AGENTS.md` §六.9 不设 specs）；下游若把实现放进 `openspec/changes/` 会退出指纹树，需在项目 `context` 里守住放置规则。
- [下游证据突然全部 stale] → 属预期：变更后首轮准出重取；在 proposal Impact 与迭代三件套「下游承接项」双处记录。
- [段名匹配误伤重名目录] → 已核无第二处；后续若新增同名目录，须在本 change 的后续修订里显式声明。

## Migration Plan

1. 改引擎排除面与注释块（一次提交）。
2. 改单测断言 + 新增四态用例（同轮）。
3. 改 `norms/AGENTS-test.md` §3.2 表述，与 `verify-standards.md` 的指针同步。
4. 跑 `python -m pytest skills/_shared/tests -q`、`check_norms.py .`、`check_skill_contracts.py`。
5. 本迭代准出取证按新指纹作为基线；下游项目下一轮准出重取。
