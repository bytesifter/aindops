<!-- andops:snapshot from norms/core/safety-redlines.md @ 40a079d88441 -->
﻿# 安全地板（收口、看管与废弃共享权威）
> 类型：**契约**

本文件是 AINDops skill **基础定义（`./base-definition.md`）的安全地板**，也是收口、看管与废弃 skill（`aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`）的**安全红线单一权威**：以下约束**永久生效，[禁止] 随档位（`profile`）放宽**。各 skill 以指针引用本文件，不复述正文。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、执行入口（全 skill 权威表）

本表是 **29 个 `aind-*` skill 执行入口判定的唯一权威**；各 `SKILL.md` 入口章只留本 skill 的入口细节并指回本表（[禁止] 复述表内判据）。锚点三分法（闭集）：`governance` = master worktree 固定；`object` = 当前项目 / 当前会话 worktree / 任意只读树；`host` = 本机或仅 aindops 仓库的机器域。**最低线**：入口可指认 + 报告落 `entry_fingerprint`。

| skill | 锚点域 | 入口判定 | 机械面 | 指纹要求 |
|-------|--------|----------|--------|----------|
| `aind-feature-admit` | governance | master worktree（checkout 在 master） | G1 | 报告 `entry_fingerprint` |
| `aind-feature-abandon` | governance | master worktree（承接行反查须可读） | Step 0 | 报告 `entry_fingerprint` |
| `aind-env-tidy` | governance | master worktree | Step 0 | 报告 `entry_fingerprint` |
| `aind-env-inspect` | governance | master worktree | Step 0 | 报告 `entry_fingerprint` |
| `aind-feature-discard` | governance | master worktree，且须有本轮输入（分支台账 / tidy 治理报告） | Step 0 | 报告 `entry_fingerprint` |
| `aind-feature-inspect` | governance | master worktree，且须有本轮输入（分支台账 / tidy 治理报告） | Step 0 | 报告 `entry_fingerprint` |
| `aind-workitem-close` | governance | master worktree（台账单写者） | Step 0 | 报告 `entry_fingerprint` |
| `aind-workitem-dispatch` | governance | master worktree（全程，含建树） | Step 0 | 报告 `entry_fingerprint` |
| `aind-workitem-grade` | governance | master worktree（台账单写者） | Step 0 | 报告 `entry_fingerprint` |
| `aind-workitem-register` | governance | master worktree（台账单写者） | Step 0 | 报告 `entry_fingerprint` |
| `aind-worktree-audit` | governance | master worktree（checkout 在 master） | Step 0 | 报告 `entry_fingerprint` |
| `aind-feature-qualify` | object | 当前会话所在 worktree，且**非 master**（`feature/<change>` 或游离态） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-feature-assess` | object | 任意含 AINDops 仓库的 worktree（只读） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-env-diagnose` | object | 当前项目（源仓库或下游项目均可，可分发） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-env-fix` | object | 当前项目（可分发）；[禁止] 在非当前项目执行 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-env-warm` | object | 当前项目（可分发） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-iteration-draft` | object | 当前项目（迭代目录须可解析，不唯一即停） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-article-validate` | object | 用户手动触发（当前项目内只读） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-design-audit` | object | 用户手动触发（当前项目根 / 指定文档） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-implementation-audit` | object | 用户手动触发（当前项目根） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-norm-audit` | object | 用户手动触发（规范体系所在项目根） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-requirement-harvest` | object | 项目根（只读） | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-upstream-audit` | object | change 所在项目内 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-localenv-clean` | host | 本地执行主机（当前机器），agent 独跑 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-localenv-migrate` | host | 本地执行主机；[必须] 显式指定迁移目标 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-machine-observe` | host | 仅 aindops 仓库内；对象 = `machines/` 声明机器 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-machine-provision` | host | 仅 aindops 仓库内 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-machine-repair` | host | 仅 aindops 仓库内 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |
| `aind-machine-retire` | host | 仅 aindops 仓库内 | 无（仅指认 + 指纹） | 报告 `entry_fingerprint` |

