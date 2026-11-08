# 收口、看管与废弃 skill 操作手册

> 面向**运行者**（团队开发者 / AI agent）：如何用 `and-feature-qualify` → `and-feature-admit` → `and-env-tidy` →（受控废弃 `and-feature-discard`）（+ 发布占位 `and-version-release`）完成一轮「开发 → 验证 → 集成 → 环境看管 → 受控废弃」。
> 行为标准（权威）在各 skill 内部的 `references/`；本手册只讲**怎么用、何时用、交接什么**。

## 一、skill 一览

| skill | 执行入口 | 操作对象 | 产物 |
|-------|----------|----------|------|
| `and-env-ready` | **当前项目**（源仓库 / 下游，可分发） | 当前项目的**五个面**（配置 / skill / 机器 / 项目实现 / 制品） | 就绪度报告（读面）；配置声明的智能修复；整备（经入口预热 + 生成声明） |
| `and-feature-qualify` | **非 master** worktree（`feature/<change>` 或游离态） | 当前 worktree | `dev-notes/feature/<迭代>/test-reports/`；已推 feature 分支 |
| `and-feature-admit` | master worktree（唯一合并 / 归档 / 收口主干结构） | feature 分支 / master / change / **分支派生对象（目标机工作树 + ns + 镜像）** / 本地工作树 + 分支 | `dev-notes/governance/<ts>/report.md`；`dev-notes/test-reports/<master>/` |
| `and-env-tidy` | master worktree | 全部**本地**工作树 / 分支 / 会话（含游离态）+ 目标机分支派生对象（审计） | `dev-notes/governance/<ts>/report.md` |
| `and-feature-discard` | master worktree（硬顺序于 `and-env-tidy` 之后） | 候选清单中经人挑选的**未合并**对象（本地 worktree / 本地分支 / 远端分支 / 会话 / 分支派生） | `dev-notes/governance/<ts>/report.md` |
| `and-machine-manage` | **仅 andops**（`.opencode/skills/and-machine-manage/`，不分发） | 机器域：`.opencode/machines/` 声明机器的**供给 / 修复 / 观测（只读）/ 执行**（显式、用户输入驱动）；供给含**人面向面**（本地 registry UI，声明 `REGISTRY_UI`） | 机器可读结果；首验证据落 `dev-notes/test-reports/` |
| `and-localenv-govern` | **本地执行主机**（agent 独跑；仅本仓，不分发） | 本机 agent 开发环境声明边界内的垃圾对象（`clean`）与可搬移对象（`migrate`，需显式） | `dev-notes/host/<hostname>/`（result.json + 报告 + 账本 + 建议箱） |
| `and-version-release` | —（**占位 · 未实现**） | — | 被调用即停下报告，不做任何事 |

> 执行入口 = 在哪跑；操作对象 = 作用于谁。两者正交。

> **报告归属（产物必达）**：每个 skill 运行末以**显式路径**提交并推送**本轮自己产出的报告**——`and-feature-qualify` 推送前随分支提交；`and-env-tidy` / `and-feature-discard` 提交并（领先则）push master；`and-feature-admit` 收口分**两段提交**（T1 结构 + 报告骨架 → 集成验证 → T2 追加证据）。[禁止] `git add -A`。共享不变量见 `../../skills/_shared/references/base-definition.md` §二。

## 二、生命周期

