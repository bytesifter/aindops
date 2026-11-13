# Proposal：fix-ev-root-clobber-in-verb-test

## Why

F-27 收口（集成收口报告 20261113-220102）的 T2 确证：「一轮 T2 一个档案袋目录」契约被 `verb_test` 的裸 `local EV_ROOT EV_LATEST`（deploy.sh:1059）击穿——bash 5.3 local-shadow 实证：裸声明清空继承的环境值（`VIA_LOCAL_BARE` 现造目录 / 显式 `${EV_ROOT:-}` 继承钉住），`evidence_root` 的环境值优先层在 verb_test 链路不可达。T2 证据落点分裂（unit/e2e pass 但落进现造目录），台账 F-27 保持已派发。契约 (14) 组直测 `evidence_root`，未覆盖 verb_test 层——TDD 盲区。

## What Changes

- **实现**：`deploy/deploy.sh` verb_test 的 `local EV_ROOT EV_LATEST` 改显式继承（`local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"`）——环境值穿透 local 层到达 `evidence_root`。
- **契约**：entry-contract.test.sh (14) 组增 **(14-g) 链路级断言**——经 `verb_test` 同款 local 声明形态调用 `evidence_root`，环境值仍生效（封堵本次 TDD 盲区：直测函数 ≠ 链路行为）。
- 台账 F-27 随本 change 准入关闭（排除面 + 钉目录两半齐）。

## Capabilities

（本仓 `openspec/` 不承载 specs；`.openspec.yaml` 已声明 `skip_specs: true`。）

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- `deploy/deploy.sh`：verb_test 一行（local 显式继承）；行为面：T2 / 契约沙箱的显式 `EV_ROOT` 从此真实生效。
- `deploy/tests/entry-contract.test.sh`：(14-g) 链路断言。
- 台账：F-27 关闭随本 change 准入登记。
