# Proposal

## Why

F-63 / F-163 登记同一处缺陷：`skills/and-feature-admit/references/integration-standards.md` §8.4「证据入库前复跑门禁」把命令写成 `python skills/_shared/tests/check_norms.py norms`。本迭代树实测：

```text
check_norms.py norms  -> errors=23, rc=1  （全为误报：根 AGENTS.md 判缺失 + 22 个受管标准文件判缺失 + mode-matrix 判缺失）
check_norms.py .      -> errors=0,  rc=0
```

后果不是「少一条命令」，而是 T2 证据入库门禁的两难：按标准字面执行必红 → 要么误阻断证据入库，要么执行者凭经验改参数、使标准可执行性失真。

根因不止文档：`check_norms.py` 的位置参数是**规范体系根**（含根 `AGENTS.md` 与 `norms/` 的那一级），但 `main()` 对「传错根」不设防——直接 `norm_files(root)`，把「路径错」伪装成「规范文件缺失」，23 条误导 finding 谁执行谁误诊。

另有一处同族文档缺陷：`skills/and-feature-qualify/references/verify-standards.md` §三 门表出现**两个门号 `12`**（`C 实例存在` 与 `副本同步结果`），使「第 12 门」不可引用。

## What Changes

- **文档命令修正**：`integration-standards.md` §8.4 改为 `python skills/_shared/tests/check_norms.py .`，并补一句「参数 = 仓库根（含根 `AGENTS.md`），不是 `norms/`」。
- **checker 防误诊**：`check_norms.py` 的 `main()` 在执行任何检查之前断言 `(root / "AGENTS.md").is_file()`；不成立 → 只报一条 error「给定根不含根 AGENTS.md（疑似传了 norms/ 子目录），请传仓库根」并返回 **2（用法错误）**，不再产出 23 条误导 finding。
- **门号去重**：`verify-standards.md` §三 门表重号修正（`C 实例存在` 保持 12，`副本同步结果` 改为 13），门表内引用随改。
- **回归用例**：`norms` → rc=2 且 findings=1；`.` → rc=0；两种参数形态在 `test_check_norms.py` 固化。
- 台账承接：本 change 同时关闭 F-63（T2 命令错）与 F-163（F-44 命令参数错）——两条实为同一行缺陷；F-63 原证据里的「§8.3 章号重号」现文件已不存在（`:128` 唯一 §8.3），不在本 change 范围。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/and-feature-admit/references/integration-standards.md`（§8.4 命令 + 参数口径一句）
- `skills/and-feature-qualify/references/verify-standards.md`（§三门号去重）
- `skills/_shared/tests/check_norms.py`（根目录前置断言与用法错误码）
- `skills/_shared/tests/test_check_norms.py`（两种参数形态回归）
- 台账承接：F-63、F-163

## 上游引用

- 检查器位置唯一权威：根 `AGENTS.md` §六「规范一致性检查器」声明行
- 门禁偏序：`skills/_shared/references/verification-pipeline.md`（证据入库前复跑门禁）
- 报告与证据落点：`norms/core/AGENTS-docs.md` §1.8
- 台账记法与关闭归口：`skills/and-workitem-register/references/ledger-standards.md` §五 / §九
