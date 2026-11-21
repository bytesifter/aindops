# Design

## Context

- 权威表现状：`safety-redlines.md:7-11`（§一 执行入口）四行——`and-feature-qualify` 仅非 master 当前会话 worktree；`and-feature-admit` / `and-env-tidy` / `and-feature-discard` 仅 master worktree。该节自称「收口、看管与废弃 skill 的安全红线单一权威」（`:3`），却只覆盖 4 个。
- 实测入口事实（逐 `SKILL.md`「## 执行入口」章扫描，28 个 `and-*` 全部有该章）：
  - master worktree 固定 10 个：`and-env-inspect` / `and-env-tidy` / `and-feature-admit` / `and-feature-discard` / `and-feature-inspect` / `and-workitem-close` / `and-workitem-dispatch` / `and-workitem-grade` / `and-workitem-register` / `and-worktree-audit`；
  - 当前项目 / 当前会话 worktree / 任意只读树 12 个：`and-env-diagnose` / `and-env-fix` / `and-env-warm` / `and-iteration-draft` / `and-feature-qualify`（非 master 当前会话树）/ `and-feature-assess`（任意只读）/ `and-article-validate` / `and-design-audit` / `and-implementation-audit` / `and-norm-audit` / `and-requirement-harvest` / `and-upstream-audit`；
  - 本机 / 仅 andops 仓库机器域 6 个：`and-localenv-clean` / `and-localenv-migrate` / `and-machine-observe` / `and-machine-provision` / `and-machine-repair` / `and-machine-retire`。
- 机械面现状：`skills/_shared/worktree_gate.py` 的 G1（`gate-contract.md`「G1 master 执行入口」：会话 worktree 必须 checkout 在 master）只被 `and-feature-admit` 引用（`SKILL.md:17` / `:85`）；`and-worktree-audit` 明写不依赖 gate（`:97`），靠人工 Step 0（`:103`）；其余 7 个 master 锚定 skill 仅散文禁止（如 `and-workitem-register/SKILL.md:14`）。
- 悬空指针：`and-env-inspect/SKILL.md:52` 与 `and-feature-inspect/SKILL.md:48` 指向 `closeout-orchestration.md` §一，该表不含二者。
- 报告侧：`report-contract.md` §三 Envelope 已有 `entry`（`master worktree` / `feature worktree` / `目标机`），但无分支 / worktree 路径 / 宿主 profile / 会话标识，故「同一 entry 值在不同 checkout 上跑」不可区分。

## Goals / Non-Goals

**Goals:**

- 入口判定有单一权威表，28 个 skill 全覆盖、无悬空指针、无散文复述。
- 分域法闭集可机械判定，新 skill 加一行即归位。
- 执行强度有最低线并可由守卫断言（[禁止] 停留在「仅散文」）。
- 报告可复核「在哪跑的」——执行指纹进 envelope。

**Non-Goals:**

- 不改 `worktree_gate.py` 的 G1 判定逻辑（本 change 只把它接进权威表并扩消费面）。
- 不新增 skill、不改 skill 命名 / 分发。
- 不裁决 F-102 的会话归属问题（两 change 边界在 D6）。
- 不为 host 域造新的机器闸门（G7 两段式已有，本 change 只补口径与指纹）。

## Decisions

### D1 锚点三分法（闭集，按「入口事实」而非 skill 类型）

| 锚点域 | 定义 | 成员数 | 判定口径 |
|--------|------|--------|----------|
| `governance` | master worktree（checkout 在 master 的执行入口）固定 | 10 | G1 机械面或等价断言；不符即停 |
| `object` | 当前项目 / 当前会话所在 worktree / 任意只读树 | 12 | 入口可指认（当前目录 + 分支事实）；不要求 master |
| `host` | 本机（宿主机）或仅 andops 仓库的机器域 | 6 | 入口可指认 + 执行指纹；分支口径待 D4 |

理由：分域只能按**入口事实**分——`and-env-diagnose` 的入口是「当前项目（源仓库或下游项目均可，可分发）」，强行归 master 会与它「可分发」的产品定位冲突（台账已以该例证伪「统一固定 master」的可行性）。`object` 域内部差异（项目根 vs 会话树 vs 只读树）不进表（表只列锚点与机械面，细节在各 skill 入口章）。

替代方案（否决）：① 按 skill 类型（流程 / 能力）分域——类型标签已被 `AGENTS-skill.md` §三 明令禁止（`:33`），且同一类型的入口事实不齐；② 只列 master 域、其余留散文——即现状，正是本 change 要修的。

### D2 权威表形态与去重

- 表列：`skill` / `锚点域` / `入口判定`（一句话判据）/ `机械面`（`G1` / `Step 0` / `无（仅指认 + 指纹）`）/ `指纹要求`。
- 表落 `safety-redlines.md` §一，标题改为「执行入口（全 skill 权威表）」；四行旧清单被表吸收，不另留。
- 各 `SKILL.md` 入口章 [禁止] 复述表内规则，只留两件：本 skill 的入口**具体细节**（如「缺迭代目录即停」「需 `--machine`」）与**指回 §一 的指针**。
- 表变更（加 / 删 / 改 skill 或域）[必须] 与守卫断言的成员集同步——守卫按 `skills/and-*/` 目录推导成员，不写死清单。

