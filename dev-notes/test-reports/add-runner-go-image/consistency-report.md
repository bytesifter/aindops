# change↔代码一致性核对报告（add-runner-go-image）

- **核对时刻**：2026-11-05（验证闭环步骤 4，固化 ba140f2 + merge master（up to date）之后、推送之前）
- **档位（profile）**：`delivery`（判定规则：仅带 `<file>:<lines>` 证据的 CRITICAL 停下；其余记账继续）
- **核对对象**：`_shared/worktree_branch_changes.py` 本步重取（非快照）——4 个 change 全 `complete`：
  `add-capability-unit-selection`(9/9, diff)、`add-runner-go-image`(9/9, branch)、`align-runner-image-ownership`(12/12, worktree)、`unify-base-image-naming`(10/10, worktree)
- **核对方式**：openspec 自带核对能力（本机 OpenSpec 无 `verify` 子命令，按 `openspec-verify-change` skill 三维流程人工执行：Completeness / Correctness / Coherence）；全程只读，未修改代码或 change 产物

## 结论字段

**可复核 CRITICAL 数：0** —— 无停下条件，闭环继续。

## 逐 change 判定

| change | 任务完整性 | Spec Coverage | 需求实现映射 | 场景覆盖 | 设计遵循 | 代码模式一致 |
|--------|-----------|---------------|--------------|----------|----------|--------------|
| add-capability-unit-selection | 9/9 ✓ | 不适用（skip_specs） | 不适用（skip_specs） | 不适用（skip_specs） | 遵循（证据见下） | 一致 |
| add-runner-go-image | 9/9 ✓ | 不适用（skip_specs） | 不适用（skip_specs） | 不适用（skip_specs） | 遵循（证据见下） | 一致 |
| align-runner-image-ownership | 12/12 ✓ | 不适用（skip_specs） | 不适用（skip_specs） | 不适用（skip_specs） | 遵循（证据见下） | 一致 |
| unify-base-image-naming | 10/10 ✓ | 不适用（skip_specs） | 不适用（skip_specs） | 不适用（skip_specs） | 遵循（证据见下） | 一致 |

> 四个 change 均声明 `skip_specs`（openspec status 显示 `specs (skipped)`），故 spec 依赖三项核对按 skill 规则记「不适用」，不计入跳过数；任务完整性由 CLI `progress` 直接给出（全部 remaining=0）。

## 设计遵循核对（关键决策 → 代码证据）

### ① add-capability-unit-selection

| 决策 | 证据 |
|------|------|
| D1 选择集 = 指名单元 ∪ pre 闭包（全集序上过滤） | `skills/and-machine-manage/scripts/provision/provision.sh:100-119`（BFS 闭包 + `order` 过滤，无第二套排序） |
| D2 闸门输入 = 选择集内 risk=env | `provision.sh:125-128`（ENV_UNITS 取值域 = 选择集） |
| D3 选择失败 fail-closed | `provision.sh:101,105,108`（空值 / 未知单元 / 空选择集均 `am_die`） |
| D4 就绪判定不随选择收窄 + 报告记录范围 | `provision.sh:135`（报告打印「供给范围（--only，含 pre 闭包）」）；末段整机 check 由 `tests/capability-selection.test.sh` 覆盖 |
| D5 唯一入口转发 `--plan` / `--only` | `skills/and-machine-manage/scripts/machine.sh:56-57`（usage :33-34 同步） |
| D6 缺省语义零变更 | `provision.sh:120-122`（无 `--only` → `AM_SELECTED="(整集)"`，原路径不改） |

### ② add-runner-go-image

