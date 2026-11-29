# 派发报告：规范与门禁卫生批（2026.11.29-norm-gate-hygiene）

## 入口指纹

- branch：`master`（锁定 / 建树段）→ `feature/norm-gate-hygiene`（迁入后）
- worktree：`D:\code\andops`（与 `git rev-parse --show-toplevel` 一致）→ `.agents/worktrees/norm-gate-hygiene`
- host：`dsh`（Web GUI 127.0.0.1:19458）
- session：`N/A（dsh 不支持 当前会话自身 id 映射——宿主 119 条会话、多条 dir=D:\code\andops，无法唯一指认）`，判据 `base-definition.md` §七

## 取数与候选

- `ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md --ledger dev-notes/milestones.md`（2026-11-29T09:35 起）：候选 **57** 条（P1 25 / P2 32 / P0 0），弃选 18 条（在途 7 / 暂缓未触发复议点 11），`recommended_batch=3`（`pick_n.issues` 提示位，非过滤）。M 册开放表为空，无里程碑阶段可派。
- `parallel` 判定 = **`undeclared`**：`in_flight` 路径集为空（无在场在途批），且 10 条候选自身触碰路径不可派生（`source=none`）；`conflicts` 与 `batch_conflicts` 均为 0。**结论：本批与在途无可比对象，冲突判定无依据可下**——批次按主题与证据路径人工避让，判定不阻断。
- **anomalies 5 条**（不阻断，见「实施发现」1）：F-06 / F-45 / F-95 / D-19 / F-151「承接的 worktree 不存在」。

## 人确认（门）

- 一次呈现（2026-11-29T09:47）：给出前 10 候选 + 其余 47 条按序紧凑表 + 不入批 5 条 + `parallel` 判定明细；三个候选批（A 规范与门禁卫生 / B 台账与派发链 / C 严格按分前 3）+ 自定义 + 全拒。
- **用户选定批 A**：F-108 + F-173 + F-123 + F-26，feat_dir = `norm-gate-hygiene`，批次 = `2026.11.29`（今日默认）。
- 选批理由（呈现时给的）：四条同属规范 / 门禁口径与廉价工具卫生，证据路径两两不撞；F-173 直接解除准入伪阻断，F-26 消掉脏树噪音，F-123 复位 56 处版本锚，F-108 清出 norms 里的一次性迁移逻辑。

## 锁定（先锁定后建树）

| 编号 | 册 | change | 提交 | 并行判定 | 触碰路径集（payload 已留痕） |
|---|---|---|---|---|---|
| F-108 | F | `audit-migration-logic-in-norms` | `d02e0800` | undeclared | norms/core/AGENTS-docs.md, norms/flow/AGENTS-deploy.md, norms/flow/AGENTS-openspec.md, norms/core/AGENTS-test.md, openspec/config.yaml |
| F-173 | F | `align-fingerprint-scheme-replica-root` | `b7542165` | undeclared | skills/_shared/worktree_merge_check.py, skills/_shared/declaration_root.py |
| F-123 | F | `normalize-skill-version-anchor` | `659dcf75` | undeclared | skills, .dsh/skills, norms/core/AGENTS-skill.md, skills/_shared/tests/check_skill_contracts.py |
| F-26 | F | `add-eol-policy` | `ccd7e613` | undeclared | .gitattributes |

- 承接三段（四条同值）：`2026.11.29-norm-gate-hygiene/norm-gate-hygiene/feature/norm-gate-hygiene`；去向列另附 `；落地计划（原拟立）：<原去向>`（承接段之外为散文，`parse_carrier` 按 `；` 截断，不参与三段判定）。
- 机械校验链：`dispatch-verify`（建树前，master 自检 + 条目命中）ok → 逐条 `append`（committer = ledger CLI，各自一笔提交，`status=appended` 四次）→ `precommit` ok（投影对拍 + 两册 checker 双绿）→ push `97d6794c..ccd7e613` → `origin/master...master=0 0`（锁定成功判据满足）。
- **触碰路径集口径修正**：引擎为 F-108 派生的 4 条 `norms/AGENTS-*.md` 在仓内**不存在**（`align-norm-four-layers` 已把 norms 迁 `core` / `flow` / `team` 三目录）；payload 按真实落点声明。F-173 证据未带反引号故引擎派生为空，按证据正文点名的两文件声明。F-123 按「`skills/` 与 `.dsh/skills/` 双根 × 28」声明目录级（其 56 处畸变即双根产物）。