```
[and-env-ready] 五面只读诊断(配置/skill/机器/项目实现/制品) -> 智能修复配置声明 -> 整备(经入口 warm/生成声明) -> 复检为绿 -> 就绪度报告
   |            （前置·项目侧：and init/update 之后、进入环路之前；可随时重跑，幂等）
   v
开发(feature worktree)
   |
   v
[and-feature-qualify]  固化 -> 合 master -> 冲突 -> 一致性核对 -> 推送分支 -> 检出+部署(三态) -> 测试(三态) -> 报告 -> 再次推送
   |  证据: dev-notes/feature/<迭代>/test-reports/  +  已推分支
   v
[and-feature-admit]  门禁(消费报告) -> merge --no-ff -> 回收(目标机 worktree 归 skill + recycle(ns+镜像)) + 删本地工作树/分支 + 核查 -> 归档 -> 收口提交/发布 -> master 集成验证(检出 master + 部署)
   |  证据: dev-notes/governance/<ts>/report.md + dev-notes/test-reports/<master>/
   v
[and-env-tidy]  盘点 -> 落报告总览(动手前) -> 游离态固化 -> 清理审计 + 兜底(git worktree list 求差 + recycle ns/镜像) -> 补报告结果
   |  证据: dev-notes/governance/<ts>/report.md
   v
[and-feature-discard]  读 tidy 报告(候选) -> 逐个归纳(丢什么/是否已被取代) -> 人挑选 -> 逐对象复验 -> 受控删未合并分支/远端 + 分支派生
   |  证据: dev-notes/governance/<ts>/report.md
```

- **交接两处**：**verify → integrate**（`dev-notes/feature/<迭代>/test-reports/` + 已推分支）；**tidy → discard**（tidy 治理报告 = discard 候选来源）。
- **governance 是旁路**：不接在链上，随时可跑（看管本地残留、回收过期会话）。
- **受控废弃须在 tidy 之后**：无 tidy 报告 → discard 停、提示先跑 tidy；报告是菜单，删前逐对象复验。
- **worktree 的 `.opencode/` 由 git 提供**：`and init` / `and update` 在 linked worktree 内拒绝，`and update --all` 默认跳过并移出登记表（`--include-worktrees` 为显式逃生口）；feature worktree 的 CLI 面随分支检出与合并天然一致。

## 三、各步要点

### and-env-ready（项目侧，智能诊断与配置自理）

1. 入口：**当前项目**（源仓库 / 下游均可，可分发）；`and init` / `and update` 之后运行，使其他 and-* skill 与项目入口可用。
2. **只读五面诊断**：配置（指针 / 声明面 `active`+`env` / 机器声明面 / 执行环境面 / 项目层面 `deploy/envs/` + `deploy/project.yaml`）· skill（工具面 / 漂移）· 机器（经**只读面**入口 `check --json`）· 项目实现（入口契约的**可观测形态**）· 制品（镜像清单齐备 / 命名合规）——逐面绿 / 红 / 跳过 + 原因，产出**就绪度报告**。
3. **语义判定**：适用性（以声明 `env` 为准，不再存在性推断）· 自洽（`active` ↔ `machines/<active>.env`、机器键 schema）· **线画在性质**——配置问题可修，能力问题（实现 / 运行态）只报告 + 引导；机器与项目实现**只读诊断形态**、[禁止] 改实现 / 动机器。
4. **智能修复 / 整备**：对红项，AI 生成 / 修正声明（白名单内 · 经确认 · 幂等），**复检为绿**才算完成；**整备**经**入口**驱动（制品红项 `warm`、缺失声明 `machines/active` + `deploy/project.yaml` 生成），[禁止] 自行推镜像 / 动机器；机械安装归 `and` CLI、机器写归 `and-machine-manage`、**制品清理归 `and-env-tidy`**（本 skill 不碰）。
5. 只读脚本：`bash skills/and-env-ready/scripts/checks/check.sh [--json]`；命名空间派生 `skills/and-env-ready/scripts/declaration/derive-namespace.sh`；标准权威 `skills/and-env-ready/references/readiness-standards.md`。

### and-feature-qualify（feature 侧）

