# Design

## Context

- **13 条未勾项**：`closeout-reclaim-channel` 8 条（1.4 / 5.2 / 5.3 / 6.1 / 6.2 / 7.1 / 9.2 / 9.4）、`closeout-evidence-prevention` 5 条（4.2 / 4.3 / 6.1 / 6.2 / 6.3）；计数与归档 `tasks.md` 实测一致。
- **现状与欠账口径已分叉**：`prune` 动词三面齐全（`deploy/deploy.sh:38` / `:2522` / `:2048`）、`recycle` 两保护在位（`:2302` / `:2382`）、e2e 契约步 `env -u`（`:1639`）与 `(15-a)/(15-b)`（`deploy/tests/entry-contract.test.sh:1407` / `:1410`）均已落地——但归档 tasks 仍记未勾。
- **真缺口只有一处（实现面）**：治理侧 `prune` 调用点仍是散文 +「入口未暴露 → 记原因」降级（`norms/flow/governance-standards.md:67` / `:109`、`skills/and-env-tidy/SKILL.md:73`），`skills/` 全树无 `prune --scope` / `deploy.sh prune` 命令形态（检索零命中）。
- **运行级欠账成批**：evidence 4.2 / 4.3 / 6.1 / 6.2 与 reclaim 6.1 / 7.1 的运行面都卡「POSIX bash / 目标机」；本机 `bash` 是 WindowsApps 的 WSL 桩、无已安装分发（`bash -c 'echo BASH_OK'` 退出 1，`wsl -l -v` 报未安装）。目标机 `115` 已声明（`.dsh/machines/active`；`.dsh/machines/115.env`），宿主 `ssh` 可用（OpenSSH 9.5p2），连通性未实测、故「无法判定」。
- **9.2 判据已在而演练证据未在**：`norms/flow/discard-standards.md:143-150` §九 已定义演练（通道 1/2/3 各 ≥1、逐对象授权、四态 + `path` / `proof` 落 `dev-notes/governance/<ts>/report.md`）；最新两份治理报告（`20261128-223600` tidy / `20261128-234000` 受控废弃）均无该四态账。
- **指针漂移**：归档 tasks 引 `docs/architecture/contracts/evidence.md` 不存在（实为 `docs/reference/contracts/evidence.md`）；已关闭行 F-36 / F-46 的关闭依据行号（`deploy.sh:1564-1568` / `:1299`）已指向无关内容（真实位置 `:2302` / `:2382` / `:1639`）。
- **口径差异（须显式定界）**：F-65 台账行把 13 条全列为未勾，而其「去向」只点 4.2 / 4.3、6.1 / 6.2、9.2、9.4 四组；本 change 按**13 条全覆盖**定界，避免「承接一半、其余再次失联」。

## Goals / Non-Goals

**Goals**：
- 13 条逐条有归宿、有现状证据、有验收形态（判定表 = 本 change 的主交付）。
- 把唯一实现缺口（治理侧 `prune` 调用点）在本次补齐；运行级项给出可执行批与门槛，[禁止] 伪造通过。
- 台账口径回到与现场一致：已落地项不再挂「未勾」而无解释，真缺口不再被一句「归档」掩盖。

**Non-Goals**：
- [禁止] 回勾归档 change 的 `tasks.md`（历史冻结；完成状态以本 change 判定表 + 台账为准）。
- [禁止] 在 feature 侧写台账（9.4 的实体动作归 master 侧 `and-workitem-close`）。
- [禁止] 伪造 9.2 演练：本 change 只给触发点、前置清单与判据指针，演练由 `and-feature-discard` 在治理轮执行。
- 不改回收判据、四态闭集、`prune` / `recycle` 入口实现（都已闭环）。

## Decisions

### D1 13 条按三分法定界（唯一权威表）

判定表（本表为本 change 的权威交付，任务与报告按表执行）：

