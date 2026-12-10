# 受控废弃标准（流程层正文）
> 类型：**标准**

本文档是受控废弃与只读勘察的**流程层正文唯一权威**：定义环境收敛中**受控废弃未合并迭代对象**的判定规则。本文件随 skill 分发（位于 `skills/aind-feature-discard/references/`），skill 运行时直接引用本文件执行。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 废弃**未合并**的迭代对象（甲档）、**已合并载体残留**（乙档，批量授权）与**已合并对象的派生残留**（丙档，ns / 镜像 tag，仅经入口）；主回收（生命终点）归 `aind-feature-admit`，扫描盘点归 `aind-env-tidy`（只读）。[禁止] 在本文件定义主干退出规则。规范判据 [禁止] 复述规范规则正文（对象归属 / 分支派生 / 回收入口只可指针引用 `./norms/flow/AGENTS-deploy.md` §三/§四/§五/§八）。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `aind-feature-discard` skill 分发）
- 执行入口：**master worktree**（非 master 会话拒绝）
- 操作对象：候选清单中经人挑选的**未合并**对象（本地 worktree / 本地分支 / 远端分支 / 会话 / 目标机分支派生，形态判据见 `./norms/flow/AGENTS-deploy.md` §四，`git -C <目录>` 定向）
- 加载条件：执行 `aind-feature-discard` 时加载
- 边界：本文件只收受控废弃约定

## 二、候选来源与报告定位（硬顺序）

[必须] 候选**主来源**为分支台账（`./skills/_shared/worktree_branch_changes.py` 的 `branch_ledger`）的 **C 类孤儿**（未合并 / 无 worktree / 无迭代现场），台账 [必须] 逐条带尖端 SHA；`aind-env-tidy` 治理报告降为**现场补充**（worktree / 会话维度）。执行入口门禁（三源任一即可）：**`aind-env-tidy` 治理报告** / **`aind-feature-admit` 收口报告的「未收敛项」** / **分支台账**；三者皆无 → 停、提示「先出分支台账或执行 aind-env-tidy / aind-feature-admit」。

[必须] 报告定位：在项目根 `dev-notes/governance/` 取**目录名时间戳最新**的 `<YYYYmmdd-HHMMSS>/` 子目录，其 `report.md` 头部标识为 `aind-env-tidy` 产（标题「worktree 环境治理报告」/ 「环境看管规范版本」行）。该目录混有 `aind-feature-admit` / `aind-feature-discard` 报告，[禁止] 误用。[禁止] 依赖文件 mtime 判「最新」——以目录名排序为准。若当前上下文已有 `aind-env-tidy` 贴出的报告链接，[推荐] 用它精确定位。

[必须] **报告 = 菜单，非通行证**：报告是 `aind-env-tidy` 那一刻的快照，只用于**指明看哪些对象**；[禁止] 把报告里的处置结论当作删除许可。删除决策 [必须] 经本 skill 逐对象复验（§四）+ 人工授权。

[必须] **结果节回写与校验**：本 skill 向治理报告补写结果节（或自产废弃报告）后，[必须] 跑 `python skills/_shared/tests/check_report_schema.py --type <governance|discard> --report <本报告>`；非零即停并补写（必填节不得只剩注释 / 占位）。判据见 `./norms/core/report-contract.md` §五（本 skill 只写调用点，不复述判据）。
[必须] **第二候选来源（派生残留）**：治理报告稳定小节 `## 派生残留（无主）`——集群侧对账判为「归属分支已合并或消亡」的派生对象（ns / 镜像 tag）——为本 skill **第二候选来源**；该小节缺失或记「未观测（原因）」→ 本类候选为空，**不阻断**第一类候选流程。[禁止] 把该小节结论当作删除许可（同上「报告 = 菜单」）。派生残留候选的**丢失清单** [必须] 列明 ns 内数据载体（PVC / helm release / pod 等，经只读 `kubectl get` 取证）；[禁止] 以「空集群对象」为由跳过丢失清单。

