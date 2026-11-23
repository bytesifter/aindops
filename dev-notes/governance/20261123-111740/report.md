# 受控废弃报告 20261123-111740

- 时间：2026-11-23 11:17:40（Asia/Shanghai）
- 应用：andops
- 执行入口：M = `D:\code\andops`（master worktree，`git branch --show-current`=master，HEAD=906fc919b146657598e74614b55ad9bc7936dde8）
- entry_fingerprint：branch=master · worktree=`D:\code\andops` · host=Windows 执行机（机器声明面 `.dsh/machines/active`=101）· session=41091d36-ff5b-452e-bbbb-468ca646b2da
- 输入（候选来源）：`dev-notes/governance/20261123-091116/report.md`（and-env-tidy 治理报告，头部标识核验通过；目录名最新；`inventory_scope`=全量口径）
- 报告 = 菜单：所有对象删前逐对象复验实时状态（§四），报告结论不当作删除许可
- 档位（profile）：apply
- 废弃标准版本：discard-standards 1.9

## 要点（先看这里）

- 候选面：乙档已合并载体残留 2 类（本地分支 1 + 目标机工作树 1）+ 目标机已合并孤儿分支 3（另提议同批 1 条：docs-restructure 分支随工作树移除转孤儿）；甲档未合并 / 丙档派生残留 / 已归档会话 / stash 均空集。
- 本轮动作：授权 3/3 组全批通过（2026-11-23 会话逐组确认），删除 6 对象全部「已回收」，终态复核收敛（本地与 bare 仓均仅剩 master）。
- 未完成 / 异常：无停对象、无 git 拒绝；`dev-notes` 空壳目录（101，0 文件）仍待物主清理（上轮 tidy 报告已交办，本轮复核无变化）。

## 废弃候选（逐个归纳 + 丢失清单）

### 候选 1：本地分支 `align-skill-capability-surface`（乙档）

- 主要内容：tip `a98a3134f6a9cd407b9fb91424e5c69cea579a94`（2026-11-22 09:22，主题「docs(discard): 受控废弃报告 20261122-091905」）；已并入 master（`merge-base --is-ancestor` exit 0，0 领先 / 72 落后）；无工作树占用、无 upstream、无远端同名 ref。
- 删除会丢什么：**无**——0 领先提交；无远端 ref；其提交内容（上一轮废弃报告）已在 master（`dev-notes/governance/20261122-091905/`）。
- 是否已被 master 取代：是（报告文件已在 master 入库）。
- 删除序列：`git branch -d`（`-d` 把关；无 upstream 无需摘除）。

### 候选 2：目标机工作树 `/root/.andops/worktrees/andops/feature/docs-restructure`（乙档 · 通道 2 白名单）

- 主要内容：feature/docs-restructure（change adopt-ring-three-parts / converge-docs-taxonomy / add-product-philosophy，已归档）的 qualify 取证现场，tip `f4482c30eb6dacbd7ff0caf892f9f80634c61983`（2026-11-22 17:26）；上轮 admit 回收被 git 拒绝（C 表 target-worktree-1 blocked），本轮治理报告列为残留。
- 逐件取证（`git status --porcelain --ignored=matching -uall` 展开到文件粒度）：
  - **未跟踪 16 件**（`path | blob | proof = same-path-equal`，对照 master `ls-tree -r`）：latest/checks/shell-syntax.json（2b775389）、latest/unit/andops/report.md（1b638a15）、latest/unit/andops/summary.json（2bff1736）、latest/unit/cli/report.md（e23fb9e5）、latest/unit/cli/summary.json（12a5d8e3）、runs/20261122-180813-f28af3c/unit/andops/junit.xml（c20daa51）、…/rc.txt（17842197）、…/summary.json（2bff1736）、runs/20261122-180830-f28af3c/unit/cli/junit.xml（5871da1b）、…/rc.txt（17842197）、…/summary.json（12a5d8e3）、runs/20261122-180910-f28af3c/checks/shell-syntax/shell-syntax.json（ce7fc25a）、…/shell-syntax.rc（3a7c69ce）——13 件与 master 同路径 blob 逐一相等；**3 件空 `.handle`**（e69de29b，空 blob 普适可达，proof = blob-reachable）。
  - **修改 2 件**：cli/dist/commands.js（664d2920）、cli/dist/opencode.js（64e4658f）——≠ master / 分支 tip 任何可达版本（master 为 137626e7 / cec44a1a）→ 判据② **工具生成生成物例外**：`cli/package.json` `"build": "tsc -p tsconfig.json"`、`"test": "npm run build && node --test …"`（每次测试先重建 dist）；上轮 admit T2 对同两文件同判例（`dev-notes/governance/20261122-191207/report.md`：按判据②例外恢复至 HEAD）。处置 = `git restore --` 回 HEAD，仅丢弃可再生编译产物。
  - **忽略目录 9 个**（例外三条件核查：`.gitignore` 覆盖 ✓（status `!!`）、无受跟踪文件 ✓（逐目录 `ls-files` = 0）、工具生成不承载人工改动 ✓）：.pytest_cache（5 件）、cli/node_modules（248 件）、__pycache__ ×7（19/1/1/61/1/2/1 件），合计 339 件。