| 决策 | 证据 |
|------|------|
| D1 版本单点对齐 `toolchain.go` | `norms/agents-defaults.yaml:9`（`go: "1.27"`）与 `:247,250`（`runner_go_base: golang:1.27` / `runner_go_image: andops/runner-go:1.27`）；版本一致性断言 `skills/and-machine-manage/tests/runner-images.test.sh:117-124` |
| D2 不在镜像内装 Go，GOPROXY 走加速源 | `skills/and-machine-manage/scripts/provision/prepare-runner-images.sh:92-103`（[禁止] apt install golang + `GOPROXY=https://goproxy.cn,direct`） |
| D3 判定仍为一条，缺项点名 | `skills/and-machine-manage/scripts/checks/check.sh:93-105`（单条「测试runner镜像」，三栈 tag 级逐一点名） |
| D4 供给走窄路径 `--only ensure-runner-images` | 运行期消费 ① 的能力（`provision.sh:100-119`），无新增机制 |

### ③ align-runner-image-ownership

| 决策 | 证据 |
|------|------|
| 附着式归属（规则正文留 §4.14，规范层只落归属 + 指针） | `norms/AGENTS-deploy.md:273`（§十 机器半枚举含「测试执行载体（runner）镜像」）、`:224`（§八 平台件不属应用制品清理口径 + `../skills/and-machine-manage/references/machine-standards.md` §4.14 指针）、`skills/and-machine-manage/references/machine-standards.md:184`（§4.14 存在） |
| 跨域依赖登记 §二.2（只读消费） | `norms/AGENTS-deploy.md:74` |
| glossary 三词条 | `norms/AGENTS-glossary.md:49-51`（平台件 / 应用基础镜像 / 测试执行载体（runner）） |

### ④ unify-base-image-naming

| 决策 | 证据 |
|------|------|
| 词面统一「基础镜像」 | `norms/AGENTS-deploy.md:90,141,267,273,278`（5 行 7 处替换；`FROM` 关键字原样）；两篇正文 `base 镜像` 零命中 |
| 旧名入台账防回潮 | `norms/retired-names.yaml` 词级条目 `base 镜像 → 基础镜像`（since 2026-11-05）；`check_skill_contracts.py` 旧名扫描 0 命中 |
| 词条名对齐 | `norms/AGENTS-glossary.md:50`（应用基础镜像） |

### 双检查器（四 change 共同回归面）

`python skills/_shared/tests/check_norms.py . --format text` → errors=0 warnings=0；`python skills/_shared/tests/check_skill_contracts.py` → 四面 0 / 旧名 0 / 模态 0 / 章结构 0 / frontmatter 0。

## Finding 分组

### CRITICAL

（无）

### WARNING

1. **入口对 runner-go 栈未接通（已知缺口，change ② 自身登记）** —— 判定依据：无位置证据（依据为 `openspec/changes/add-runner-go-image/design.md` Risks 节「入口未接通」与 proposal「刻意不做」的显式登记，属有意 omission，非实现偏差）。镜像存在但入口 `job_image_for()` 仍按 app 名硬编码选 python/node；消费面归另一案。**不构成停下条件**：四 change 的 proposal/design 均显式将其列为 Non-Goal，且本迭代测试义务（unit/systest/e2e）不依赖 go 栈被入口消费。

### SUGGESTION

1. **过程留痕**：④ task 3.2 守卫正则自测的第一跑因 PowerShell 吞反引号致测试串失真（第五项），改走临时脚本重跑后 7 项全部通过（命中 2 / 不误伤 5）。结论不受影响，留此备查。判定依据：无位置证据（会话过程记录，非代码事实）。

## 判定说明

- 四 change 任务全部完成且双检查器全绿，无「change 声明已做而代码缺失」或「代码行为与 change 矛盾」的形态；未出现带 `<file>:<lines>` 证据的 CRITICAL。
- profile=delivery 下核对判定与 §三 一致：唯一 WARNING 无位置证据且属 change 自身显式登记的边界内缺口 → 记账继续。

---

## 验证闭环三态留痕（2026-11-05，目标机 101 / env=test / branch=feature/add-runner-go-image）

