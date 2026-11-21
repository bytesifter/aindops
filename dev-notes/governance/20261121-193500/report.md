# 受控废弃报告 20261121-193500

- 时间：2026-11-21 19:35:00
- 应用：andops
- 执行入口：D:/code/andops（master worktree，`git branch --show-current=master`）
- 入口指纹：`branch=master · worktree=D:/code/andops · host=dsh-desktop(Windows) · session=N/A（宿主不支持会话映射）`
- 候选来源：`dev-notes/governance/20261121-191500/report.md`（按目录名时间戳最新；头部标识「worktree 环境治理报告」+「环境看管规范版本」命中 = `and-env-tidy` 产）
- 受众面：人读面 = 要点 / 候选归纳 / 结果 / 保留；交接面 = `## 候选对象（未合并）`（`and-env-tidy` 的 discard 候选来源）；机器读面 = 无
- 操作档（profile）：apply
- 废弃标准版本：1.8（`skills/and-feature-discard/references/discard-standards.md`）

## 要点（先看这里）

- 候选 **12 项**（乙档 7 / 甲档 4 / 建议保留 1）：已合并本地载体 3 组、目标机 bare 仓已合并分支 ref 4 条、已归档会话 4 条、未合并分支 1 条。
- 已**全部受控删除 C1–C11**（授权口径 = 用户「全部处理」）：本地 3 组载体已回收 + 目标机 4 条分支 ref 已回收 + 4 条会话已删除；**C12 未授权、保留**（未合并且未被 master 取代）。
- 需要你注意：C2（`dsh-e87f0e4b-0e97`）含 **1 件不可还原忽略文件**（`.agents/worktrees/.gitignore`，内容仅 `*`）→ 按**通道 3**（`path=authorized`）删除，丢失清单已列（重建 = 写入一行 `*`）；`C12` 未删，如需废弃请另轮点名「C12 + 理由」。

## 废弃候选（逐个归纳 + 丢失清单）

> 报告 = 菜单非通行证；下列归纳以 git 实读为准，删除前逐对象复验。

### 乙档候选（已合并、内容可还原 · 批量授权）

| 编号 | 对象 | 类型 | 尖端 SHA | 主要内容 | 删除会丢什么 | 是否已被 master 取代 |
|---|---|---|---|---|---|---|
| C1 | W1 `D:/code/andops/.agents/worktrees/closeout-report-conformance` + 分支 `feature/closeout-report-conformance` | local-worktree + local-branch | `cb3cd21720af56ef4369f22e8034b231a34e41b1` | 收口报告合规批（F-06 / F-45 派发树） | 无（`ahead=0`，工作树 `status -uall` 0 行、`--ignored=matching` 0 行 = 通道 1 已干净） | 是（已并入 master，`merge-base --is-ancestor` 成立） |
| C2 | W2 `D:/code/andops/.agents/worktrees/dsh-e87f0e4b-0e97` + 分支 `dsh-e87f0e4b-0e97` | local-worktree + local-branch | `656bc6c9ad236f820d0df219b0915c4ba8225a89` | 通用 scratch worktree（曾承载 `split-ring-planning-two-parts` 嵌套树），现停在旧 master | **1 件忽略文件** `.agents/worktrees/.gitignore`（内容仅一行 `*`；`master` 无该路径、非工具生成目录 → 无 `blob-reachable` / `same-path-equal` 证据）→ **不可还原件 1 件**；重建成本 = 写入一行 `*` | 是（提交全在 master；仅该忽略文件不在版本库） |
| C3 | 分支 `split-ring-planning-two-parts`（无工作树承载） | local-branch | `656bc6c9ad236f820d0df219b0915c4ba8225a89` | 与 `feature/split-ring-planning-two-parts` 同名的无前缀残留分支，指向旧 master | 无（`ahead=0`，无工作树、无 unique 提交） | 是（真实迭代已由 `feature/split-ring-planning-two-parts` 于 `e834e30c` 合入） |

### 乙档候选（目标机 bare 仓已合并分支 ref · 批量授权）

> 数据面 = 治理报告 `## 目标机分支残留（无主）`；本报告已复验：4 条均 `merge-base --is-ancestor` 成立（相对目标机 master `8bd1d6f1`），且**无工作树承载**。