[必须] **第三候选来源（已合并载体残留，乙档）**：治理报告稳定小节 `## 已合并载体残留（无主）`，或 `aind-feature-admit` 收口报告「异常 / 未收敛项」——已合并、主回收后仍残留的 **git 对象**（远端 `feature` 分支按 `branch_ledger` A 类、目标机工作树、未删净的本地工作树 / 分支），逐条带尖端 SHA。该小节缺失 → 本类候选为空，不阻断甲 / 丙档流程。**乙档 = 已合并且内容可还原**（判据① 全满足，或命中「工具生成忽略物」例外并在报告逐目录列明）：[必须] 批量清单 + **一次**授权，执行前逐条复验 `merge-base --is-ancestor`，漂移即摘出该条、不中止整批。**含不可还原未跟踪 / 忽略件者不适用乙档**——降为**逐对象授权**（形态同甲档，执行走通道 3，`path=authorized`），丢失清单逐条入报告（判据变更 `close-target-worktree-reclaim`，对应 F-38）。

[必须] **第四至第六候选来源**：治理报告三个新增稳定小节，各自独立成候选面、缺失即该类候选为空且**不阻断**既有三类流程——
- `## 目标机分支残留（无主）` → **乙档**（目标机 bare 仓里无工作树承载的分支 ref：已合并孤儿走批量授权，未合并孤儿走甲档逐对象）。
- `## 已归档会话（可删候选）` → **乙档形态**（批量清单 + 一次授权；`archivedSessionIds` 命中且目录仍在；含未入 git 内容者降甲档；「可删候选」[禁止] 读作授权）。
- `## stash 残留` → **甲档**（`git stash` 堆栈；可还原判定指针 `./skills/_shared/references/safety-redlines.md` §三）。

[必须] **会话 / stash 候选 ≠ 授权**：上述两类候选仅指明「值得看」，删除 [必须] 仍按 §四 授权 + 删前复验执行——会话（已归档 + 代码工作已入 git）走批清单 + 一次授权，含未入 git 内容者降逐对象；stash 照旧逐对象；`dry_run` 预览后显式执行。会话删除结果 [必须] 逐条落：会话 id / 代码工作已入 git 判定 / 授权标记 / `dry_run` 预览结果 / 四态；`blocked-host` 记原因并标注「已复查 N 轮」。

## 三、候选清单与归纳

[必须] 从报告稳定小节取候选：`## 候选对象（未合并）` → **甲档**（未合并 master 对象，逐对象授权）；`## 已合并载体残留（无主）` / `## 目标机分支残留（无主）` 的已合并孤儿 → **乙档**（已合并**且内容可还原**，批量授权；含不可还原件者降逐对象授权，走通道 3）；`## 派生残留（无主）` → **丙档**（已合并派生残留，经入口显式指认）；`## 已归档会话（可删候选）` → **乙档形态**（批量清单 + 一次授权；含未入 git 内容降甲档）；`## stash 残留` / `## 目标机分支残留（无主）` 的未合并孤儿 → **甲档**（逐对象授权）。六个小节均为候选的**稳定接口**，[禁止] 按其它散文节名取候选。

[必须] **执行入口不得出现在候选面**：取候选前若在任一候选小节见到 checkout 在 `master` 的工作树（部署基准），视为报告缺陷——按 `./norms/flow/governance-standards.md` 的排除规则回退，不把它当候选、不发起授权。

[必须] 对每个候选**逐个归纳**并展示：

1. **主要内容**：分支名 / 关联 change（若有）及其状态 / 最后提交与日期 / 与 master 的差异概述（相对 `master...<分支>` 的改动文件与主题）/ 未跟踪文件 / 关联会话。
2. **删除会丢什么（丢失清单）**：[必须] 列出未入 master 的提交、未跟踪文件、仅在本地存在的对象、远端分支 ref，以及分支派生（目标机 worktree / ns / 镜像 tag，口径见 `./norms/flow/AGENTS-deploy.md` §四）。
3. **是否已被 master 取代**：[推荐] 检查该迭代的 spec delta / 改动是否已被 master 上其它 change 覆盖，作为「为何可弃」的依据。

[禁止] 归纳中臆造对象内容；以 git 实读为准。

## 四、人挑选、复验与删除