| # | 项 | 现状（2026-11-29 核实） | 归宿 | 验收形态 |
|---|---|---|---|---|
| 1 | reclaim 1.4 评审结论（fallback + 忽略覆盖） | 判据正文已落 `safety-redlines.md:71-74`；评审记录未见 | **本 change**（§D7 落结论 + 评审确认） | 本 change 评审无异议记录 |
| 2 | reclaim 5.2 目标机通道 2 序列 + 单对象验证 | 序列已落 `discard-standards.md:118-125`；运行级无记录 | 目标机批（随本迭代部署轮） | 单对象执行后 `worktree list` 项数减一 + 四项核查「已收敛」 |
| 3 | reclaim 5.3 目标机批量演练 | 无四态账；零散痕迹仅 1 树通道 2 命中、6 树保留 | 治理轮（discard 按 §九 批量） | 逐条四态 + `path` / `proof`；`worktree list` = master + 授权保留集 |
| 4 | reclaim 6.1 `prune`（实现 + 运行面） | 实现已交付（F-53 merge `e407c563`）；运行面未在目标机跑 | 实现面**已闭**；运行面 → 目标机批 | `deploy.sh --help` 含 `prune`；`deploy/tests/` rc=0（目标机记录） |
| 5 | reclaim 6.2 治理侧 `prune` 调用点 | **真缺口**（散文 + 降级分支；命令形态零命中） | **本 change**（文本面实现） | 标准与 skill 含真实命令形态；checker 绿 |
| 6 | reclaim 7.1 `recycle` 两保护（实现 + 用例） | 实现已落地 `:2302` / `:2382`；用例 rc=0 未验 | 实现面**已闭**；运行面 → 目标机批 | 两条用例 rc=0 |
| 7 | reclaim 9.2 活锁断开演练 | 判据已落 §九；近期两份报告无四态账 | 治理轮（`and-feature-discard`） | §九 三通道各 ≥1 + 逐对象授权 + 四态 / `path` / `proof` 落 `governance/<ts>/report.md` |
| 8 | reclaim 9.4 台账 | F-38 / F-36 / F-46 / F-51 / F-53 已关闭（行号漂移）；F-65 本行开放 | **本 change** 出判定表 → master 侧 `close` / `update` | 判定表 + 台账关闭依据可指认 |
| 9 | evidence 4.2 `(15-a)/(15-b)` 套件内通过 | 断言已落 `:1407` / `:1410`；套件内 rc=0 未验 | 目标机批 | `bash deploy/tests/entry-contract.test.sh` rc=0（目标机） |
| 10 | evidence 4.3 整体回归（显式导出 `EV_ROOT` / `EV_LATEST`） | 未执行（本机无 POSIX bash） | 目标机批 | 同上 + 显式导出场景通过 |
| 11 | evidence 6.1 目标机工作树空 + `runs/` 对拍 | 未执行 | 目标机批（qualify 轮） | `git status --porcelain -uall` 空 + 文件名集合与逐件 blob 相等 |
| 12 | evidence 6.2 全量守卫 | Python 四项可本地跑；`entry-contract` 一项需目标机 | 本地四项 → **本 change** 集成验证；一项 → 目标机批 | 逐条 rc 记入 `test-reports/` |
| 13 | evidence 6.3 文档映射收口 | 指针过期（`docs/architecture/contracts/evidence.md` 不存在） | **本 change**（修正 + 核对） | 路径修正 + 映射逐行核对表；`check_docs.py` rc=0 |

- 理由：三类归宿对应三种可验证性（本地写文本 / 目标机真跑 / 治理轮真删），混在一起就只能继续「全部未勾」。
- 备选「只承接去向点名的四组」（否决）：其余 7 条会再次失联，且 1.4 的评审结论是 5.2 执行的前置口径。

### D2 归档 tasks 不回勾，完成状态以判定表 + 台账为准

`openspec/changes/archive/2026-11-16-*` 的 `tasks.md` 保持原样（历史冻结）；「这 13 条现在是什么状态」只在本 change 判定表与台账关闭依据里表达。

- 理由：归档区是历史事实，回勾会让「当时未完成」的记录消失；`AGENTS-docs` 的治理报告冻结口径同源。
- 备选「回勾归档 tasks」（否决）：等于改写历史履历。

### D3 6.2 调用点写实：真实命令形态 + 人工确认前提 + 保留降级分支

在 `norms/flow/governance-standards.md` §四 / §五 与 `skills/and-env-tidy/SKILL.md` 义务段写明：人工从治理报告确认后 `[必须]` 以 `deploy/deploy.sh prune --scope images|ns|tmp [--dry-run]` 形态调用；「入口未暴露 → 记原因」**降级为**「入口不可用（如目标机不可达）」分支，[禁止] 复述 §3.2 判据正文。

- 理由：动词与候选通道已由 F-53 交付（`--candidate` / `--candidates-file` / `--keep`），写作散文的义务已可执行；保留降级分支是因为目标机不可达是现实分支。
- 备选「不动文本，只跑一次演练」（否决）：散文义务每轮都会再落成「记原因跳过」，这才是缺口的本质。

### D4 运行级项：目标机批 + 门槛，不可达记原因

统一门槛：目标机 `115`（`.dsh/machines/115.env`，`HOST` 走隧道地址）在 base clone 的对应分支工作树内执行；不可达或工作树缺失 → 记原因，**不判通过**。批次与 `and-feature-qualify` 的部署 / 验证轮同批，避免为目标机验证单独造一轮。