- 删除会丢什么：仅 2 件可再生 tsc 编译产物（源码已入 master，`npm run build` 可复现）与空 `.handle` 文件；16 件证据已在 master（`dev-notes/feature/2026.11.22-docs-restructure/test-reports/`）。
- 是否已被 master 取代：是（分支内容与证据均已随 merge ecf0a8fb 入 master）。
- 删除序列（通道 2）：`git clean -fd -- <16 件路径>` → `git restore -- cli/dist/commands.js cli/dist/opencode.js` → `git worktree remove <路径>`（ssh 直驱；[禁止] `--force` / `clean -x`；拒绝即该对象停）。

### 候选 3：目标机 bare 仓分支 ×4（乙档孤儿 ×3 + 随候选 2 转孤儿 ×1）

- feature/align-skill-capability-surface（a284f2bb3b2f87f0eefa1b90234a3aefe252f47d）：治理报告列明孤儿已合并（对本地 master）；bare 仓无工作树承载。
- feature/reclaim-and-fingerprint-scope（c939777ed2a200a311c2e9b5993e1ac1abb9e587）：同上（behind_master=85）。
- feature/skill-evidence-engine（4321c10dc0a7946ddcda8bf4046d76b5e7f3e6f0）：同上（behind_master=59）。
- feature/docs-restructure（f4482c30eb6dacbd7ff0caf892f9f80634c61983）：报告列为其工作树（候选 2）的载体分支，工作树移除后转孤儿——同批提议一并删除（源自同一报告条目）。
- **关键事实（复验实测）**：bare 仓 master 滞留 `8bd1d6f1`（2026-11-21），4 条分支对 bare master `merge-base --is-ancestor` 均为**假**（合并发生于 11-22 的本地 master）→ bare 侧 `branch -d` 将拒绝 → 删除需授权 **`-D`**（甲档形态授权，仅用于本批经授权对象）。
- 删除会丢什么：**无真实丢失**——4 条尖端提交均已并入本地 master 且随 `origin/master` 推送（gitee）；bare master 滞后导致的 `-d` 误拒不是内容未合并。bare 仓 `master` 分支与 `~/.andops/worktrees/andops/master` [禁止] 触碰。
- 是否已被 master 取代：是。
- 删除序列：ssh 直驱 `git -C /root/.andops/repos/andops.git branch -D <分支>`（经授权；删后复核 ref 消失）。非「远端 push --delete」形态（gitee 远端无这些分支），无单独远端确认步骤。

### 空集候选（落行备查）

| 稳定小节 | 候选数 | 说明 |
|---|---|---|
| 候选对象（未合并） | 0 | 甲档候选空集 |
| 派生残留（无主） | 0 | 丙档候选空集（集群无 andops ns） |
| 已归档会话（可删候选） | 0 | 4 条已由上轮 tidy 经授权删除 |
| stash 残留 | 0 | 空集 |