## 建树与迁入

- 建树：`git worktree add .agents/worktrees/norm-gate-hygiene -b feature/norm-gate-hygiene`，基点 `ccd7e613`；`git worktree list` 见两棵（master + 本批）。
- 终态复核：`dispatch-verify --feat-dir norm-gate-hygiene --item F-108 --item F-173 --item F-123 --item F-26 --ledger … --require-worktree` **ok**（`entry=worktree`，`branch=feature/norm-gate-hygiene`、目录名、注册三项一致）。
- 迁入：会话工作目录切至树内（`D:\code\andops\.agents\worktrees\norm-gate-hygiene`），`git rev-parse --show-toplevel` 与之一致。
- 终态 = **已派发并承接就绪**（锁定提交已推送 + 一棵 worktree 已建且注册 + 会话已迁入）。
- 交回：`/openspec-propose` 立本批 4 个 change，并在 `dev-notes/feature/2026.11.29-norm-gate-hygiene/README.md` 页脚写 `**批次**：2026.11.29` + `**change 清单**：audit-migration-logic-in-norms, align-fingerprint-scheme-replica-root, normalize-skill-version-anchor, add-eol-policy`。

## 实施发现（留待登记，本 skill 不登记）

1. **在途 7 条无载体，其中 5 条被引擎记 anomalies**。F-95（63/P1）、F-151（58/P1）、D-19（60/P1）承接的 `session-lifecycle-boundary` 迭代页仍在（`dev-notes/feature/2026.11.23-session-lifecycle-boundary/README.md` 声明本树只先做 `demarcate-host-native-boundary`，其余三条为后续 change），但承载树已随 D-31 合并下线、分支与远端分支均不存在；F-06 / F-45 承接的 `closeout-report-conformance` 连迭代页都不存在（`dev-notes/feature/` 与 `openspec/changes/archive/` 均无命中）。后果：三条 P1 高值项永久留在取数外，且「已派发」台账行与现场不符。归口 = admit 归档阶段按承接反查关闭 / register 侧更新，不属本 skill 动作。
2. **台账证据路径随四层迁移失效**：F-108 证据指 `norms/AGENTS-docs.md:138` / `:152`、`norms/AGENTS-skill.md:54`（F-123）等，迁移后真实落点 `norms/core/…`、`norms/flow/…`。派发取数的 `derived` 路径集因此对 F-108 给出 4 个不存在文件。同类指针漂移面与 F-169 / F-178 / F-148 / F-155 家族同源。
3. **报名落点仍无权威**：派发报告无固定落点（D-38 待立项），沿用 `dev-notes/analysis/<YYYYMMDD>-dispatch-<feat_dir>/report.md` 同构落位；D-38 立项后随裁决迁移。
4. **两条候选有去向名但按「无拟立名」排除**：F-65（62/P1）去向为 `carry-closeout-threshold-tasks` 余项承接、未标「拟立」；F-155（38/P2）拟立名 `align-host-doc-落点` 含中文（疑笔误）。两者需先在 register / update 侧补合法拟立名，方可入后续批次。
5. **批次条数**：`pick_n.issues=3` 为提示位，本批人挑 4 条（同册），符合「批次条数由人挑、无硬上限」。

## 报告落点说明

派发报告无固定落点（D-38 待立项），暂按 analysis 面同构落本路径；D-38 立项后随裁决迁移。

**最后更新**：2026-11-29
**版本**：1.0.0
