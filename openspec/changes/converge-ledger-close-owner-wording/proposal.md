# Proposal

## Why

F-114：台账关闭 owner 两说——`norms/AGENTS-docs.md` §1.8 常驻台账页条同句内「admit 归档后按承接关闭」与「台账写动作经台账四 skill（register / grade / close / dispatch）执行」主体冲突：枚举不含 admit，而随包标准（`and-feature-admit` integration-standards :148、`and-feature-qualify` verify-standards :174、`_shared/references/ledger-contract.md` :39）已把关闭归口 admit。读者与执行方按任一侧都改不动，须在权威面一次收敛。

## What Changes

- §1.8 常驻台账页条的写动作枚举补 admit 归口：改为「台账写动作经台账 skill（register / grade / close / dispatch）执行、关闭归口 admit（归档阶段批量 + `and-workitem-close` 单件通道）」——分工指名完整化，关闭细则留指针（`ledger-standards.md` §五）。
- 同句的 committer / 投影口径由同批 `align-norm-surface-with-ledger-projection` 修（同文件同行另一语义点，本 change 不触碰该点）。
- 随包标准侧的关闭归口表述在三处降指针（`dedupe-ledger-participation-restatement` 承载本批 F-116），本 change 只保证权威面自洽后指针有唯一落点。

## Capabilities

### New Capabilities

（无——纯规范面措辞收敛，`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9）

## Impact

- `norms/AGENTS-docs.md` §1.8（关闭归口语义点一句）
- 一致性依赖：同批 `align-norm-surface-with-ledger-projection`（同行 committer 语义点）、`dedupe-ledger-participation-restatement`（三处降指针后权威唯一）
- 守卫面：`check_norms.py .` 复跑
- 台账承接：F-114

## change 清单（本批迭代 2026.11.23-ledger-reliability-norm-surface）

- `align-norm-surface-with-ledger-projection`（承接 F-134 / F-135 / F-136）
- `converge-ledger-close-owner-wording`（本 change，承接 F-114）
- `dedupe-ledger-participation-restatement`（承接 F-116）
- `fix-ledger-append-render`（承接 F-140）
- 承接三段：`2026.11.23-ledger-reliability-norm-surface/ledger-reliability-norm-surface/feature/ledger-reliability-norm-surface`