[必须] **人挑选**：把候选（含归纳与丢失清单）呈现给人，由人**逐对象**授权（对象 + 理由）。未授权对象 [必须] 保留、不处置。

[必须] **会话闲置复核门（入批与删除两面）**：会话候选须过闲置门方可处置——① **入批**：`idle ≥ idle_days` 者才进候选批清单，未过线者不入批；② **删除时刻**：对每个已授权会话 [必须] **复验实时 `idle`**（清单可跨轮滞留，「当时过线」不等于「删除时过线」），未过线 → 拒收、记 `blocked-human`、保留交人判，**不计异常**。`idle_days` 解析链与阈值口径指 `./governance-standards.md` §五（本处不复述数值与源链）。admit 轮刚归档的活跃会话因此不可在同一轮进入删除批。

[必须] **逐对象复验（删前）**：对每个被授权对象，删除前 [必须] 以 git 实读复验其**实时**状态与报告/归纳时一致：

- 本地分支仍存在；
- `merged_to_master` 仍为**假**（若已为真 → 停、归 `aind-env-tidy` / `aind-feature-admit`）；
- 工作树脏否 / 提交 tip 无未预期新增（有变化 → 停、重报）；
- 远端 ref 存在且 sha 未变；
- 会话仍存在；
- 会话候选：**实时 `idle` ≥ `idle_days`**（见上条闲置复核门；未过线 → 拒收并记 `blocked-human`）；
- **派生残留候选**（来自 `## 派生残留（无主）`）：ns / 镜像 tag **仍在**；归属标注（`*-ns-owner`）与报告**归属分支一致**；未被他人处置（仍被判「无主」——若归属分支已复活为活迭代 → 停、保留）。

任一不符 → 该对象**停**、报告；[禁止] 按过时信息删除。

[必须] **删除序列**（每个对象；[必须] 本地先行、远端后置）：

```
1. 本地 worktree（如有）：**与承载对象无关**——`git worktree remove <路径>` 或宿主受控入口（如 `DELETE /api/worktree {projectID, directory, force:false}`）；选定一个后 [禁止] 混用，[禁止] `--force`
    —— 删除后空壳目录节点删不掉（注册已移除 + 目录空 + 宿主锁）→ 用 `python skills/_shared/worktree_shell_clean.py <目录> [--repo <主仓>]` 退避重试并记 `blocked-shell`；判据指 `./norms/core/reclaim-contract.md` §三（本步只写调用面，不复述判据）。
     —— opencode 宿主：本地工作树归其注册表管理（projectID 为完整 id，见 ./skills/_shared/references/inventory-contract.md）
     —— [禁止] 用 git worktree remove 删 OpenCode 工作树（会制造不可删孤儿）
     —— dsh 宿主：无工作树注册表，`git worktree remove` 即完整处置（无孤儿记录可留）
     —— 脏 / 未跟踪导致拒绝时，经授权方可 force:true
2. 本地分支：git branch -D <分支>            （未合并 → 需授权，见红线 §四）
3. 远端分支：git push <remote> --delete <分支>  （[必须] 单独确认，见下）
4. 会话（如有）：opencode 宿主执行 `opencode session delete <id>`；
   dsh 宿主经宿主工具 `delete_session`——先确认会话已归档（未归档先 `archive_session`）、并确认其工作树代码工作已入 git，
   再 `delete_session(dry_run:true)` 预览计划，最后显式 `delete_session(dry_run:false)` 执行；
   工具不可用 → 记 `N/A（通道不可用）` 并引导人工，
   [禁止] 直接删 ~/.dsh/sessions 下的会话文件（不可逆且绕过 DSH 自身状态账）
   —— 会话删除只清宿主记录，不删工作树与分支；结果 `present: true` 表示检出仍在，[必须] 如实记录
5. 分支派生对象：目标机 worktree 归 skill（ssh 直驱目标机 git worktree remove）；
   ns + 镜像 tag 归标准入口 recycle --env <active> --branch <分支>（幂等，见 ./norms/flow/AGENTS-deploy.md）
6. 已合并派生残留（来自「派生残留（无主）」小节）：[禁止] 触碰其 git 对象（分支 / worktree
   已归 aind-env-tidy / aind-feature-admit）；仅经标准入口显式指认形态
   `recycle --env <活跃环境> --ns <ns> --branch <分支>` 回收
   （归属断言以标注分支为准、幂等；[禁止] 本 skill 直连集群执行变更，见 ./norms/flow/AGENTS-deploy.md §三/§八）
```