## 授权与丢弃结果

- 授权形态：乙档批清单 + 一次授权（2026-11-23 11:40 会话逐组确认，①②③ 全选）；目标机分支 `-D` 为批内显式授权项（理由：bare master 滞留 8bd1d6f1 致 `-d` 误拒，内容已并入 origin/master 无真实丢失）。
- 删前复验：三组全部与归纳一致（① tip a98a3134 仍已合并；② tip f4482c30、状态 30 行与取证同态；③ 4 ref 与记录 SHA 逐一相符、bare master 未动）→ 准予执行。

| 对象 | 类型 | 授权 | 通道 | 四态 | path | proof | 删后复核 |
|------|------|------|------|------|------|-------|----------|
| align-skill-capability-surface（本地分支，a98a3134） | local-branch | 批清单一次授权 | 通道 1 | **已回收** | clean | null | `branch -d` exit 0（was a98a3134）；本地 refs 仅剩 master |
| /root/.andops/worktrees/andops/feature/docs-restructure（f4482c30） | target-worktree | 批清单一次授权 | 通道 2 | **已回收** | whitelist | same-path-equal ×13 + blob-reachable ×3（空 .handle）+ 工具生成例外 ×2（修改件） | `clean -fd` 移除 2 证据目录（16 件）→ `restore` 复位 2 修改件 → 状态 0 → `worktree remove` exit 0；注册仅剩 master、目录已消失 |
| feature/align-skill-capability-surface（a284f2bb，bare） | bare 分支 | 批内显式 `-D` 授权 | 甲档形态 | **已回收** | authorized | null（内容已并入 origin/master） | `branch -D` 成功（was a284f2bb）；refs 仅剩 master |
| feature/reclaim-and-fingerprint-scope（c939777e，bare） | bare 分支 | 同上 | 甲档形态 | **已回收** | authorized | null（同上） | 删除成功（was c939777e） |
| feature/skill-evidence-engine（4321c10d，bare） | bare 分支 | 同上 | 甲档形态 | **已回收** | authorized | null（同上） | 删除成功（was 4321c10d） |
| feature/docs-restructure（f4482c30，bare） | bare 分支 | 同上 | 甲档形态 | **已回收** | authorized | null（同上） | 删除成功（was f4482c30） |

- 无远端 `push --delete` 动作（gitee 远端无这些分支；bare 仓删除归 skill ssh 直驱），无单独远端确认步骤。
- 生命周期投影：冻结 C 表（`dev-notes/feature/2026.11.22-docs-restructure/lifecycle.json`，[禁止] 回改）的 target-worktree-1 行 state=blocked → 本报告记录对象已删除（复核：注册与目录均消失）；按 `lifecycle-object-contract.md` §4.3 语义推进为 deleted，owner=discard / 动作=delete。

## 保留 / 停

| 对象 | 处置 | 原因 |
|------|------|------|
| bare 仓 master 分支（8bd1d6f1） | 保留 | [禁止] 触碰部署基准 master（标准 §五） |
| /root/.andops/worktrees/andops/master（master 工作树） | 保留 | 部署主干工作树，durable |
| 101:/root/.andops/worktrees/andops/dev-notes/（空壳，0 文件） | 保留（物主清理） | owner=入口/人；上轮 tidy 报告「声明落点之外的游离物」已交办，本轮复核仍 0 文件、无变化 |
| /root/.andops/worktrees/andops/feature/（空目录） | 观察项 | 工作树移除后遗留空目录（0 文件，本次 `find` 复核）；预期随下次部署供给复用或由物主清理 |
| 本轮全部空集候选（甲档 / 丙档 / 已归档会话 / stash） | 不适用 | 候选空集 |

- 停对象：无（无复验不一致、无 git 拒绝、无调用中断）。
- 台账登记：本轮无新增缺陷（通道分流按标准执行，判例引用既有 F-138 / 判据② 例外先例）；上轮 tidy 已登记 F-157 / F-138 / F-137 不重复。