| # | 步骤 | 结局 | 结果与理由 |
|---|------|------|-----------|
| 1 | 固化 | 执行 | commit `ba140f2`（align/unify 两 change + 三方案），工作树干净 |
| 2 | 同步主干 | 执行 | `git merge master --no-edit` → `Already up to date`（分叉点即 master 顶端，无新提交可合入） |
| 3 | 冲突解决 | 不适用 | 无冲突（步骤 2 零差异） |
| 4 | 一致性核对 | 执行 | 见上文；重取列表 4 change 全 complete；可复核 CRITICAL 数 = 0 |
| 5 | 推送 | 执行 | `git push -u origin feature/add-runner-go-image` → 新建远端分支，rc=0 |
| 6 | 检出 | 执行 | base clone 已存在 → `fetch`（ba140f2 可达）→ `worktree add ~/.andops/worktrees/andops/feature/add-runner-go-image`，检出后干净 |
| 7a | ensure-ready | 执行 | 入口 `check --json` → `{"overall":"pass"}`，rc=0 |
| 7b | unit | 执行 | `test --layer unit`：andops 217/217 pass；cli 100 例 = 98 pass + 2 skip（见下）+ 0 fail；均 `latest/unit/<单位>/summary.json` |
| 8a | warm | 不适用 | 入口 `deploy.sh` 未暴露 `warm` 动词（usage 仅 build/up/check/test/smoke/recycle），按 §三「未暴露按不适用处理」 |
| 8b | build / up | 执行 | build：零清单幂等成功、零镜像产出；up：幂等确保 ns `andops-feature-add-runner-go-image` |
| 9a | systest | 执行 | `test --layer systest`：pytest 全绿 + shell 套件 18 条全 `rc=0`（`runs/20261105-231316-c5293a1/systest/andops/suites.rc`），含 R-1 `capability-selection.test.sh`、R-2 `runner-images.test.sh`、回归红线 `owner-gate.test.sh` |
| 9b | e2e | 执行 | `test --layer e2e`：build → up → check → smoke → recycle×2 → entry-contract 全过（自闭环，仅回收本分支派生 ns，未触碰租户 ns / PVC） |
| 9c | static | 执行 | `test --layer static`：`shell-syntax` rc=0（`latest/checks/shell-syntax.json`） |
| 10 | 证据 | 执行 | `latest/`（3 层 summary.json + report.md + checks/）+ `runs/`（4 个指纹寻址目录）取回本地 worktree；指纹本地复算一致（c5293a156…） |
| 11 | 提交并推送 | 执行 | 证据 + 本报告入分支后再次 push（见 git log） |

### 前置门禁留痕（闭环前）

- change 完整性：4 change 全 `complete`（9/9、9/9、12/12、10/10）。
- 迭代三方案（`_shared/worktree_merge_check.py docs_triad`）：requirements / proposals / test-plans 全 `ok`，cross_refs `ok`；表态段 `unit/systest/e2e` 全 `needed`（解析无错）。
- **镜像同步义务**：`python skills/_shared/local_copy_sync.py` → `mirrored: 0`（本轮 diff 触及 `skills/`，副本逐字一致，无需镜像写）。

### 语义对齐链覆盖结论（R 项 → 决策 → 通过标准 → 层证据）

| 需求 | 决策（proposals D#） | 通过标准（test-plans） | 层证据（本轮实测） |
|------|---------------------|----------------------|-------------------|
| R-1 能力单元选择 | D1（闭包）/ D2（闸门取选择集）/ D3（fail-closed）/ D5（入口转发） | systest：闭包 / risk 门 / `--only --plan` 套件全过 | `capability-selection.test.sh rc=0`；`owner-gate.test.sh rc=0`（缺省整集回归 5 用例保持绿） |
| R-2 runner-go 镜像 | D2（toolchain 单点）/ D3（判定一条） | systest：三栈六键 / tsv / 判定 tag 集合；e2e：Job 实际拉取执行 | `runner-images.test.sh rc=0`（版本对齐断言在内）；e2e 演练全过（unit/systest Job 即经 shared-runner 镜像栈执行） |
| R-3 规范归属 | D4（附着式）/ D5（§二.2 登记） | unit：norms 检查器断言 | `check_norms.py` errors=0 warnings=0（unit/andops 217 例内含） |
| R-4 用词统一 | D6（台账防回潮） | unit：I2 旧名扫描 0 命中断言 | `check_skill_contracts.py` 0 命中（unit/andops 内含）；systest `image-name-align.test.sh rc=0` |

