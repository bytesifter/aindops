# Proposal

## Why

`carrier` 一词在本仓已长出五义：承载形态（skill / entry / CLI）、测试执行载体（`local` / `in-image` / `shared-runner`）、承接态四态（`live` / `dangling` / `stale` / `legacy`）、行为面（program 面内 markdown）、迭代载体（在途快照统计）。中文侧同时有「执行载体」双义对撞——6 个 skill 的固定小节写「执行载体：`scripts/machine.sh`」（承载能力的脚本），而测试规范写「执行载体 = 测试执行环境原型」。台账 F-88 只记了两义，实测五义；跨文档阅读同名两义，模板与 checker 引用时口径漂移。

本仓口径已由人裁决（2026-12-09）：**声明面键 `test_units.carrier` 冻结不动**（不允许跨项目迁移），因此收敛方向只能是「`carrier` 独占测试执行载体一义，其余四义让位」。

## What Changes

- **`carrier` 收敛为单一义**：测试执行载体，与冻结的声明面键 `test_units.carrier` 一一对应；散文面首次出现 [必须] 带中文限定「执行载体」。
- **承载形态**：中文词保留（`docs/architecture/system-model.md` §7、`norms/core/AGENTS-skill.md`），**英文 `carrier` 脱钩**——该义不再叫 carrier。
- **承接态**：`carrier_state` → `assignment_state`（对外可见键名与文档用语），中文统一「承接态」；内部函数名（`parse_carrier` / `_classify_carrier` / `_carrier_segment` / `carrier_problems`）保留不改，避免 diff 膨胀到不可评审。
- **行为面**：`BEHAVIOR_CARRIER_SUFFIX` → `behavior_surface`，`_classify_path` 返回值 `"carrier"` → `"behavior_surface"`，归类输出键 `carriers` → `behavior_surfaces`，中文「行为面」。
- **迭代载体**：`loop_ops_metrics.py` 的 `carriers` → `iterations`；feature 系列 skill 中 33 处裸「载体」（指迭代级对象：worktree / 分支 / 会话）统一加限定为「迭代载体」。
- **执行载体（脚本义）让位**：「执行载体」专属测试执行环境原型；6 个 skill 的固定小节 `**执行载体**：` 改为 `**引擎**：`（`aind-machine-provision` / `-repair` / `-observe` / `-retire` / `aind-localenv-clean` / `aind-localenv-migrate`）。
- **`build` 两义加限定**：入口动词 `build` = 「镜像构建」；`npm run build` / `tsc` = 「程序构建」（脚本名不改，npm 生态惯例）。
- **新增同名词消歧纪律**：`norms/core/AGENTS-glossary.md` 增一节——一术语一概念；同词多义 [必须] 带承载对象限定；新造同义自造词 [禁止]，只可经词表登记。

## Capabilities

### New Capabilities

（无——本 change 为术语收敛与内部标识符重命名，系统可观测行为面不变）

### Modified Capabilities

（无——纯术语与命名收敛，按项目惯例在 `.openspec.yaml` 声明 `skip_specs: true`，依据 `AGENTS.md` §六.9「openspec 不设 specs」）

## Impact

- **核心层规范**：`norms/core/AGENTS-test.md`（执行载体口径）、`norms/core/AGENTS-skill.md`（承载形态定性句）、`norms/core/AGENTS-glossary.md`（消歧纪律节 + 术语辨识）、`norms/core/evidence-contract.md`、`norms/core/gate-rubric.md`、`norms/core/verification-pipeline.md`。
- **流程层规范**：`norms/flow/AGENTS-deploy.md`（§10.1 `carrier` 执行载体口径）、`norms/flow/AGENTS-test-flow.md`（证据字段与静态检查载体句）。
- **契约快照面**：`skills/_shared/references/` 下 `evidence-contract.md` / `gate-rubric.md` / `verification-pipeline.md` 三份由 `sync_core_snapshot.py` 重生成，[禁止] 手改。
- **架构与参考文档**：`docs/architecture/system-model.md` §7、`docs/reference/objects.md`。
- **引擎与守卫**：`skills/_shared/scripts/ledger/ledger.py`（`carrier_state` 键与四态常量）、`skills/_shared/worktree_merge_check.py`（行为面归类）、`skills/_shared/loop_ops_metrics.py`（迭代载体统计）、`skills/_shared/tests/check_issue_ledger.py` / `check_demand_backlog.py` / `check_milestone_ledger.py`（承接判据函数与文案）、对应单测。
- **skill 声明面**：6 个机器域 / 本机域 skill 的固定小节标题（引擎）、4 个 feature 系列 skill 的迭代载体措辞、`aind-workitem-dispatch/SKILL.md` 与 `aind-workitem-register/references/ledger-standards.md`（`carrier_state` 键引用）。
- **装配副本**：`.dsh/skills/` 镜像同批同步（`local_copy_sync.py`），SHA256 对拍零漂移。
- **跨批次协调**：`norms/core/AGENTS-skill.md` 与批次 ⑤（`checker-consistency`：F-112 / F-106）同文件不同节——合并顺序约定为 ④ 先合、⑤ 后合。
