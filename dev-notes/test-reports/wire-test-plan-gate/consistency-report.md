# change↔代码一致性核对报告 —— wire-test-plan-gate

- 时间：2026-11-04（qualify 闭环步骤 4）
- 档位（profile）：delivery
- 核对对象：前置门禁口径重取的 change 列表——`wire-test-plan-gate`（branch）、`add-host-liveness-probe`（diff）
- 结论：**可复核 CRITICAL 数：0**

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