链完整：每条需求的决策、通过标准与本轮实测证据均可对上，无断链。

### 事实记录（不影响判定）

- unit/cli 的 2 例 `skipped`：「unreachable：卷不可达的登记项保留且 --strict 退出 1」「卷根不存在判定为 unreachable」——卷可达性环境依赖用例，跳过条件写在用例自身（需特定挂载环境）；`cli/` 本分支零改动（`git diff master --name-only -- cli/` 为空），属 master 基线行为，非本迭代引入。
- 入口两栈枚举 vs 机器三栈的不对称（compose_machine_env 仅注 runner_python/node）为已知活缺口，change ② proposal 显式登记非目标（对应上文 WARNING 1）。

---

## 复验留痕（第二次 and-feature-qualify 调用，2026-11-05）

全量闭环重跑后的逐步骤三态判定（工作树 / 远端 / 目标机状态重新实测，非沿用上轮结论）：

| # | 步骤 | 结局 | 结果与理由 |
|---|------|------|-----------|
| 前置 | 入口 / 改动 / 完整性 / 三方案 / 镜像同步 | 执行 | 非 master ✓；66 文件 diff ✓；4 change 重取全 complete ✓；docs_triad 全 ok ✓；`local_copy_sync.py` → `mirrored: 0` |
| 1 | 固化 | 不适用 | 工作树 0 未提交（改动已在 `ba140f2` + `7b14946` 入库），按 §七「commit 无改动 → 跳过」 |
| 2 | 同步主干 | 执行 | `merge master --no-edit` → `Already up to date`（master 未前移） |
| 3 | 冲突解决 | 不适用 | 步骤 2 零差异 |
| 4 | 一致性核对 | 执行（复核） | 列表本步重取（4 change complete）；`ba140f2..HEAD` 漂移 23 文件**全部**在 `dev-notes/test-reports/`（核对对象零漂移）+ 双检查器复核全绿 → 结论维持「可复核 CRITICAL 数 = 0」，报告即本文件 |
| 5 | 推送 | 执行（已达成） | 本地 HEAD == `origin/feature/add-runner-go-image`（`7b149463`），无未推内容 |
| 6 | 检出 | 执行 | 目标机 worktree 由 `ba140f2` ff 至 `7b14946`（fetch 改走 worktree 侧 FETCH_HEAD；未跟踪证据副本逐文件 `diff` 与提交内容一致后清理，COMPARE_BAD=0），检出干净 |
| 7 | ensure-ready / unit | 执行（已达成） | 目标机 `check --json` 复核 `{"overall":"pass"}`；unit 证据有效（见下） |
| 8 | warm / build / up | 执行（已达成）+ 不适用 | warm 不适用（入口未暴露）；build/up 已执行（零清单幂等 / ns 建立）；e2e 自闭环后派生 ns 处于已回收态属演练预期终态 |
| 9 | systest / e2e / static | 执行（已达成） | 证据有效（见下） |
| 10–11 | 证据 + 提交推送 | 执行（已达成） | 五份证据 + 本报告已在分支；复验节随本次提交推送 |

**证据有效性（指纹寻址判据，`norms/AGENTS-test.md` §3.2）**：本地树指纹复算 = `c5293a156b20…`，与 unit/andops、unit/cli、systest/andops、e2e 四份 `summary.json`（status=pass）及 `checks/shell-syntax.json`（rc=0）逐一相等——证据目录自身入库不使证据失效，被测面零变化，无需重跑。

## 第三轮：2026-11-06（簿记立案 + master 同步 + 全树验证；unit 继承 master 锚缺陷 RED）

- **核对时刻**：2026-11-06（验证闭环步骤 4 于 merge `9fcff48` 后重取口径；本报告随步骤 11 证据一并落盘）
- **档位（profile）**：`delivery`
- **核对对象**：`_shared/worktree_branch_changes.py` 本步重取——5 个 change 全 `complete`：
  `add-capability-unit-selection`(9/9, diff)、`add-runner-go-image`(9/9, branch)、`align-runner-image-ownership`(12/12, diff)、`complete-stacked-change-triads`(13/13, worktree)、`unify-base-image-naming`(10/10, diff)
