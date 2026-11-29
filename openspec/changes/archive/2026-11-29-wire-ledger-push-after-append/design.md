# Design

## Context

- **写链现状**：`append` CLI（`skills/_shared/scripts/ledger/ledger.py`，`args.command == "append"` 分支）→ `append_event`（schema 校验 / 幂等 / CAS 追加）→ `commit_event`（`:1008-1050`）先 `render_to_files` 重渲染投影，再 `git add`（事件文件 + 三本投影），再 `git commit`，消息 `docs(ledger): <type> <id>[ -> <change>]`。渲染或提交失败 → `_remove_event_line` 回退并报错。
- **无推送代码**：`ledger.py` 全文 `push` / `origin` 零命中（2026-11-29 复核）；`--no-commit` 只追加不提交。
- **标准已立义务**：`./skills/and-workitem-register/references/ledger-standards.md` §9.1-4 已写「`rev-list --count origin/master..master > 0` → `push`……origin 不可达 → 记 `push deferred`，不阻断写动作，下一动作顺带补推」；§九 已写 committer = ledger CLI。缺的只是实现（动机见 `proposal.md`「Why」）。
- **写动作发生在 master**：`register` / `grade` / `close` / `dispatch` 的写产物只落 master 侧（§9.2 落点纪律；`closeout_eligibility` 会阻断 feature 侧改台账），故推送目标自然就是 master 的 upstream。
- **远端**：`origin` = `git@gitee.com:bytesifter/andops.git`（SSH）；网络 / 凭证不可达是现实分支，必须被设计为「可见性降级」而不是写动作失败。

## Goals / Non-Goals

**Goals**：
- 写动作结束时台账远端可见（或明确记「待补推」）；引擎是唯一承担者，调用方不再靠记忆。
- 失败语义两档分明：完整性失败回退、可见性失败不回退且可复核。

**Non-Goals**：
- 不做推送队列 / 重试器 / 后台进程（「下一动作顺带补推」已覆盖）。
- 不改事件闭集、幂等键、CAS、投影渲染。
- 不碰 feature 分支推送（feature 侧的推送归 `and-feature-qualify`）。

## Decisions

### D1 推送位置 = `commit_event` 末尾，随写动作同返回体

`commit_event` 在 `git commit` 成功后调用 `_push_ledger(root)`，把 `push` 结果并入返回体。`--no-commit` 路径不推（该路径本就跳过提交，推送无对象）。

- 理由：`commit_event` 是「一笔写动作的落库完整单元」，推送属落库面（标准 §九）——放在 CLI 层会让 `--no-commit` 与正常路径出现两套语义。
- 备选「CLI 层调用」（否决）：`append_event` 被测试与工具直接复用时，推送义务会缺席。

### D2 目标准确：当前分支 upstream；缺失即 `skipped_no_upstream`

调用 `git -C <root> push`（不带 refspec，依赖 upstream 与 `push.default`），[禁止] 硬编码 `origin/master`；`git rev-parse --abbrev-ref --symbolic-full-name @{upstream}` 取不到 → `push.status = "skipped_no_upstream"` 并记 `reason`。

- 理由：引擎被分发到下游项目，分支名与远端名不可假设；硬编码会在非 master 场景推错分支（叠加 §9.2 的「台账只在 master」纪律，宁可显式跳过并可见）。
- 备选「固定 origin/master」（否决）：与「引擎不假设分支名」冲突，且会把 feature 树的意外写推上 master。

### D3 失败两档：完整性回退、可见性不回退

| 失败面 | 判据 | 处置 |
|---|---|---|
| 完整性 | `render_to_files` / `git add` / `git commit` 失败 | 既有行为：移除本次事件行 + 报错 + `ok=false` |
| 可见性 | `git push` 失败（non-FF / 无权限 / 网络不可达 / upstream 缺失） | **不回退**：`push.status="deferred"`（upstream 缺失为 `skipped_no_upstream`）+ `reason`；写动作仍 `ok=true` |

- 理由：推送失败不损坏台账事实（本地提交 + 投影一致），回退反而丢掉有效写动作、并让「事件历史即履历」出现空洞。标准 §9.1-4 已裁定「不阻断写动作」，本设计只是把它落实到实现。
- [禁止] `--force` / `--force-with-lease`：non-FF 一律 `deferred`（标准 §三 不可逆动作纪律）。