[必须] **远端删除单独确认**：第 3 步 [必须] 在本地删除完成后、单独向人确认；[禁止] 与本地删除合并为一次授权。

[禁止] 删除**当前会话**所在的 worktree；[禁止] 未经授权使用 `-D` / `--force` 绕过 git 拒绝。

## 五、对象清单与归属

[必须] 对象归属矩阵、可删性判据与四态账的唯一权威见 `./skills/_shared/references/reclaim-contract.md`；本文件只写**本 skill 的执行细则**（甲 / 乙 / 丙档的授权形态与删除序列），[禁止] 复述其正文。

| 对象 | 归属 | 说明 |
|------|------|------|
| 本地 worktree | **本 skill**（甲档未合并 / 乙档已合并残留） | **与承载对象无关**：`git worktree remove` 或宿主受控入口皆可；判据见 `./skills/_shared/references/safety-redlines.md` §三；[禁止] `--force` |
| 本地分支 | **本 skill**（甲档 / 乙档） | 未合并经甲档（经授权 `-D`）；已合并经乙档 `-d`（先去 upstream 误拒，[禁止] `-D`） |
| 远端分支 | **本 skill**（甲档 / 乙档） | 甲档单独确认后 `push --delete`；乙档批量清单 + 一次授权 + SHA 留痕 |
| 会话 | **本 skill**（实删唯一入口；乙档形态：批清单 + 一次授权；含未入 git 内容降甲档） | opencode：`opencode session delete`（经授权，不再要求「先固化」）；dsh：经宿主工具 `delete_session`（前置已归档 + 代码工作已入 git + **闲置 ≥ `idle_days`（删除时刻复验实时值）**；先 `dry_run:true` 预览再显式执行），只清宿主记录、不删工作树与分支；tidy 只归档与出清单、显式交接本 skill，不执行实删；工具不可用记 `N/A（通道不可用）` 引导人工（能力表见 `./skills/_shared/references/inventory-contract.md`，[禁止] 直接删 `~/.dsh/sessions` 文件） |
| 目标机 worktree（分支派生） | **本 skill**（乙档已合并 / 甲档未合并） | ssh 直驱目标机 git `worktree remove`（[禁止] `--force`；派生判据 `./norms/flow/AGENTS-deploy.md` §四） |
| ns + 镜像 tag（分支派生） | **标准入口**（丙档） | `recycle --env <active> --ns <ns> --branch <分支>`（显式指认形态；[禁止] 本 skill 直连集群；判据 `./norms/flow/AGENTS-deploy.md` §三 / §八） |
| 目标机 bare 仓分支 ref（无工作树承载） | **本 skill**（乙档已合并孤儿 / 甲档未合并孤儿） | 判据 = `./skills/_shared/references/reclaim-contract.md` §二（对**本地** master 的 ancestor 成立）；删除前**先探 `%(upstream)`**：有 upstream 且 upstream 已合并 → git 按 upstream 判、与基线无关，直接 `-d`；**无 upstream** → 判据回退为 HEAD（bare `master`），基线陈旧即假拒 → 先基线对齐（经基准工作树 `--ff-only`，前后 SHA 留痕）再 `-d`。拒绝归因两态——`baseline-stale` 重试对齐、`unmerged` 保留记因（[禁止] 就地 `-D`）；未合并孤儿经甲档授权 `-D`；[禁止] 触碰部署基准 `master` 与 `~/.aindops/worktrees/aindops/master` |
| stash | **本 skill**（甲档） | `git stash drop <ref>`（逐对象授权；可还原判定指针 `./skills/_shared/references/safety-redlines.md` §三；不可还原 [必须] 展示丢失清单） |