| 编号 | 对象 | 类型 | 尖端 SHA | 主要内容 | 删除会丢什么 | 是否已被 master 取代 |
|---|---|---|---|---|---|---|
| C4 | `~/.andops/repos/andops.git` 的 `feature/article-quality-overhaul` | target-branch（orphan-merged） | `1a6c453829da3fed7d6c6f48f90649bc74c4e6ff` | 文章质量迭代（合并尖端 `0a08e590` 的同支历史 commit） | 无（该 ref 指向已并入 master 的历史 commit；本机无工作树承载） | 是 |
| C5 | 同上 `feature/ledger-systemization` | target-branch（orphan-merged） | `8c03eeb1ff5eec0c7a5a512ed41b643a0ebb9b73` | 台账系统化迭代（合并尖端 `e4230f05` 的同支历史 commit） | 无 | 是 |
| C6 | 同上 `feature/skill-input-hardening` | target-branch（orphan-merged） | `dfcd8e6c...`（`合并尖端 43ee655a` 的同支历史 commit） | skill 输入加固批 | 无 | 是 |
| C7 | 同上 `feature/split-ring-planning-two-parts` | target-branch（orphan-merged） | `7b090969e16833ce7c8d093b3b98f2fdcd366621` | 环规划拆分（合并尖端即本 SHA） | 无 | 是 |

### 甲档候选（已归档会话 · 逐对象授权）

| 编号 | 对象 | 类型 | 大小 / 闲置 | 主要内容 | 删除会丢什么 |
|---|---|---|---|---|---|
| C8 | 会话 `158d7e60-844e-41cf-a117-6d896070e353` | session（已归档） | 42 KB / 0.99 d | 「OpenSpec 适配探索」 | 会话正文（不可恢复；宿主记录 + 检出） |
| C9 | 会话 `32d4b823-f637-41d7-84dc-b03711012142` | session（已归档） | 1.65 MB / 1.27 d | 「版本号改为 1.1/1.2/1.3」 | 同上 |
| C10 | 会话 `b904100d-4653-436b-b1e9-70954bc23a8d` | session（已归档） | 1.86 MB / 1.14 d | 「Workitem dispatch command」 | 同上 |
| C11 | 会话 `e25c25ca-0d24-4939-af5f-6df7e6492d28` | session（已归档） | 2.21 MB / 0.04 d | 「台账系统化裁决批」（本轮 admit 归档） | 同上 |

- 前置：4 条均已归档（`archivedSessionIds` 命中）；删除经 `delete_session`（先 `dry_run:true` 预览）。**只清宿主记录，不删工作树与分支**；`present: true` 表示检出仍在，将如实记录。

### 候选对象（未合并）

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| C12 W3 `D:/code/andops/.agents/worktrees/reclaim-and-fingerprint-scope` + 分支 `feature/reclaim-and-fingerprint-scope`（含远端 ref `a964446d`、目标机工作树、ns `andops-feature-reclaim-and-fingerprint-scope`） | worktree + branch（甲档） | `converge-fingerprint-exclude-face` / `converge-unclean-target-worktree-reclaim` / `upgrade-session-delete-channel`（均**未归档、未合并**） | 待合并（pending_merge）：门禁 evidence 未兑现，需回 `and-feature-qualify` 补证据 + 同步主干（当前 `behind=9`）后重走准入 |

- **C12 归纳**：`ahead=9` 提交（含「指纹排除面收敛」「会话删除通道升级」「目标机工作树回收收敛」与治理演练记录），3 个 change 工件齐备、迭代三件套与证据面齐（`test-reports/latest` 指纹 `901f4ce`）。**删除丢失清单**：9 个未入主干提交、3 个 change 工件、迭代三件套 + 证据面、远端 ref `a964446d`、目标机工作树与 ns。**是否已被 master 取代**：否——其 3 项能力改动均未出现在 master。
- **建议**：C12 **保留**（未合并、且其内容尚未被主干覆盖；并非「已判无价值」对象）。

## 授权与丢弃结果

### 授权口径

- **已授权**：C1–C11（用户回复「全部处理」，覆盖本轮**全部已合并残留 + 已归档会话**面）。
- **未授权**：C12（`feature/reclaim-and-fingerprint-scope`）——授权提问中已显式声明「C12 需点名 + 理由」，用户回复未点名 → 按红线**保留**，不处置。

### 删除结果（四态账 + path / proof）

