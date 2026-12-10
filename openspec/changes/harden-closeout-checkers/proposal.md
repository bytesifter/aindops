# Proposal

## Why

收口套件里两个检查器存在**规则与类型 / 历史事实不匹配**的假红，使「红」不再等价于「有缺陷」：

1. `check_report_schema.py --type <非 qualify> --report <报告>` 把 qualify 专有的体例断言（「验证闭环步骤」11 行、要点区 `- 证据：` 行）套用到全部报告类型；以 2026-12-10 准入报告实测，`--type integration` 稳定报 2 条假红（步骤表期望 11 行实际 0 行 / 要点区缺证据行），与 integration schema（9 节、无步骤表）直接冲突（F-204）。
2. `check_lifecycle_object_list.py` 无参全查时对**冻结的 C 实例**报红：`dev-notes/feature/2026.11.30-rename-aindops-surface/lifecycle.json` 的 `k8s-ns` 行 `last_action=recycle` 是 B 表 `reclaim` 的历史名；契约 §4.3 又 [禁止] 回改冻结快照，红无法通过改文件消解（F-191）。

两处假红同时压着收口链：integration 报告体例检查「恒红」使人不再看它的输出，生命周期检查一旦接入准出套件将永久无法绿。真 finding 与规则错配混在一起，是治理带宽的持续消耗。

## What Changes

- `check_report_schema.py`：`check_report_body` 按报告类型分派体例断言——「验证闭环步骤」表断言由 schema 是否声明该节驱动（仅 qualify 声明），要点区 `- 证据：` 行断言仅对 qualify 生效；头部档位（profile）、必填节唯一、节结构等通用断言维持不变。非 qualify 类型不再套用 qualify 体例。
- `check_lifecycle_object_list.py`：为**终态冻结行**引入显式历史动作别名解析——B 表动作 `reclaim` 的历史名 `recycle` 只在终态（`reclaimed` / `deleted` / `archived` / `kept` / `not_applicable`）行接受，非终态使用历史名仍判红；别名表写在检查器内并与契约同步。
- `norms/core/lifecycle-object-contract.md` §4.3（权威）：补一句「冻结实例的历史动作名按别名解析」，明确 checker 对冻结面的处置，避免「契约禁止回改 vs checker 要求合法」两说并存；按核心层快照机制重新生成 `skills/_shared/references/` 与 `.dsh/` 同名副本。
- 测试：`test_check_report_schema.py` 增非 qualify 报告用例（integration 9 节 + profile → 绿；qualify 仍全断言）；`test_check_lifecycle_object_list.py` 增终态 + `recycle` 用例（绿）与非终态 + `recycle` 用例（红）。
- 以本仓真实素材回归：`--type integration --report dev-notes/governance/20261210-094842/report.md` rc=0；`check_lifecycle_object_list.py .` rc=0；qualify 模板 / 实际报告断言强度不降。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`，本 change 为检查器实现与契约文本修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，系统可观测契约（报告 schema / 生命周期对象）不变，变的是检查器对既有规则的适用范围。）

## Impact

- 代码：`skills/_shared/tests/check_report_schema.py`、`skills/_shared/tests/check_lifecycle_object_list.py`。
- 测试：`skills/_shared/tests/test_check_report_schema.py`、`skills/_shared/tests/test_check_lifecycle_object_list.py`。
- 规范：`norms/core/lifecycle-object-contract.md` §4.3（权威正文）+ `skills/_shared/references/` 生成快照 + `.dsh/` 本地镜像（快照 [禁止] 手改，经 `sync_core_snapshot.py` / `local_copy_sync.py` 再生）。
- 影响面：收口套件（准出 / 准入复跑检查器）由「假红遮蔽」变为「可判」；不改变任何报告 schema 或生命周期对象定义。

## 触碰路径

```text
skills/_shared/tests/check_report_schema.py
skills/_shared/tests/check_lifecycle_object_list.py
skills/_shared/tests/test_check_report_schema.py
skills/_shared/tests/test_check_lifecycle_object_list.py
norms/core/lifecycle-object-contract.md
skills/_shared/references/lifecycle-object-contract.md
```