- **核对方式**：同前两轮（本机 OpenSpec 无 `verify` 子命令，按 `openspec-verify-change` 三维流程人工执行）；全程只读

### 结论字段

**可复核 CRITICAL 数：0** —— 核对侧无停下条件。

**验证流水线事实（记账 + 继续，verify-standards §七）**：unit/andops `fail`（217 = 215 过 + 2 败 + 0 错），失败用例 `test_check_verification_pipeline :: test_norm_refs_resolve_and_declared` / `test_checker_exit_zero`，与 master `8e1e8eb` 收口报告（20261106-082837）所记**同一根因**（`skills/and-feature-qualify/SKILL.md:51` 一行双引用 → 检查器按行配对歧义），**非本轮改动引入**（cli 98+2skip 与 master 侧持平）。按失败即停（流水线 §三）：build / up / systest / e2e 记 `not_executed`。分支当前为**不可合并态**，待 master 侧锚缺陷修复（另案）落地后重验证一轮。

### 冲突解决记录（§四）

| 文件 | 冲突 | 判定 | 解法 |
|------|------|------|------|
| `norms/AGENTS-deploy.md` | 元数据版本行（HEAD 4.3 vs master 4.2） | 机械冲突（正文零冲突；master 侧邻近行变更致块重叠） | 取 4.3（③④已提升，master 侧未提升） |
| `norms/AGENTS-glossary.md` | 元数据版本行（HEAD 0.11 vs master 1.0，同源自 0.10 提升） | 机械冲突（双方词条内容均已在合并结果中） | 取 1.0（数值覆盖 0.11） |

合并后 `check_norms.py` errors=0、`check_skill_contracts.py` 0 命中（含旧名扫描）——冲突解法经检查器复核。

### 逐 change 判定（合并树 `9fcff48` 锚点）

| change | 任务完整性 | 实现锚点（抽样） | 判定 |
|--------|-----------|------------------|------|
| add-capability-unit-selection | 9/9 ✓ | `machine.sh:33-34,56-57`（--plan / --only 转发）、`provision.sh:30,95`（pre 闭包）、`machine-standards.md:51`（§4.1 供给选择粒度）、`tests/capability-selection.test.sh` 存在 | 一致 |
| add-runner-go-image | 9/9 ✓ | `agents-defaults.yaml:247,250`（go 六键对）、`check.sh:93-94`（三镜像判定）、`machine-standards.md` §4.14 | 一致 |
| align-runner-image-ownership | 12/12 ✓ | `AGENTS-deploy.md:74`（§二.2 只读消费）、`:232`（§八 平台件）、`:281`（§十 机器半含 runner）、`AGENTS-glossary.md:51-53`（三词条） | 一致 |
| unify-base-image-naming | 10/10 ✓ | `retired-names.yaml:96`（base 镜像条目）、`AGENTS-glossary.md:52`（应用基础镜像）、旧名扫描 0 命中 | 一致 |
| complete-stacked-change-triads | 13/13 ✓ | 9 个 per-change 簿记 README；`docs_triad` 逐键（①③④键 + 分支键）全 ok；`extract_declared_stances` 三态与 D2 一致；双检查器无回归 | 一致 |

### 验证闭环步骤三态（本轮）