- 理由：[禁止] 以本机 WSL 桩「跑不通」当作通过或失败；宁可记「未执行 + 门槛原因」。
- 备选「本机装 WSL 分发后本地跑」（否决）：改变执行环境以迁就一条验证，成本与可复核性都更差，且与 `norms/core/AGENTS-test.md` §3.2 的目标机证据落点口径相反。

### D5 9.2 演练：只登记触发点，不伪造

本 change 交付演练前置清单（对象来源 = 最近治理报告稳定小节的「已合并载体残留」；逐对象授权；四态 / `path` / `proof` 落 `dev-notes/governance/<ts>/report.md`），实际演练由 `and-feature-discard` 在治理轮执行；判定表第 7 行据此标注「交治理轮」，[禁止] 在本 change 内写「演练完成」。

- 理由：演练涉及不可逆删除，必须逐对象人工授权；本 change 是 planning + 实现面，不能代行授权。
- 备选「在本 change 内跑一轮演练」（否决）：会绕过 `and-feature-discard` 的授权形态与安全地板（§四）。

### D6 指针只修活跃面；台账行号漂移交 master 侧 `update`

`docs/architecture/contracts/evidence.md` → `docs/reference/contracts/evidence.md` 的修正只做活跃面（归档 change / 历史报告 [禁止] 回改）。F-36 / F-46 关闭依据里的过期行号不在本 change 改台账，而是列入判定表第 8 行的「交 master 侧 `update`」清单（附当前真实行号）。

- 理由：活跃面与历史面分开处理，避免「修历史」引发新的履历争议；台账改由单写者执行。
- 备选「一并回改历史报告」（否决）：违反历史冻结口径，且收益为零。

### D7 1.4 评审结论（本 change 承载，评审轮确认）

- **通道 1 → 通道 2 的 fallback**：`git worktree remove` 在「无未跟踪件、仅含忽略件」时会**静默连带删除**忽略件（spike 3 结论），故判据①「无不可还原内容」[必须] 把忽略件展开到**文件粒度**（`--ignored=matching -uall`，`!! <目录>/` 条目二次展开）并逐件取 `same-path-equal` / `blob-reachable`；缺证据即退通道 3。
- **脏工作区口径**：任何未跟踪 / 忽略 / 修改件 → 不走通道 1，直接走通道 2（逐件取证 → 白名单 `git clean -fd --` / `git restore --` → 移除树 → 删分支）。
- **非目标边界**：不含 registry / ns 回收（归入口 `recycle`）、不含目标机 git 载体之外的写、不含会话删除（只经宿主工具）、不做 `--force` / `-D` 兜底。

- 理由：1.4 的验证形态是「评审无异议记录」，正文已落于 `safety-redlines.md` §三；把结论收在本 design 才能在评审轮被逐条核对。
- 备选「以归档 design §D3 为准」（否决）：归档 design 是当时的推理过程，不含后来 spike 与判据落地后的口径收敛。

## Risks / Trade-offs

- [Risk] 目标机批长期不可达 → 第 2 / 4 / 6 / 9 / 10 / 11 / 12 行停留在「未执行」→ 缓解：判定表逐条带门槛原因，凑够一轮部署后一次跑完；「未执行」不进入关闭依据。
- [Risk] 判定表与归档 tasks 并存造成双口径 → 缓解：判定表成为唯一现状口径，并在 F-65 关闭依据里点名引用；归档 tasks 明确标注「历史冻结」。
- [Risk] 6.2 写死 `deploy.sh` 路径会在下游项目失效（入口路径在 `norms/flow/AGENTS-deploy.md` §三 契约固定，但下游入口可能换实现）→ 缓解：条文只写「经入口 `prune`（形态示例 `deploy/deploy.sh prune …`）」，判据与动词归 §3.2。
- [Trade-off] 13 条全覆盖使本 change 范围偏大 → 接受：三分法把「动手」压到 4 行（1.4 / 6.2 / 6.3 / 9.4 判定表），其余只登记归宿与门槛。

## Migration Plan

1. **判定表先行**：把 D1 表落成 `requirements.md` / 本 `design.md` 的验收基线（本 change 的计划面已含表）；
2. **实现（本地可收口）**：6.2 标准与 skill 文本 → 6.3 文档映射修正与核对 → 6.2 的本地守卫跑通；
3. **评审轮**：按 D7 确认 1.4 结论阈值（无异议记录入 `test-reports/`）；
4. **目标机批**：随部署轮执行第 2 / 4 / 6 / 9 / 10 / 11 / 12 行，逐条 rc 与输出入 `test-reports/`；
5. **台账**：第 8 行判定表交 master 侧 `and-workitem-close` 关闭 F-65 并 `update` F-36 / F-46 行号；[禁止] feature 侧写台账；
6. **回滚**：文本与文档改动可 revert；运行级项无回滚需求（只读 / 有授权门槛）。