1. 入口：当前会话在**非 master** worktree，且有代码修改。
2. **前置门禁**：当前 worktree 携带的 changes（命名匹配 ∪ diff 派生 ∪ **工作树未提交 / 未跟踪**，由 `_shared/worktree_branch_changes.py` 取）判**三态**（`_shared/worktree_merge_check.py --completeness-only`）——`complete` 放行；`incomplete` **列出未完成任务 + 交人判**（apply 没做完=停 / archive 阶段=放行）；`undecidable`（空集，或任务数不可信）**交人判、不得空集放行**；判定与理由留痕。
3. 闭环：固化（游离态先落分支；仅当有改动才 commit）→ merge master → 冲突（机械自动 / 语义停）→ **change↔代码一致性核对** → **推送分支** → 检出+部署（**三态**）→ 测试（**三态**）→ 报告 → **再次推送**。
4. **一致性核对（三态）**：入参 = 前置门禁**口径**的 change 列表（**本步重取**；宿主逐个喂入，不交互选择）；**仅带 `<file>:<lines>` 证据的 CRITICAL 停下**（停下 = 停 + 报告 + 不推分支 + 交人消解），其余 finding 记账继续；无关联 change → 记「不适用」继续。报告落迭代内 `dev-notes/<迭代>/test-reports/consistency-report.md`，**不作为 `and-feature-admit` 合并门禁输入**。档位：`delivery` 按上判、`smoke` 照跑不停。
5. **检出 + 部署三态**：先 **ensure-ready**（探就绪读面 `check --json`，含凭据缺失 reason；未就绪驱动入口初始化）→ **skill 直驱目标机 git**：确保 base clone（缺则 clone、否则 fetch）→ `git worktree add ~/.andops/worktrees/<project>/<分支> <分支>` → `cd <worktree>/deploy` → 在**目标机本地**执行入口（**入口本地执行**）`build` / `up`。无运行时产物 → 记「未执行」；有产物且就绪 → 部署；未声明 / 未就绪 / 无运行时 → 提示 + 环境层「未执行」，**继续**。
6. 产物必须随分支入库（`test-reports/` 在推送前提交）。

### and-feature-admit（master 侧）

1. 入口：master worktree 会话。
2. 门禁：按分支解析迭代目录（页脚身份锚）+ 迭代三件套 `docs_triad` + 迭代 `test-plan.md` 计划表态；证据按 `code_fingerprint` 在「迭代内 `dev-notes/feature/<迭代>/test-reports/latest/**` ∪ 根 `dev-notes/test-reports/*/latest/**`」寻址；无计划即阻断，唯一例外是纯文档豁免成立（页脚声明 `**形态**：纯文档` 且机械复核本轮 diff ⊆ 白名单通过，判据 `../../norms/AGENTS-docs.md` §1.8）→ G3 判 `not_applicable`；change 完整性只报数（未完成任务 → 列出 + 交人判并留痕）；G3 未过记「未合并（原因）」。
3. 合并（`--no-ff`，只本地）→ 回收该分支 **分支派生对象**（**目标机工作树**归 skill `git worktree remove`；**ns + 镜像 tag** 归入口 `recycle --env <active> --branch <分支>`）+ 删该 feature 的**本地工作树 / 分支** + 核查 → 归档 → 收口提交 / 发布（**仅本次运行产物**；领先则 push）→ **集成验证**（skill 检出 master 的迭代分支 worktree → `cd <worktree>/deploy` → 入口 `build` / `up`，先 ensure-ready + 完整测试 **三层全跑**，非门禁）。
4. 唯一**合并 / 归档 / 收口主干结构**的 skill；收口分**两段提交**（T1 结构 + 报告骨架 → 集成验证 → T2 追加证据），发布与提交解耦。[禁止] 碰**非证据类**的 master 历史滞留（他人代码改动 / 历史滞留实现 → 停下报告）；**证据类**残渣（各 skill 产出报告）由产出者各自提交推送、不再问人。

### and-env-tidy（master 侧，环境）

