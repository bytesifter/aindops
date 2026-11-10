# change↔代码一致性核对报告 —— wire-test-plan-gate

- 时间：2026-11-04（qualify 闭环步骤 4）
- 档位（profile）：delivery
- 核对对象：前置门禁口径重取的 change 列表——`wire-test-plan-gate`（branch）、`add-host-liveness-probe`（diff）
- 结论：**可复核 CRITICAL 数：0**（2026-11-05 补课段正式 qualify 轮复证仍为 0，见文末该轮记录）

## 验证过程留痕（standards §二 / §三）

- **执行入口门禁**：`worktree_ops_gate.py --dir .` → `allowed=true`（worktree `clever-comet`，落分支前分支名 `feature/add-host-liveness-probe` 与本轮 change 不匹配 → 按「游离态落 `feature/<change>`」落 `feature/wire-test-plan-gate`）。
- **change 完整性**：携带 changes 重取两次（门禁时刻 / 核对时刻，口径一致）——`wire-test-plan-gate` 11/11 `complete`、`add-host-liveness-probe` 29/29 `complete`。
- **计划读面（standards §二，本轮新条款首次执行）**：两个 change 的 `dev-notes/test-plans/<change>/README.md` 均缺失 → 按 §二输出缺失提示与补写指引（指向 `AGENTS-test.md` §1.3 表态格式），留痕不阻断；验证层按 §三优先级链回落 skill 默认（delivery 全义务层：unit/andops、unit/cli、systest/andops、e2e；static 为 master 合并带入的新声明层，一并执行）。补写指引：计划可在证据产出后无损补写（`code_fingerprint` 已排除 `dev-notes/test-plans/`，本轮证据指纹 `16e4d30` 不受计划入库影响）。
- **镜像同步**：本轮改动命中 `skills/` → `local_copy_sync.py` 验证前重跑（`mirrored: 0`，apply 期间已同步、幂等一致），测试的 skill = 本轮改的 skill。
- **同步主干冲突**：`test_worktree_merge_check.py` 头部清单 docstring 两处冲突（源 + 镜像）——本轮改写「代码指纹」行 × master 新增「静态检查 §4.4」行，机械冲突无业务重叠，两侧条目并存解决；合并后引擎测试 59 例全绿。
- **目标机流程**：ensure-ready `check --json` → `{"overall":"pass"}`；unit（andops / cli）先于构建全 pass；`warm` 未暴露 → 不适用；build 零清单幂等、up 建 ns；systest/andops、static、e2e 全 pass；四份证据指纹一致 `16e4d30`（新算法于目标机收集方生效实证）、carrier 与声明一致。


## 核对方法

逐条对照 `openspec/changes/wire-test-plan-gate/specs/**/spec.md`（delta requirements）与实现面（skill 标准、共享引擎、测试、规范）；按 finding 的证据强度判定（仅带 `<file>:<lines>` 的 CRITICAL 停下）。

## wire-test-plan-gate

### and-feature-qualify delta（4 requirements）

