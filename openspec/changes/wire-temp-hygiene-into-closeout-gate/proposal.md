# Proposal

## Why

`norms/core/AGENTS-project.md` §5.2（`:205-209`）三条义务——临时资源统一 `temp/`、提交前清理、[禁止] 根目录散落——在收口链**零消费**：qualify / admit 义务段、门禁三件套、`gate-rubric.md` 全文检索临时 / 残留 / 卫生 / 清理均零命中。

检测器其实已经存在：`check_stray_files.py`（判据已对齐 §5.2，只判未跟踪件、排除受管面），但**未接线**——没有任何准出 / 收口套件调用它（F-179 已登记同族）。于是「多余内容」可静默入库 master：

- 下游实证（myagent）：`.tmp/` 两文件已 tracked 入库、`temp/` 167 件未清、主干未跟踪 1934 件；
- 本仓实证：master 工作区现存 5 个未跟踪临时件（`.dsh/tmp-dispatch/`、`tmp-plan2.json`、`tmp_dispatch_n.py`、`tmp_items.py`、`tmp_plan2.py`），无任何门禁拦下。

## What Changes

- **接线既有检测器**：`check_stray_files.py` 接入准出（提交前守卫）与收口（admit 复跑）两处消费点；[禁止] 新建第二份检测器或复制其判据。
- **引擎面输出**：`judge()` 增 `stray_files` 字段（消费该 checker 的判定函数，不复制逻辑），违规路径进 `reasons`。
- **rubric 增语义项**：未跟踪散落件 → `fail`（fail-closed），判据行落 `gate-rubric.md` §一。
- **执行腿分档为「只阻断不删除」**：检测面不删任何件（无需授权）；清理与删除仍归 `and-env-tidy` 清理审计 + reclaim 授权通道（`safety-redlines.md` §三）。
- **边界**：本 change 只接 `check_stray_files.py`；`worktree_shell_clean.py` 的接线归 F-179，不在本 change 范围。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_merge_check.py`（`stray_files` 字段与 `reasons` 接入）
- `skills/_shared/tests/check_stray_files.py`（如需从「脚本」变为「可 import 的判定函数」，本 change 只做接口暴露，判据不动）
- `skills/_shared/references/gate-rubric.md`（§一 机械面增 `stray_files` 行）
- `skills/and-feature-qualify/references/verify-standards.md`、`skills/and-feature-admit/references/integration-standards.md`（两处消费点义务）
- `skills/_shared/references/safety-redlines.md`（仅确认「检测不删件」与 §三 授权删除的边界，不改判据）
- 台账承接：F-171（与 F-179 同域不同对象）

## 上游引用

- 临时资源义务：`norms/core/AGENTS-project.md` §5.2（`:205-209`）与自检清单项（`:301`）
- 残留物回收与授权删除：`skills/_shared/references/reclaim-contract.md`、`skills/_shared/references/safety-redlines.md` §三
- 门禁机械面判据：`skills/_shared/references/gate-rubric.md` §一
- 既有检测器判据：`skills/_shared/tests/check_stray_files.py`（判据权威指向 §5.2）
- 台账：F-171（F-179 为同族「已落地工具未接线」的另一对象）