[必须] **授权单元（F-87，本 skill 的执行口径）**：一个回收对象 = 「工作树（如有）+ 其 checkout 的分支 ref（本地 / 目标机 bare 侧）」。候选清单 [必须] 按**单元**立目，成员列名（含尖端 SHA、合并判定、`orphan-after-removal` 标记——即该 ref 将随树删除而失去承载）；**一次授权覆盖单元内全部成员**，ref [禁止] 另起一轮授权。执行顺序 = 先删工作树（释放 checkout）、再删 ref；逐成员独立记四态，任一失败不连坐其余成员。可删性判据仍按 `./skills/_shared/references/reclaim-contract.md` §二，本单元只解决**授权与候选面**，不放宽任何门槛。

[必须] **「迭代载体 / 残留」二分与三档授权**：已合并对象的 **git 对象** [禁止] **逐对象废弃**（甲档）；仅可经**乙档批量兜底**回收（批量清单 + 一次授权 + 全量尖端 SHA）。其**派生残留**（`ns` / 镜像 tag）[必须] 仅经上表显式指认形态回收（丙档）。承载理由：无损对象不需要逐对象仪式，但远端删除不可回滚，授权形态变、门槛不降。对象归属与术语见 `./norms/flow/AGENTS-deploy.md` §五、§八。

[必须] **乙档删除序列（已合并迭代载体，无损）**（步骤 1 / 2 / 4–7 按**授权单元**成对执行：树与其实 ref 同批授权、先树后 ref）：
1. **本地工作树**：按 `./skills/_shared/references/safety-redlines.md` §三 判通道——**通道 1**（无未跟踪 / 无忽略 / 无修改件）直删；**通道 2**（有件但逐件带 `same-path-equal` / `blob-reachable` 证据，**忽略件并入判定**）先取证（`git status --porcelain --ignored=matching -uall` 展开到文件粒度，`!! <目录>/` 条目再递归展开；清单 `path | blob | proof` 落报告）→ `git clean -fd -- <白名单路径…>` / `git restore -- <白名单路径…>` → `git worktree remove <路径>`；**含不可还原件** → 通道 3（甲档逐对象，保留 + 丢失清单）。与承载对象无关（`git worktree remove` 或宿主受控入口皆可），[禁止] `--force`、`[禁止]` `git clean -x`、`[禁止]` 手写通配白名单。
2. **本地分支**（已合并）：先摘除过期 upstream 误拒（探 `%(upstream)` → 有则 `git branch --unset-upstream <分支>`）→ `git branch -d <分支>`（`-d` 仍把关；全程 [禁止] `-D`）。该序列 [禁止] 视为「绕过 git 拒绝」。
3. **目标机基线对齐**：读 bare `master` 与 `origin/master` 尖端，落后即经基准工作树快进（`fetch origin master` → `merge --ff-only FETCH_HEAD`，只快进不改写）；前后 SHA 双留痕。判据与归因正文见 `./skills/_shared/references/reclaim-contract.md` §二，本序列不复述。
4. **目标机工作树**：ssh 直驱 `git worktree list` 求差 → `git worktree remove`（[禁止] `--force`，拒绝即该对象停）。
5. **目标机 bare 仓分支 ref**：先探 `%(upstream)`——有 upstream 且已合并即 `-d` 直接可过（git 按 upstream 判，与基线无关）；无 upstream 则判据回退为 HEAD，先做步骤 3 再 `git -C <bare> branch -d <分支>`。被拒按两态归因——`baseline-stale`（本地 ancestor 判据通过）重试步骤 3 后重删；`unmerged` 保留 + 记因，[禁止] 就地 `-D`。未合并孤儿仍经甲档逐对象授权。
6. **远端分支**：`git push <remote> --delete <分支>`，[必须] 删除后复核远端 ref 消失；SHA 已在报告留痕。
7. 每条结果记四态（`已回收` / `已不存在` / `不应删（附因）` / `失败`）+ `path`（`clean` / `whitelist` / `authorized`）与 `proof`（`same-path-equal` / `blob-reachable` / `null`）；四态闭集不变，`path` 只是通道投影。

## 六、报告要求