- [禁止] 在错误入口执行；入口不符即停。
- **机械面三档**：`G1`（`./skills/_shared/worktree_gate.py`，会话 worktree 须 checkout 在 master）/ `Step 0`（入口自查步骤，含 `git branch --show-current` 与 PWD 核对）/ `无（仅指认 + 指纹）`——第三档 [必须] 在 `SKILL.md` 入口章写 `entry_fingerprint` 义务句。`governance` 域 [必须] 取 `G1` 或 `Step 0`。
- **降级记法**：机械面不可执行时按 `./norms/core/base-definition.md` §七 记 `N/A（<宿主> 不支持 <能力>）`（如 DSH 宿主无会话映射 → `N/A（dsh 不支持 会话映射）`），[禁止] 静默跳过。
- **host 域口径（裁决见 change `align-skill-entry-anchors` design D4；当前按 B 档落地）**：不强制固定 master；[必须] 入口事实可指认（本机执行 / 仅 aindops 仓库）+ 执行指纹。若后续裁决为 A（固定 master + change 例外），须同步改本表并与例外表保持单一权威。

## 二、目标机写操作（红线；分工正文见 `./norms/flow/AGENTS-deploy.md` §二）

- `[必须]` 目标机写操作按**操作类型**分属三域；**分工正文（各域动作清单、接口、动词、就绪判定）以 `./norms/flow/AGENTS-deploy.md` §二为单一权威**，本节只立不可放宽的红线：`[禁止]` 机器域生产或选择性删除**应用制品**（基础镜像 / 应用镜像）；`[禁止]` 机器域 ↔ 项目域传递写指令。
- `[禁止]` 三件套管**机器供给**（直连 `kubectl` / `helm` / `containerd` 装机器 / 建集群 / 回收）；机器供给须经 aindops `aind-machine-provision`（显式、用户输入驱动）。
- `[禁止]` 直连 `kubectl` / `helm` / 集群 API 执行变更动作；`[禁止]` skill 操作目标机**非 git 文件 / 容器**。
- `[必须]` 目标机 **git** 破坏性动作（worktree 移除）由 **skill 自守**：`[禁止]` `-D` / `--force`，git 拒绝即停、记原因继续。
- 测试验证类只读访问（读状态 / 探针 / 日志）可直连，不受本约束。
- 测试验证类**受控变更动作**可直连，当且仅当以下门槛全部满足（任一不满足即回落「人工代执行」通道，判据见消费 skill 内部标准）：
  1. **依据在先**：动作与判定口径预先记载于验证依据（change tasks / test-plans 明文；`[禁止]` 执行时临时发明）；
  2. **目标锚定**：对象限当前被测分支派生的 ns（派生与身份权威见 `./norms/flow/AGENTS-deploy.md` §四；与部署环境同源），动作前经只读探针确认对象归属当前环境（标签 / 命名归属）；
  3. **自愈可逆**：被作用对象由控制器自动重建（如 StatefulSet / Deployment 的 pod）；`[禁止]` 触碰数据本体（PVC / 宿主数据目录）与 release 级对象（uninstall / scale 至 0 / 对象规格改写）；
  4. **探针取证**：动作前后只读探针取证入证据（前态 + 恢复态）；
  5. **执行留痕**：命令、时间戳与依据指针记入验证报告。
- `[必须]` **跨域只读**：机器域 ↔ 项目域之间 `[禁止]` 传递写指令；机器域的只读观测（如 registry 占用画像）交付经**线下报告 + 人**。

## 三、不可逆动作