| requirement | 实现证据 | 判定 |
|---|---|---|
| 前置门禁读取计划表态 | `verify-standards.md` §二（计划读面条款：查 `dev-notes/test-plans/<change>/README.md` 内嵌 ` ```test-stances `；[禁止] 关键词推断；段/层缺失视同 needed） | 一致 |
| 计划缺失提示补写并留痕 | 同上条款缺失分支（提示 + 指引 §1.3 + 留痕 + 不阻断；指纹已排除计划目录引用 §3.2） | 一致 |
| 表态驱动验证层装配 | §三优先级链（needed 逐义务单位取证 / not_needed 理由非空豁免 / 空理由视同 needed）+ §六义务覆盖条款 | 一致 |
| 层装配优先级链 | §三（显式输入 > 计划表态 > skill 默认；偏离留痕；计划缺失回落默认并留痕）+ `SKILL.md` 入参表与默认链 | 一致 |

### and-feature-admit delta（2 requirements）

| requirement | 实现证据 | 判定 |
|---|---|---|
| 指纹排除非被测产物目录 | `worktree_merge_check.py` `FINGERPRINT_EXCLUDES` 三目录；`test_code_fingerprint_ignores_plans_and_governance_dirs`（commit 进 HEAD 验证，先红后绿） | 一致 |
| 被测与一致性对象保持计入 | 同测试第三段（`skills/` 变更指纹仍变）；docs-consistency 断言对象未排除 | 一致 |

### 提案边界

非目标（入口 fail-fast / run 目录派生 / 归档补计划 / 空壳根因）均未越界实施；Impact 面与实际 17 文件改动一致。

## add-host-liveness-probe（沿用核对）

- 上轮 qualify 核对结论：可复核 CRITICAL 数 0（报告 `dev-notes/test-reports/add-host-liveness-probe/consistency-report.md`）。
- 本轮延续性证据：`git diff b51b0a3..master -- deploy/` 显示 master 侧 `deploy/deploy.sh` +171 行等为 align/localenv 收口轮**已验证内容**；本轮提交 `a810f6d` 未触碰 deploy / cli（17 文件清单零命中）。实现边界未被本轮改动，上轮结论沿用。

## finding 记账（均不阻断）

- **WARNING**（`skills/and-feature-qualify/references/verify-standards.md` §二计划读面条款）：「change 口径同前置门禁的携带 changes 列表」未明写「逐 change 循环读取」，多 change 场景依赖执行者展开。无行为缺陷（本轮已按逐 change 执行）。无位置证据之外的复核入口：`verify-standards.md:29`。处置：记账，可随下一轮 skill 标准修订一并收紧措辞。
- **SUGGESTION**（specs/and-feature-qualify R2 场景「补写发生在证据产出后」）：依赖 §3.2 排除面为前提，spec 文本已显式引用，无需行动。
- **注**：master 合并带入静态检查功能（AGENTS-test §4.4，merge_check 内 9 个新测试）；合并后引擎 59 测试全绿，排除面语义与新功能共存无冲突，delta 无需修订。


## 勘误（2026-11-04 补记账，backfill-stranded-test-plans 执行期实证）

上文「四份证据指纹一致 `16e4d30`（新算法于目标机收集方生效实证）」系**误报**，更正：

- `16e4d30` 是**单剔除口径**的值——`deploy.sh` 的 `fingerprint()` 管道当时仅排除 `dev-notes/test-reports/`，彼时树上 `dev-notes/test-plans/`（30 文件）与 `dev-notes/governance/`（81 文件）均进入哈希。
- wire-test-plan-gate change 只扩展了判定方剔除面（`worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES` 三剔除），收集方管道未同步；同一棵树三剔除值为 `0f40e9e` ≠ `16e4d30`。「四份指纹一致」只证明收集方内部自洽，不构成与门禁判定口径一致的实证。
- 后果：admit G3 以三剔除值寻址证据时必判 stale——补计划无法过闸，与计划存在与否无关。
- 处置：`deploy.sh` `fingerprint()` 管道同步三剔除（修复输出与门禁 `code_fingerprint` 字节级一致，已验证 `0f40e9efac...`）、wire 分支重取证（证据字段与判定方同口径）、backfill-stranded-test-plans change 跟踪全流程。本报告其余 findings 不受影响。

## 2026-11-05 轮：补课段（b7bf341..c65adf8）正式 qualify

- 时间：2026-11-05
- 档位（profile）：delivery
- 核对对象（口径重取，`worktree_branch_changes.py`）：`wire-test-plan-gate`（branch）、`add-host-liveness-probe`（diff）、`backfill-stranded-test-plans`（diff）——较上轮新增 backfill
- 结论：**可复核 CRITICAL 数：0**

### 验证过程留痕（standards §二 / §三）

- **执行入口门禁**：`worktree_ops_gate.py --dir .` → `allowed=true`（`feature/wire-test-plan-gate`，非 master）。
- **change 完整性**（`worktree_merge_check.py --completeness-only` ×3）：wire 11/11、add-host 29/29、backfill 10/10 全 `complete` → 放行。
- **计划读面**：wire 计划表态段实读 = 三层 `needed`；add-host / backfill 计划不在本分支（add-host 计划随其分支补课 commit `f437057` 落于 add-host 线）→ 按 §二留痕不阻断，验证层按 §三优先级链回落 skill 默认（`test_units` 全义务层 unit/andops、unit/cli、systest/andops + e2e + `static_checks` 声明层）——回落装配与 wire 计划表态一致。
- **镜像同步**：`git diff master --name-only` 命中 `skills/` → `local_copy_sync.py` 重跑（`mirrored: 0`，幂等一致）+ `git diff --no-index` 复核副本零差异。
- **固化**：工作树干净，无改动可提交（跳过）。
- **同步主干**：`git merge master --no-edit` → `Already up to date`（实证 `git log HEAD..master` 为空——本 worktree 建树基点已含 master `dab7d62` align 收口；此前「master 领先 127 文件」系树面 diff 方向误读，实为分支自身未合并内容的反向显示）；无冲突。
- **指纹双口径实测**：`deploy.sh` `fingerprint()` 管道输出 == 门禁 `code_fingerprint` == `86a32d2b851f...`（字节级一致）——上节勘误处置的持续实证。
- **分层测试处置**：本轮树与终态取证时点（`c65adf8`）零变化（merge 无操作 + 工作树干净），五份终态证据绑定指纹经 G3 机械复核有效 → 分层测试义务由本轮变更集内的终态取证覆盖，本轮不重复执行；目标机探针复核 ensure-ready `check --json` → `{"overall":"pass"}`，目标机 worktree @ `c65adf8` 与宿主树一致。
- **G3 完整判定**（`--change wire-test-plan-gate`）：`allowed: true`（unit / systest / e2e pass + shell-syntax pass + 11/11）。

### 一致性核对（本步重取，宿主逐 change 喂入）

**wire-test-plan-gate**：delta 6 requirements 上轮逐条判定一致；本轮核对补课段增量——

| commit | 内容 | 判定 |
|---|---|---|
| `2f17f80` | `deploy.sh` `fingerprint()` 管道三剔除（勘误处置） | 与门禁 `FINGERPRINT_EXCLUDES` 同构；双口径字节级一致实测复证 → 勘误节所列 admit 过闸风险已消解 |
| `3c27330` | 补写测试计划 | `dev-notes/test-plans/wire-test-plan-gate/README.md` 表态段三层 `needed` 实读一致 |
| `731d6e5` / `dc6778e` | backfill 工件定型与勾选 | 「指纹预期改相对断言」落地——报告不再引字面值，以门禁实测为准（本轮实测 `86a32d2` 与证据绑定一致） |
| `c72d836` / `c65adf8` | 两轮重取证 | 证据落 `latest/` 五层，G3 判定 pass |

**add-host-liveness-probe**：实现在本分支 `fa64c0c`（probe 通道），自上轮核对零变化 → 上轮结论（可复核 CRITICAL 数 0）沿用；其补课（计划 + 重取证 `f437057`）在 add-host 分支线，随该分支 qualify 轮核对。

**backfill-stranded-test-plans**：工件齐（proposal / design / tasks / README），10/10 done；三条交付核对——wire 计划补写（本分支 ✓）、口径对齐（`2f17f80` ✓）、add-host 计划补写（在 add-host 分支线）；「指纹相对断言」✓ 实测一致。

### finding 记账（均不阻断）

- **WARNING**（跨分支分布事实，无位置证据）：add-host-liveness-probe 与 backfill-stranded-test-plans 的部分交付（add-host 计划、add-host 重取证）落于 add-host 分支线（`f437057`），本分支核对范围不可见；非行为缺陷，add-host 分支 qualify 轮补齐核对。处置：记账 + 跨轮衔接。
- **WARNING**（沿用，`verify-standards.md:29`）：计划读面「逐 change 循环读取」措辞未收紧（standards 2.3 仍同文），多 change 场景依赖执行者展开。处置：沿用记账，可随下一轮 skill 标准修订一并收紧。

判定：无带 `<file>:<lines>` 证据的 CRITICAL → 不触发停止纪律（§七），继续闭环（提交本报告并推送）。
