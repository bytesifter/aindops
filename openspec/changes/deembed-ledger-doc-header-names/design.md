# Design

## Context

- 台账四册（F / D / M / T）的 md 是 `ledger.py render` 的**只读投影**，checker 以「投影 ≡ render(events)」逐字节对拍（`skills/_shared/tests/check_issue_ledger.py:108-129`）。
- `doc_header` 是 `LEDGER_TEMPLATES` 里的静态常量（`ledger.py` 中 F 册 `:1300-1307`、D 册 `:1316-1324`、M 册 `:1333-1341`、T 册 `:1350-1357`），由 `_header_lines()` 拼进每册投影首部。
- 现状：F 册头第 2 行点名 4 个 skill、T 册头倒数第 4 行点名 1 个 skill（`.dsh/skills/` 镜像同文）。
- 约束一：台账投影属 master 单写者产物——feature 分支出现 `dev-notes/{issues,backlog,milestones}.md` 即被 `worktree_merge_check.closeout_eligibility` 判 `ledger_conflict`。
- 约束二：`skills/` 在 `norms/core/retired-names.yaml` 的旧名扫描面内（排除 `dev-notes/**`），旧名残留会红 `check_skill_contracts`。
- 约束三：`.dsh/skills/` 是 `skills/` 的镜像副本，`skills/_shared/tests/check_skill_copy_sync.py` 守等值。

## Goals / Non-Goals

**Goals:**

- `doc_header` 与 skill 名完全解耦：改名类 change 不再需要动 `ledger.py`，也不再产生 `dev-notes/**` diff。
- 一次性把现有耦合迁出，且迁移过程不破坏「投影 ≡ render」与「旧名零命中」两条既有守卫。
- 加一道只在测试层生效的防回退守卫，不影响运行时行为。

**Non-Goals:**

- 不改台账 schema、列定义、状态闭集、`checker` 断言与事件流。
- 不改 `worktree_merge_check` 的准入资格判据（不放宽台账写产物面）。
- 不把「`doc_header` 禁写 skill 名」升格为规范正文（本 change 仅落到代码常量注释；是否进 `ledger-standards` 另立）。
- 不改 `norms/` 正文。

## Decisions

### D1 去名改角色泛称（不采用「按 skill 目录派生」）

- **选**：把两处 skill 名替换为角色泛称——F 册「feature 侧（收口 skill）…；master 侧（准入 / 看护 / 废弃 skill）…」，T 册「不参与定级（定级能力不适用）」。
- **弃**：从 `skills/` 目录名动态派生并拼进 header。理由：派生结果仍随改名变化 → 投影仍会变 → 问题原样存在，只是把「改代码」换成「改目录」。
- **弃**：把 header 从投影里移出（改放 `dev-notes/README.md` 或规范）。理由：一次性 churn 更大、且 `dev-notes/README.md` 不在投影对拍面，会让「台账头规则」出现第二处权威。

### D2 一次性迁移落在 master 侧独立提交

- **选**：`ledger.py`（含 `.dsh` 镜像）改写 + `ledger.py render` 重渲染四册，**同一次 master 侧提交**；feature 分支 rebase 到该提交后不再承载 ledger.py / 投影差异。
- **理由**：投影重渲染只能 master 侧发生（feature 侧承载即 `ledger_conflict`）；代码与投影同笔提交才能让 master 在每一步都保持 checker 绿。
- **弃**：feature 分支携带 ledger.py 改动、等 admit 合并后再由 master 补渲染。理由：合并后到补渲染之间 master 必红（投影 ≠ render），且质检环节会在分支上先红。
- **弃**：放宽 `_ELIGIBILITY_BOOKKEEPING` 允许 doc_header 类投影变更。理由：判据是路径级，无法区分「改措辞」与「改台账事实」，放宽即开缺口。

### D3 守卫放测试层，独立文件

- **选**：新增 `skills/_shared/tests/test_ledger_doc_header.py`，import `ledger` 后对 `LEDGER_TEMPLATES` 四份 `doc_header` 断言「不含任一 skill 名」；名单 = `skills/` 下含 `SKILL.md` 的目录名 ∪ `norms/core/retired-names.yaml` 的 `old` 值（轻量文本解析，不引 YAML 依赖）。匹配用「完整 token」边界，避免正文出现 `aind-*` 通配时误报。
- **弃**：扩 `check_skill_contracts.py`。理由：它的语义是「旧名不得留在活跃面」，与「新名也不得进 doc_header」不同源，混进去会让旧名守卫的失败原因不可分辨。
- **弃**：运行期断言（render 时校验）。理由：运行期失败会把台账读取变成硬阻断，代价过高。

### D4 镜像同步与提交粒度

- **选**：代码与测试均以 `skills/` 为正本，`.dsh/skills/` 镜像由 `python skills/_shared/local_copy_sync.py` 同步；master 迁移提交只含 `ledger.py` + 四册投影 + 镜像（若本 change 的守卫在主提交时已就绪则同批，否则守卫随后 master 侧再一笔）。
- **理由**：`check_skill_copy_sync` 要求逐文件等值；分笔提交便于回退单一面向。

## Risks / Trade-offs

- [风险] master 侧提交与并发派发会话的台账写入交错（本轮实测同仓曾有 3 个派发会话）→ **缓解**：迁移前确认 master 工作区干净、近 10 分钟无 `docs(ledger)` 提交；提交失败即重试，不手工补救。
- [风险] 四册投影头变化使历史报告里引用的「台账头句子」失真 → **缓解**：已 grep `norms/` / `docs/` / `skills/` / `dev-notes/README.md`，无外部引用；行号不变，仅两行措辞。
- [风险] 分支 rebase 后看不到 ledger.py 改动，追溯性弱 → **缓解**：master 提交消息固定含 change 名；change design/tasks 记录提交哈希；准入报告引用该哈希。
- [风险] 守卫误报（doc_header 正常引用 `aind-*` 通配或路径） → **缓解**：按 token 边界匹配并只比对真实 skill 名与 retired 名单；确有需要时在测试内显式允许清单（须注释理由）。
- [取舍] 守卫只在测试层：绕过命令改常量不会立刻红，要到测试轮才暴露。可接受——改名类 change 必经 qualify 测试轮。

## Migration Plan

1. **前置**：master 干净、无并发派发在写台账（`git -C <master> status --porcelain` 空 + 近 10 分钟无 `docs(ledger)` 提交）。
2. **master 迁移提交**：改 `ledger.py` 两处 + 常量注释 → 同步 `.dsh` 镜像 → `ledger.py render` 重渲染四册 → `ledger.py precommit` 与 `check_skill_contracts` 全绿 → 一笔提交 `docs(ledger): deembed doc header skill names (change deembed-ledger-doc-header-names)` → push。
3. **分支**：rebase 到该 master 提交；分支侧只剩守卫测试 + change 工件。
4. **回滚**：master 提交为「代码 + 投影」单笔，`git revert` 该提交即整体回退；分支侧回退只删测试文件。

## Open Questions

- 「`doc_header` [禁止] 写 skill 名」是否升格为 `ledger-standards` 或 `ledger.py` 模块 docstring 的常驻条款？本 change 只写真常量注释；升格属规范面改动，可另立（不阻塞本 change 的方案与任务拆分）。