- 删会话 / 删分支 / push master 等不可逆动作：失败即停；[禁止] `--force` / `branch -D` / `worktree remove --force`（`aind-feature-discard` 经逐对象授权的**未合并**对象例外，见 §四）。
- `[必须]` **宿主会话删除只经宿主工具**：DSH 下 `delete_session`（前置：会话已归档 + 代码工作已入 git + 闲置 ≥ `idle_days`（删除时刻复验实时值）+ 默认 dry-run；admit / discard 阶段经授权均走此唯一通道，授权形态见消费 skill）是唯一合法通道；[禁止] 直接删 `~/.dsh/sessions` 等宿主文件（绕过宿主状态账）。工具不可用 → 记原因交人，[禁止] 以文件删除替代。归档（`archive_session`）是可恢复动作，不受本条不可逆约束，但同样只经宿主工具或宿主 UI。
- `[必须]` **本地工作树**（会话工作树，消费方侧；术语见 `./norms/flow/AGENTS-deploy.md` §五）删除**与承载对象无关**：`git worktree remove <路径>` 与宿主受控入口（如 OpenCode `DELETE /api/worktree {projectID, directory, force}`）皆可；[必须] 以本节「删除终态四项核查」判终态。**选定一种删除执行方式后 [禁止] 混用**（先 git 移除再删宿主记录会制造不可删孤儿）；`[禁止]` 无授权 `force:true` / `--force`；删除失败 [必须] 按本节处置，`[禁止]` 回落到另一执行方式。目标机工作树（分支派生）归 skill（ssh 直驱目标机 git）。
- 会话 / 工作树删除前 [必须] 证明其内容**可完全由 git 还原**。可判定口径（三条全满足才可删，**判据按内容可还原性而非「干净与否」**）：① **无不可还原内容**——现场每一件未跟踪 / 忽略 / 已修改的文件，都须带一项可复核证据：`blob-reachable`（其 blob 在 `git rev-list --objects --all` 可达集内）或 `same-path-equal`（与任一 ref 的同路径 blob 逐字节相同）；**忽略文件 [必须] 一并判定**，且取证 [必须] 展开到**文件粒度**：`git status --porcelain --ignored=matching -uall`；其中 `!! <目录>/` 条目 [必须] **二次展开**（递归列出该目录内的文件）后再逐件取 blob——忽略目录在 git 侧始终按目录聚合，不展开即漏判。（传统 `--ignored` 连未跟踪目录也按目录聚合，`dir/` 形态无法逐件取 blob，会让判定退化为「目录无证据」而误保留或误删）——只含忽略文件的现场 `git worktree remove` 会**静默连带删除**，判据不覆盖即丢件；② 每个修改文件的工作区内容等于某 **ref 可达** 的 blob（**例外**：由**工具拥有且不承载人工改动**的生成物——如 `<声明面根>/.aindops-manifest.json`（归 `aindops-cli`）——不计入本条，删除前 [必须] 在报告中列明该文件与判定依据）；③ **每条被删内容都有 ref 可达落点**（受跟踪文件以 `HEAD` 为落点；**已修改件**以 ② 的同 `ref` 可达 blob 为落点；未跟踪 / 忽略件以 ① 的 `same-path-equal` / `blob-reachable` 证据为落点）。**「脏」不构成阻断**；任一内容缺证据 → 保留并记原因 + 丢失清单。纯会话回收豁免该前提。
- `[必须]` **判据① 例外（工具生成忽略物，change `close-target-worktree-reclaim` / F-64）**：目录形态白名单 `node_modules/` / `__pycache__/` / `.pytest_cache/` / `.ruff_cache/` / `.mypy_cache/` 内的文件**免逐件 blob 证据**，[必须] 同时满足三条：① 该目录被 `.gitignore` 覆盖——**两档探针**：目录级 `git check-ignore -q -- <目录>/`（带尾斜杠，目录不存在也可判）成立即算；目录级不成立时（忽略仅来自目录内的嵌套 `.gitignore`，如工具自写的 `*`），改目录内任取一真实文件的文件级探针 `git check-ignore -q -- <目录>/<文件>`，成立亦可；报告 [必须] 注明所用档位（目录级 / 文件级）；② 目录内 [禁止] 含受跟踪文件（`git ls-files -- <目录>` 为空）；③ 报告逐目录列**文件数**与「工具生成、不承载人工改动」判定依据。[禁止] 把 `temp/` / `runs/` / `build/` / `dist/` 等可能承载人工产物或证据的目录纳入白名单；本例外与判据② 的生成物例外同源，不扩范围。
- `[必须]` **三条删除通道**（可判定序列；判据正文仅在本节，消费方只写指针）：
  1. **通道 1「已干净」**：无未跟踪 / 无忽略 / 无修改件 → 工作树删除 → 分支删除（动作字面与顺序归消费 skill：`./skills/aind-feature-discard/references/discard-standards.md` §五 / `aind-feature-admit` 的回收义务；远端删除由 §四 单独确认）。
  2. **通道 2「白名单清理」**：有未跟踪 / 忽略 / 修改件但**逐件带 `same-path-equal` / `blob-reachable` 证据** → 取证清单落报告（`path | blob | proof`）→ 白名单清理（`git clean -fd -- <白名单路径…>` 未跟踪 / 忽略件，或 `git restore -- <白名单路径…>` 已修改件）→ 工作树删除 → 分支删除（动作字面与顺序同通道 1 的归属）。
  3. **通道 3「甲档逐对象」**：含**不可还原**内容 → 保留 + 丢失清单，经 `aind-feature-discard` 逐对象授权后方可强制删除（§四）。
