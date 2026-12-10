# Proposal

## Why

`AGENTS-priority.md` §七 纪律四写「无机械校验阶段」，§十 又写「机械一致性由 checker 断言」（F-37）。两句字面冲突，读者对「登记动作的复核义务边界」产生两种读法：一种认为登记时无任何机械兜底、全靠人复读上一行；另一种认为 checker 已覆盖，纪律四是多余。实际是两个**时点**：`append` 登记时不跑 checker，`precommit` / 收口套件才跑。语义不写清，下一轮改记法或 checker 时无法判断纪律四是否还有效。

## What Changes

- `AGENTS-priority.md` §七 纪律四改为：「登记时点无**即时**机械校验（`append` 不跑 checker），故登记时 [必须] 顺带复核上一行的记法是否与本文件一致；机械一致性由 §十 的台账 checker 在 `precommit` / 收口套件时断言——两处**时点不同**，不构成矛盾。」
- 页脚刷新（版本 0.5 / 最后更新 2026-12-10）。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；规范表述消歧，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，判定行为不变。）

## Impact

- `norms/flow/AGENTS-priority.md` §七 纪律四。
- 无代码 / checker 改动；`check_norms` 0 error / 12 warning 不变。

## 触碰路径

```text
norms/flow/AGENTS-priority.md
```