### D3 执行强度三档与最低线

| 档 | 机械面 | 处置 |
|----|--------|------|
| A | `G1`（`worktree_gate.py`）或等价确定性断言 | 保留（governance 域 [必须] 达 A） |
| B | 步骤化 Step 0 自查 + 报告执行指纹 | 保留；[必须] 有 Step 0 文本与指纹义务 |
| C | 仅散文禁止 / 既无脚本也无 Step 0 | **消除**：升 B（host / object）或升 A（governance） |

最低线（全域适用）：**入口可指认 + 报告留 `entry_fingerprint`**。理由：A 档需要 `--session` 这类会话映射，DSH 宿主当前不提供（`worktree_gate.py` 实测 `current_session_directory=""`，见 2026-11-14 报告「G1 入口门禁 N/A（dsh 不支持会话映射）」）；[禁止] 为达标伪造 A 档，B 档 + 指纹是可复核的替代守护（与 `AGENTS-skill.md` §四「替代守护」条一致）。

### D4 host 域口径裁决：**推荐 B**（仅要求可指认 + 指纹）

- **A（固定 master + change 例外）**：判定强，但 `and-localenv-clean` / `and-localenv-migrate` 的对象是本机状态、入口是「本地执行主机」，与 master checkout 无必然关系——强绑会让正确场景被判违规（或被迫写一张例外表，例外表本身又成第二权威）。机器域 4 个 skill 的入口事实是「仅 andops 仓库」，而 master 与 andops 仓库是两个维度（仓库可以在任意分支上）。
- **B（仅要求可指认 + 指纹）**：入口事实（本机 / 仓库）可指认 + 每次执行落指纹（branch + worktree 路径 + 宿主 + 会话标识）→ 「在哪个 checkout、哪台机器上跑的」可复核；不可还原风险由既有 G7 两段式（环境级破坏）与机器域闸门对冲。
- 推荐 B，**最终由人裁决**；若选 A，须同时定义「例外表」的落点与判据，且例外表 [禁止] 与主表分裂。
- [禁止] 本 change 内自行二选一后按 A 实现——裁决未定则先落 B 的机械部分（指纹 + 指认），A 专属条款留待裁决后追加。

### D5 执行指纹：字段闭集与落点

- 落点：`report-contract.md` §三 Envelope 增 `entry_fingerprint`（对象，四字段）。
- 字段：`branch`（`git branch --show-current`，detached 记 `detached`）/ `worktree`（入口目录绝对路径 + `git rev-parse --show-toplevel` 结果）/ `host`（宿主 profile id，如 `dsh` / `opencode`）/ `session`（可用则记会话 id，缺映射能力记 `N/A（宿主不支持会话映射）`，与 `base-definition.md` §七 降级记法同源）。
- [禁止] 指纹写进报告正文判断段（它是 envelope 事实，不是结论）；[禁止] 缺字段时留空——[必须] 写 `N/A（<原因>）`。
- 兼容：旧报告无该字段不回溯失败（新报告 [必须] 带）。

### D6 与相邻问题的边界

- **F-102**（单会话双入口的会话归属前置）：讲「一次会话跨两个入口时的归属交接口径」；本 change 讲「每个 skill 的入口锚点权威与执行强度」。两 change 互补，[禁止] 在本 change 内落 F-102 的归属裁决。
- **F-14 / F-104**（内容面路由 / 退役名单扫描面）：对象不同，不并入。

### D7 悬空指针修法

`and-env-inspect` / `and-feature-inspect` 两处改指 §一 权威表（表将含二者及 `object`-like 只读语义的说明），并保留各自输入门槛句（「[必须] 存在本轮输入之一」）。[禁止] 只改指针不动表——那样仍然悬空。

## Risks / Trade-offs

- **28 份正文改动面**：表 + 指针化会让「同一规则」不再各写一遍，但一次性改 28 份易出漏。对冲 = 守卫断言（成员集按目录推导）+ 逐份独立复核；漏一份即红。
- **B 档的复核依赖人**：指纹只证「在哪跑」，不证「该不该在这儿跑」。对冲 = host 域分支口径（即便 B 也要求「本机 / 仓库」事实可指认）+ G7 两段式闸门。
- **权威表膨胀**：28 行 × 5 列成为新的常驻加载面（与 F-118 的 token 关切相邻）。对冲 = 表放 `safety-redlines.md`（已由 skill 指针引用，未新增文件层级）；列内容压到一句话，细节留各 skill。
- **G1 在 DSH 宿主不可用**：A 档判定可能整体 N/A。对冲 = D3 的替代守护 + 降级记法（`N/A（dsh 不支持会话映射）`），不用 A 档失败阻断收口。

## Open Questions

- host 域 A / B 最终裁决（D4 已给推荐与理由，待拍板）。
- 「等价确定性断言」的清单：G1 之外是否允许 `git branch` 自检断言算 A 档——倾向允许但 [必须] 与 G1 同强度（能 fail-closed）。实现前定稿。
- 指纹字段是否含 `commit`（当前 HEAD）：倾向否（commit 已可由报告其他字段推导，且会随报告生命周期变化）。