1. 入口：master worktree 会话。
2. 盘点 → 处置判定（`_shared`）→ **报告总览节先落盘（动手前）** → 游离态固化（**非当前会话**）→ **清理审计 + 兜底** → **报告结果节补落**。
3. 删除**归 `and-feature-admit`**（合并时）；本 skill **审计**本地工作树 / 分支是否真删，并经 ssh 直驱目标机 git `git worktree list` 求差得孤儿**目标机工作树**，核查其与入口 `recycle` 回收的 **ns + 镜像 tag** 是否回收，发现残留则**兜底**（`git worktree remove` / 入口 `recycle`，主回收在 and-feature-admit 合并时）。
4. **集群侧派生残留对账**（环境层适用时）：只读枚举目标机 `kubectl get ns`（归属标注 × 分支台账判主），残留入报告稳定小节「派生残留（无主）」交 discard 回收；观测不可达记「未观测」进要点。
5. 不碰 feature 态脏对象（归 verify）、不做合并 / 归档（归 integrate）。

### and-version-release（占位）

- 未实现；被调用即停下报告。未来管「master 发布：版本 / tag」。

### and-feature-discard（master 侧，受控废弃）

1. 入口：master worktree 会话；**硬顺序**——须存在一份 `and-env-tidy` 治理报告（无 → 停、提示先跑 tidy）。
2. 读 tidy 报告取候选（两稳定小节：**未合并**对象 + **派生残留（无主）**；已合并对象的 git 载体归 tidy / admit）→ **逐个归纳**（主要内容 + 丢失清单——派生残留必须列明 PVC / helm release / pod + 是否已被 master 取代）→ **交人逐对象挑选**。
3. **删前逐对象复验实时状态**（报告是菜单非通行证，状态漂移即停）→ 本地先行（worktree → 本地分支）、**远端单独确认后置** → 分支派生（目标机 worktree 归 skill；ns + 镜像 tag 归入口 `recycle`）→ 派生残留仅经入口 `recycle --ns --branch` 回收（git 载体不碰）→ 报告。
4. `[禁止]` 自主发现并删除；强制删除（`-D` / `--force` / `push --delete`）仅用于**经授权的未合并对象**；`[禁止]` 碰已合并对象的 git 载体、`[禁止]` 删当前会话 worktree。

### and-localenv-govern（本机侧，本地 agent 开发环境治理：清理 + 迁移）

1. 触发：用户要求清理本机磁盘垃圾 / 释放 C 盘空间 / 清理临时目录 / 包管理器缓存 / 系统更新缓存 / 回收站，或把缓存 / 工作目录迁到其他卷，或复核主机治理建议。
2. 动作：`clean`（默认，删除声明边界内的可再生内容）/ `migrate`（**必须显式**，把可搬移对象搬到条目声明目标并建立重定向）；一次运行只执行一个动作，未知动作硬报错。
3. 档位：`apply`（默认，执行过门条目）/ `report-only`（只观测只报告，零删除零搬移）。首轮 [推荐] 先 `report-only` 并人工复核画像、预检与建议。
4. 边界：删除 / 迁移边界 = 当前 OS catalog ∪ 机器声明（`extra_paths`）；`high` 默认只建议，需声明 `high_risk` 才执行；无管理员权限时需提权条目降级为只报告；建议箱**永不参与执行**。迁移仅限 `config-redirect` / `move-link` / `official-relocate` 三机制，系统目录（`Windows` / `WinSxS` / `System32` / `Windows\Installer` / 驱动存储）拒绝迁移，对账失败一律回滚。
5. 存活探针（观测通道，随每轮运行）：对 `probe_roots`（默认四容器：`%USERPROFILE%` / `%LOCALAPPDATA%` / `%APPDATA%` / `%PROGRAMDATA%`）做目录级只读观测（`probe_depth` 控制下探深度，默认 1），八路信号把每个被扫目录判为 `alive` / `orphan` / `undetermined` 三态。判 `orphan`（疑似孤儿分发器检测点）只进报告「孤儿候选」节与建议箱 `orphan-app` 信号——**只建议、不进动作边界、不删除**；任一路信号采集失败时该目录必须落 `undetermined` 并附失败路由；孤儿体积结算受 `probe_budget_seconds`（默认 20 秒，整轮全局预算）约束，耗尽记「未结算」不阻塞整轮。
6. 产物：`dev-notes/host/<hostname>/` 下 `result.json`（含 `scan.orphans` / `scan.probe`）+ `<ts>.md`（含「孤儿候选」节）+ `ledger.jsonl`（单次追加一行，含 `action` 字段，孤儿观测随行留痕）+ `suggestions.json`（人复核后再改声明）。