[必须] 每次受控废弃产出**废弃报告**并落盘至项目根 `dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（时间戳子目录 + 固定文件名，判据 `./norms/core/AGENTS-docs.md` §1.8）。[必须] 分两次写同一文件：**总览节**（候选 + 逐个归纳 + 丢失清单）先落盘 → 删除 → **结果节**（授权 / 删除结果 / 保留 / 停）补落。

[必须] 报告结构以 `./skills/_shared/templates/governance-report.md` 为基础，含「废弃候选（逐个归纳 + 丢失清单）」「授权与丢弃结果」「保留 / 停」节；候选呈现复用治理报告模板的**稳定小节**口径 `## 候选对象（未合并）`。报告作为证据留存，[必须] 独立于被删除的会话存在。

[必须] **执行中发现的缺陷登记**：废弃执行中发现的需入台账事项 [必须] 委托 `aind-workitem-register` 登记 / `aind-workitem-grade` 定级（master 侧单写者）；本文件不复述评分 / 状态逻辑。台账为只读投影：写入一律经 `ledger.py append`（register / grade 内部承接），[禁止] 直接编辑 `issues.md` / `backlog.md`（判据 `./skills/aind-workitem-register/references/ledger-standards.md` §九）。

[必须] **产物必达**（`./skills/_shared/references/base-definition.md` §二）：运行末以**显式路径**提交本轮自己产出的废弃报告并推送（`git -C <master worktree> add <报告路径>` → commit → HEAD 领先 `origin/master` 时 `push`）；[禁止] `git add -A`。提交 / 推送失败 → 记账（报告已在盘上），不阻断流程。

## 七、停止纪律

[必须] 仅「目标塌」时停：入口不符 / 无 `aind-env-tidy` 报告 / 单对象复验不一致 / git 写失败 / 调用者中断。其余失败记账 + 继续到出报告（[禁止] 因单对象失败丢弃整套流程的记录）。

[必须] **无运行时三态（派生残留回收）**：入口未声明（`./norms/flow/AGENTS-deploy.md` §七①）/ 未就绪（②）/ 无运行时（③）→ 派生残留的入口回收 [必须] 记「未执行（原因）」并继续其他对象（不阻断）；已授权未执行的对象 [必须] 在报告「保留 / 停」节标注，留待下轮 discard 复验后再驱动。

## 九、通道分流演练（判据）

[必须] 演练用于证明三条通道（判定）可执行，**不改变授权门槛**；**真实删除归准入后的本 skill**（feature 侧不持删除权，`./skills/_shared/references/safety-redlines.md` §一 / §五）：

- **对象选择**：取自最近一份环境治理报告的稳定小节（`## 已合并载体残留（无主）` / `## 目标机分支残留（无主）`），通道 1 / 2 / 3 **各 ≥1**；每对象 [必须] 经人**逐对象**授权。
- **逐条记载**：四态（`已回收` / `已不存在` / `不应删（附因）` / `失败`）+ `path`（`clean` / `whitelist` / `authorized`）+ `proof`（`same-path-equal` / `blob-reachable` / `null`）+ 目录 / 尖端 SHA；取值闭集与 `./skills/_shared/references/reclaim-contract.md` §三 一致（[禁止] 自造第五态或新 proof 值）。
- **失败纪律**：git 拒绝即该对象停、记原因、继续其他对象；[禁止] `--force` / `-D` / `clean -x` 兜底。
- **证据落点**：`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（与「结果节」同文件），作为 F-65 门槛项 9.2 的执行证据；演练结论 [必须] 回写台账（F-65 / F-38；master 侧单写者）。

## 八、默认值与档位

- 报告目录：**`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`**（skill 内置）
- 报告保鲜期：**不设**（由 §四 逐对象复验兜底）
- `profile`：`apply`（默认，盘点 + 人挑选 + 删除）/ `report-only`（只盘点、只归纳、不动手）

两档 [禁止] 放宽安全红线（共享块见 `./skills/_shared/references/safety-redlines.md` §四）。

**最后更新**：2026-12-10
**版本**：2.2
**相关文件**：../SKILL.md（执行步骤）、./skills/aind-env-tidy/references/governance-standards.md（候选来源）、./skills/_shared/references/safety-redlines.md（破坏性红线）、./skills/_shared/references/base-definition.md（运行时基础定义）、./norms/flow/AGENTS-deploy.md（对象归属 / 分支派生）