| # | 步骤 | 结局 | 结果与理由 |
|---|------|------|-----------|
| 前置 | 入口 / 改动 / 完整性 / 三方案 / 镜像同步 | 执行 | ops_gate allowed ✓；5 change 全 complete ✓；docs_triad 逐键全 ok（①③④键于 apply 期 + 分支键于合并后复核）✓；diff 命中 skills/（本轮携带面）→ `local_copy_sync.py` mirrored=0（副本已一致） |
| 1 | 固化 | 执行 | `69730ea`（13 文件 +346：openspec change 三件套 + 9 个 per-change 簿记） |
| 2 | 同步主干 | 执行 | merge master（`8e1e8eb`）→ 合并提交 `9fcff48`；两处元数据机械冲突（见上） |
| 3 | 冲突解决 | 执行 | 机械冲突自动解（正文零冲突、无业务冲突，未交人）；解法经双检查器复核 |
| 4 | 一致性核对 | 执行 | 本节（可复核 CRITICAL 数：0） |
| 5 | 推送 | 执行 | `e41626e..9fcff48` → origin |
| 6 | 检出 | 执行 | 101 worktree ff 至 `9fcff48`，树干净（untracked=0） |
| G0 | ensure-ready | 执行 | `check --env test --json` rc=0 |
| 7 | unit | 执行（RED 记账） | andops fail（215+2，根因见结论字段）/ cli pass（98+2skip）；指纹 `bb7f7a4` 与本地复算一致 |
| 8 | warm / build / up | not_executed | unit 失败即停（流水线 §三 [禁止] 构建生产镜像）；warm 沿用「入口未暴露」不适用判定 |
| 9 | systest / e2e | not_executed | 前置 unit 未过 |
| — | static（非流水线步） | 执行 | shell-syntax rc=0（`latest/checks/shell-syntax.json`，指纹一致） |
| 10–11 | 证据 + 提交推送 | 执行 | 本报告 + 三份证据随本次提交推送 |

**证据有效性**：本地树指纹复算 = `bb7f7a4f…`，与 unit/andops、unit/cli（`summary.json`）及 `checks/shell-syntax.json` 相等；证据目录属指纹排除面，入库不使证据失效。

---

## 第四轮：2026-11-06（⑤ 簿记补课 + master 大幅同步 + 115 全绿闭环）

- **核对时刻**：2026-11-06（验证闭环步骤 4 于固化 `0f451e0` + merge master `4823bf2` → 合并树 `625389d` 后重取口径；本报告随步骤 11 证据一并落盘）
- **档位（profile）**：`delivery`
- **核对对象**：`_shared/worktree_branch_changes.py` 本步重取——4 个 change 全 `complete`：
  `add-runner-go-image`(9/9, branch)、`align-runner-image-ownership`(12/12, diff)、`complete-stacked-change-triads`(17/17, diff)、`unify-base-image-naming`(10/10, diff)
  （① `add-capability-unit-selection` 已随 master 收口归档，出口径；分支携带面从第三轮 5 change 收敛为 4）
- **核对方式**：同前三轮（本机 OpenSpec 无 `verify` 子命令，按 `openspec-verify-change` 三维流程人工执行：Completeness / Correctness / Coherence）；全程只读

### 结论字段

**可复核 CRITICAL 数：0** —— 核对侧无停下条件。

**上轮 RED 消除**：第三轮 unit/andops 的 2 例失败（`test_check_verification_pipeline` 两用例，根因 = `SKILL.md:51` 一行双引用锚点配对歧义）已随 master `f0e2742` 根修（`pair_anchor_refs` 边界认领语义 + 拆行）消除——本轮 unit/andops **223/223 pass**（修复用例 + master 新增断言，217→223）。

### 合并树锚点（`625389d`，抽样复核）

| change | 任务完整性 | 实现锚点（抽样） | 判定 |
|--------|-----------|------------------|------|
| add-runner-go-image | 9/9 ✓ | `agents-defaults.yaml:9,247,250`（go 六键对）、`prepare-runner-images.sh:93-103`（[禁止] apt golang + GOPROXY 加速）、`check.sh:94-107`（三栈 tag 级判定单条） | 一致 |
| align-runner-image-ownership | 12/12 ✓ | `AGENTS-deploy.md:74`（§二.2 只读消费）、`:232`（§八 平台件）、`:281`（§十 runner 归机器半）、`AGENTS-glossary.md:51-53`（三词条） | 一致 |
| unify-base-image-naming | 10/10 ✓ | `retired-names.yaml:96`（base 镜像条目）、旧名扫描 0 命中 | 一致 |
| complete-stacked-change-triads | 17/17 ✓ | 12 个 per-change 簿记 README 全在位（③本轮新增⑤ 自身 3 件）；`docs_triad` 逐键（②③④⑤ + 分支键）全 ok；`extract_declared_stances` err=None（② needed×3、③④⑤ not_needed 各带理由）；⑤ 视图对照复核 ⊆ change 产物（5.4 留痕）；双检查器无回归 | 一致 |