### D4 顺带补推：每次写动作都尝试一次 push，不建队列

推送前先取 `ahead = git rev-list --count @{upstream}..HEAD`（取不到 upstream 时跳过计数）：`ahead == 0` → `skipped_nothing_to_push`；否则 `push` 一次——该命令天然把此前所有 `deferred` 的提交一并推出，因此不需要补推队列或状态文件。结果里带 `ahead_before` 与 `pushed_commits` 计数，供报告写明「本轮补推 N 笔」。

- 理由：推送是幂等的前缀推进；用「每次顺带一次」换掉「队列 + 状态机」，符合标准 §9.1-4 的原文。
- 备选「deferred 落盘排队、由定时器补推」（否决）：引入背景进程与状态文件，超出写链单元；且台账可见性延迟不是靠提高推送频率能解决的。

### D5 关停开关：`--no-push` 参数 + `ANDOPS_LEDGER_NO_PUSH` 环境变量

两者任一存在即跳过推送并记 `skipped_by_request`。运行环境无凭据 / 离线时显式关停，避免每次写动作多一次网络超时。

- 理由：`and-localenv` / CI / 无网机器上仍要能写台账；关停必须是显式动作（而不是自动判断），否则「静默不推」又会变成新的记忆义务。

### D6 测试用本地 bare 仓做 origin fixture

`skills/_shared/tests/test_ledger_push.py`（新）在 `tempfile` 目录里 `git init` 一个工作仓 + `git init --bare` 一个远端仓，配 `origin` 为本地路径，覆盖：① 推送成功 → `ahead_before=1`、`pushed_commits=1`、远端 `rev-parse master` 等于本地；② non-FF（远端另有提交）→ `deferred` 且本地事件行仍在、`git log -1` 仍是 `docs(ledger):`；③ `origin` url 改指不存在路径 → `deferred`（网络类）；④ 无 upstream → `skipped_no_upstream`；⑤ `--no-commit` → 无 `push` 段；⑥ `--no-push` → `skipped_by_request`。

- 理由：`push` 行为只能靠真实 git 复现；桩化 `subprocess` 会漏掉「非 fast-forward」的 git 原生拒绝语义。

## Risks / Trade-offs

- [Risk] 每次写动作一次网络往返，批量（N 条派发）耗时上升 → 缓解：`ahead==0` 跳过；单条推送通常 <1s；批次场景可显式 `--no-push` 后末尾推一次（并在报告写明补救）。
- [Risk] 无凭据环境（CI）每笔都 `deferred` 噪音 → 缓解：D5 显式关停；`deferred` 只记一条 findings，不阻断、不影响 `ok`。
- [Risk] 自动推送被误当成「安全授权」——推送是可见性动作，不是破坏性动作，但仍可能触发远端 hooks / CI 流水线 → 缓解：推送与提交同源（同一提交对象），不改变内容；在 `ledger-standards.md` §9.1-4 注明「推送不改变台账事实，失败不等价写失败」。
- [Trade-off] 事件粒度 = 提交粒度 = 推送粒度，批次派发会出现 N 次推送 → 接受：与 §9.2「独立提交」同源，回退粒度对齐事件粒度更重要。

## Migration Plan

1. **用例先行**：`test_ledger_push.py` 六个场景（D6），实现前②③④⑥全红；
2. **实现**：`_push_ledger` + `commit_event` 接入 + `append` CLI 输出 `push` 段 + `--no-push`；
3. **标准面**：`ledger-standards.md` §9.1-4 补执行者与两档失败、§9.2 补 `rev-list --count @{upstream}..HEAD` 为 0 的机械验收；`and-feature-admit/SKILL.md` 台账归口条补指针；
4. **集成**：本仓真机跑一次写动作（`append` 后 `git rev-list --count origin/master..master` = 0，且 `push.status=pushed`）；再用离线模拟跑一次 `deferred` 并记 `test-reports/`；
5. **回滚**：revert 实现提交即可（本 change 不写台账、不改投影）。