- `[必须]` **白名单驱动的 `git clean` / `git restore` 不属 `--force`**：两者都是「先逐件判定、再定向动手」，路径集来自取证结果并落报告，不构成跳过内容判定。配套硬约束：`[禁止]` `git clean -x`（会连忽略件一并清掉、绕开忽略文件判定）；`[禁止]` 用 `rm` / `Remove-Item` 等**非 git 手段**替代（绕过 git 的拒绝语义）；`[禁止]` 手写通配或目录级猜测的白名单（每一条 [必须] 来自逐件取证）。
- `[必须]` **删除终态四项核查**：删除（或删除尝试）后 [必须] 核查 **git 注册 / 目录内容 / 目录节点 / OpenCode 记录**，并按下述三态处置——**已收敛**（注册已移除 + 目录不存在 + 记录不含该目录）→ 终态达成；**空壳残留**（注册已移除 + 目录为空 + 记录仍含该目录）→ [必须] 删除空目录（普通目录删除，非 git 动作），随后核验记录（目录不存在后由 OpenCode 重启回收；未重启记「记录待回收」）；**删除未生效**（目录非空）→ 保留 + 记原因，交 `aind-feature-discard` 兜底。`[禁止]` 清理非空目录；`[禁止]` 以 `--force` 作为任何残留的兜底（制造孤儿）。**空壳目录节点删不掉**（宿主锁，Windows 常见）→ [必须] 退避重试 3 次 → 采集锁诊断（持有者 / 本进程 cwd / 最后错误，取不到记 `unknown`）→ 终态记 `失败(blocked-shell)`（子因口径见 `./reclaim-contract.md` §三），交 `aind-feature-discard` 记录；[禁止] 以 `--force` 或换通道绕过。
- **已合并本地分支**（已证并入 master；本节是「上游追踪造成的误拒」的处置细则，与上述三通道**正交**——通道决定「该不该删」，本节决定「删时怎么避开 upstream 误拒」）：`git branch` 删除在分支配有 upstream 时按 upstream 判定，上游落后 / 分叉会**误拒**；[必须] 先摘除该过期上游追踪配置（有上游时 `git branch --unset-upstream`）再去误因删除。该序列 [禁止] 视为「绕过 git 拒绝」——删除子命令仍把关（未并入 master 即拒），全程 [禁止] `-D` / `--force`。

## 四、废弃破坏性红线（`aind-feature-discard` 专属）

- `[禁止]` 自主发现并删除：候选 `[必须]` 来自 `aind-env-tidy` 治理报告；本 skill 不自行重扫。
- `[必须]` 逐对象人工授权（对象 + 理由），删除前展示**丢失清单**（未入 master 的提交 / 未跟踪文件 / 远端 ref）。
- `[必须]` 仅**经授权的未合并对象**才可使用强制删除（本地分支 / 远端分支 / 脏 worktree 的强制移除）——此处 git 的拒绝是「未经授权」信号；`[禁止]` 未经授权使用强制删除。
- `[必须]` **远端**删除单独确认（本地先行、远端后置）。
- `[禁止]` 触碰**已合并**对象（归 `aind-env-tidy` / `aind-feature-admit`）。
- `[必须]` 删前复验对象**实时**状态与报告一致，不一致即停。

## 五、只写自己该写的对象

- `aind-feature-qualify` 不写 master；`aind-feature-admit` 不碰他人脏工作；`aind-env-tidy` 不碰 feature 态、不做合并 / 归档、**清理应用制品须经入口且以治理报告人工确认为前提**；`aind-feature-discard` 只废弃**未合并**对象、不自动发现；`aind-feature-abandon` 只碰**经人指定**的未合并且在途对象、丢件清单 + 逐对象授权、不写台账。

**最后更新**：2026-12-10
**版本**：2.8
**相关文件**：`./base-definition.md`（基础定义，本文件为其安全地板）、`./norms/flow/AGENTS-deploy.md`、`./skills/aind-feature-qualify/references/verify-standards.md`、`./skills/aind-feature-admit/references/integration-standards.md`、`./skills/aind-env-tidy/references/governance-standards.md`、`./skills/aind-feature-discard/references/`