## 四、停止纪律（少用阻断）

- **只在「目标塌」时停**：入口不对 / 前置不满足 / 语义冲突 / git 写失败 / 对象复验不一致 / 调用者中断。
- **其余失败记账 + 继续到出报告**：部署失败、测试失败 / 未执行、门禁未过、归档报错、集成验证失败、环境回收失败。
- 原则：**能走到报告就走到报告**——失败也是证据。
- **例外（and-feature-discard）**：受控废弃 [必须] 逐对象等人工挑选与确认——破坏性动作是唯一按设计阻断「连续执行」的地方。

## 五、目标机操作与 ns

- **范围**：本手册的部署能力**仅用于开发 / 测试机器**；生产部署（发布 / 审批 / 回滚 / 生产密钥）归发布能力，另定。
- **分工**：目标机写操作按操作类型分属——**git 归 skill**（base clone / `fetch` / worktree 建删）、**runtime 归入口 `deploy/deploy.sh`**（`build` / `up` / `check` / `smoke` / `recycle`）、**机器供给归 `and-machine-manage`**；变更类经标准入口，**测试验证类**只读访问可直连；配置归属（含「机器作用域键只在机器声明面」）见 `norms/AGENTS-deploy.md` §九。
- **部署驱动**：skill **直驱目标机 git**——确保 base clone（缺则 clone、否则 fetch）→ `git worktree add ~/.andops/worktrees/<project>/<分支> <分支>` → `cd <worktree>/deploy`，在目标机本地执行该 worktree 自带的入口（**入口本地执行**）`build` / `up`；目录约定 / 契约的单一权威见 `norms/AGENTS-deploy.md`。
- **分支**：`分支` = 被部署的分支名（原样传）；`ns = <项目前缀>-<分支>` 与镜像 tag 由入口派生，同生共死；前缀由入口合成，skill 只传分支。
- **目标机基线 = 人做两件事**：① origin 有该仓且可克隆；② `~/.ssh` 放该机密钥；其余（base clone / 迭代分支 worktree / 环境初始化 / 构建 / 部署 / 回收）自动。
- 就绪三态：① 未声明 / ② 未就绪 / ③ 无运行时 → 提示 + 记「未执行」，不阻断闭环。
- 生命周期：and-feature-qualify 检出 feature 的迭代分支 worktree → and-feature-admit 合并后主回收（目标机 worktree 归 skill / ns+tag 归入口 `recycle`）→ and-env-tidy 审计 + 兜底（次）。
- 权威：`norms/AGENTS-deploy.md`。

## 六、与共享引擎的关系

- 收口 / 看管 / 废弃 skill 的判定经 `skills/_shared/`（`worktree_inventory` / `worktree_gate` / `worktree_classify` / `worktree_merge_check` / `worktree_branch_changes`，均**只读**）；skill 负责编排与写操作。
- 契约见 `skills/_shared/references/`（inventory / gate / classify）；部署域规范见 `norms/AGENTS-deploy.md`。

**最后更新**：2026-10-31
**版本**：1.12
**相关文件**：../roadmap.md（愿景）、../../AGENTS.md（规范路由）、../../norms/AGENTS-deploy.md（部署域规范）、../../skills/and-feature-qualify/SKILL.md 等