| 编号 | 对象 | 通道 / path | 尖端 SHA | 结果（四态） | 证据 |
|---|---|---|---|---|---|
| C1 | W1 工作树 + 分支 `feature/closeout-report-conformance` | 通道 1 / `clean`（proof `null`） | `cb3cd21720af56ef4369f22e8034b231a34e41b1` | **已回收** | `git worktree remove` rc=0（无 `--force`）→ 注册消失 + 目录不存在；`git branch -d` rc=0（无上游误拒） |
| C2 | W2 工作树 + 分支 `dsh-e87f0e4b-0e97` | **通道 3 / `authorized`**（含不可还原件 1 件） | `656bc6c9ad236f820d0df219b0915c4ba8225a89` | **已回收**（附丢失清单） | `git worktree remove --force` rc=0（逐对象授权后执行）；`git branch -d` rc=0。**丢失**：`.agents/worktrees/.gitignore`（内容 `*`，已在本报告留痕；非工具生成、无 blob 证据） |
| C3 | 分支 `split-ring-planning-two-parts` | 乙档 / `-d` | `656bc6c9ad236f820d0df219b0915c4ba8225a89` | **已回收** | `git branch -d` rc=0 |
| C4 | 目标机 ref `feature/article-quality-overhaul` | 乙档 / 目标机 `-d` | `1a6c453829da3fed7d6c6f48f90649bc74c4e6ff` | **已回收** | 复验 `ancestor=yes` + 无工作树 → `git -C ~/.andops/repos/andops.git branch -d` rc=0 |
| C5 | 目标机 ref `feature/ledger-systemization` | 同上 | `8c03eeb1ff5eec0c7a5a512ed41b643a0ebb9b73` | **已回收** | 同上 rc=0 |
| C6 | 目标机 ref `feature/skill-input-hardening` | 同上 | `dfcd8e6c...`（`合并尖端 43ee655a`） | **已回收** | 同上 rc=0 |
| C7 | 目标机 ref `feature/split-ring-planning-two-parts` | 同上 | `7b090969e16833ce7c8d093b3b98f2fdcd366621` | **已回收** | 同上 rc=0 |
| C8 | 会话 `158d7e60…` | 甲档 / `delete-session` | — | **已删除** | `delete_session`：`dry_run` 预览通过 → 执行「已完成」；`session-directory: removed`、`projection-cache: removed`、`workspace-accounting: detached`、`archive-registration: unarchived` |
| C9 | 会话 `32d4b823…` | 同上 | — | **已删除** | 同上；另记「检出未删除：`align-release-version-line@…`（已不在磁盘）」= 检出早已不存在 |
| C10 | 会话 `b904100d…` | 同上 | — | **已删除** | 同上 |
| C11 | 会话 `e25c25ca…` | 同上 | — | **已删除** | 同上（该会话为本轮 admit 归档的 `feature/ledger-systemization` 会话） |

- **远端删除单独确认**：本轮**未发生 `origin` 远端删除**（C4–C7 为目标机 bare 仓本地 ref，非远端 origin；C12 的远端 ref 保留）。故无「本地先行、远端后置」的第二段确认需求。
- **载体二分**：C1–C7 均为**已合并**载体 → 乙档批量授权（C2 因含不可还原件降逐对象/通道 3）；C8–C11 为**已归档会话** → 甲档逐对象；C12 为**未合并** → 未授权保留。
- **复验记录**：删除前逐对象复验——C1/C2/C3 分支仍存在、`merge-base --is-ancestor` 成立（=0）、tip 与报告一致（`cb3cd217` / `656bc6c9` / `656bc6c9`）、工作树 `status --porcelain -uall` 0 行；C4–C7 目标机上 `ancestor=yes` 且 `worktrees=0`；C8–C11 `archivedSessionIds` 命中。全部与报告一致，无漂移。

## 保留 / 停

| 对象 | 原因 |
|------|------|
| C12（W3 `feature/reclaim-and-fingerprint-scope`，含本地工作树 / 分支 / 远端 ref `a964446d` / 目标机工作树 / ns `andops-feature-reclaim-and-fingerprint-scope`） | **未授权保留**：未合并且未被 master 取代（9 提交 + 3 change 未入主干）→ 非废弃对象；载体与派生对象保留待其补证据后重走准入。如需废弃，下一轮须点名「C12 + 理由」 |
| 4 条已归档会话的「检出」记录 | C9 的宿主检出记录（`align-release-version-line`）已不在磁盘，属历史注册残留，随会话删除自然 detach，无需另处置 |
| `.agents/worktrees/.gitignore`（master worktree 侧同名忽略文件） | 非 C2 专属：它是**主仓工作区**的忽略规则（内容 `*`），属项目自身工作树约定，[禁止] 本 skill 删除（保留） |

### 终态核查

| 面 | 删除前 | 删除后 | 结论 |
|---|---|---|---|
| 本地分支 | 5（master + 4） | **2**（`master` + `feature/reclaim-and-fingerprint-scope`） | 已收敛 |
| 本地工作树 | 3（M + W1 + W2 + W3） | **2**（M + W3） | 已收敛 |
| 目标机 bare 仓 ref | 6（master + 5） | **2**（`master` + `feature/reclaim-and-fingerprint-scope`） | 已收敛 |
| 目标机工作树 | 2（master + W3） | **2**（master + W3） | 未动（C12 保留，符合授权） |
| 已归档会话 | 11 | **7**（4 条已删，剩 7 条本轮 tidy 新归档） | 已收敛 |
| origin 远端 ref | 1（reclaim） | 1（reclaim） | 未动（C12 保留） |

## 图例

- 短把手：M = D:/code/andops（master worktree）；W1 / W2 / W3 = 上表所列三棵本地工作树（完整路径见各行）。