### master 同步带入面（非本分支改动，一致性无涉但留痕）

merge `4823bf2` 带入：rebind-andops-machine-115 收口链（`.opencode/machines/115.env` 新增、`active`→115、归档 change 三件套）+ fix-anchor-line-pairing 收口链（`check_verification_pipeline.py` `pair_anchor_refs` 纯函数、对应单测）+ 3 份 admit 治理报告 + 2 个 commands/*.md 勘误。这些均为 master 已验证内容（T2 三轮全绿 @115），不改变本分支 4 change 的实现↔产物对齐关系。

### 验证闭环步骤三态（本轮）

| # | 步骤 | 结局 | 结果与理由 |
|---|------|------|-----------|
| 前置 | 入口 / 改动 / 完整性 / 三方案 / 镜像同步 | 执行 | ops_gate allowed ✓；4 change 全 complete ✓；docs_triad 逐键全 ok ✓；表态段解析 err 全 None ✓；diff 命中 skills/（携带面）→ `local_copy_sync.py` mirrored=0 |
| 1 | 固化 | 执行 | `0f451e0`（6 文件 +96/-8：⑤ 自身三方案 3 README + change 产物范围扩展） |
| 2 | 同步主干 | 执行 | merge master（`4823bf2`）→ 合并提交 `625389d`；**零冲突**（第三轮两处元数据机械冲突形态本轮未复现） |
| 3 | 冲突解决 | 不适用 | 步骤 2 零冲突 |
| 4 | 一致性核对 | 执行 | 本节（可复核 CRITICAL 数：0） |
| 5 | 推送 | 执行 | `0f600a3..625389d` → origin |
| 6 | 检出 | 执行 | 115（omen，192.168.31.115）worktree ff 至 `625389d`，树干净；fetch 两拒（worktree 占用 ref）改走 worktree 侧 FETCH_HEAD（偏差记账见 qualify-report） |
| G0 | ensure-ready | 执行 | `check --json` → `{"overall":"pass"}` rc=0（入口实际接口无 `--env` 形参，按 usage 重跑） |
| 7 | unit | 执行 | andops **223/223 pass**（上轮 RED 消除）/ cli **98+2skip pass**；指纹 `002896f` 一致 |
| 8 | warm / build / up | 执行 + 不适用 | warm 不适用（入口未暴露）；build 零清单幂等；up 幂等建 ns `andops-feature-add-runner-go-image` |
| 9 | systest / e2e | 执行 | systest **18/18**；e2e 全动词演练自闭环全过（build→up→check→smoke→recycle×2→entry-contract） |
| — | static（非流水线步） | 执行 | shell-syntax rc=0（`latest/checks/shell-syntax.json`，指纹一致） |
| 10–11 | 证据 + 提交推送 | 执行 | 本报告 + qualify-report.md（首建，模板正典结构）+ 四层证据随本次提交推送 |

**证据有效性**：本地树指纹复算 = `002896f9fb107bc9…`，与 unit/andops、unit/cli、systest/andops、e2e 四份 `summary.json`（status=pass）及 `checks/shell-syntax.json`（rc=0）逐一相等；证据目录属指纹排除面，入库不使证据失效。

**判定说明**：4 change 任务全部完成且双检查器全绿（check_norms errors=0 / check_skill_contracts 0 命中），合并树锚点抽样全部在位，无「change 声明已做而代码缺失」或「代码行为与 change 矛盾」形态；第三轮 WARNING（入口对 runner-go 栈未接通，change ② 显式登记非目标）维持原判定——无位置证据、边界内缺口，记账继续。分支现为**可合并态**，交 `and-feature-admit` 重评。
