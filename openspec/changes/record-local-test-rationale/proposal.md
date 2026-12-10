# Proposal

## Why

「本地跑测试是否合规」的**论证**已从规范消失，只剩结论由 `carrier: local` 的正名隐含给出（F-16）。原论据「本地只有 agent 运行时」不再出现在规范中；后人只看到「`local` 指入口所在目标机本机执行」，无法复述为什么这是合规的，也无法判断哪些前提一旦变化就必须重裁。载体语义下一次改动时极易反复。

## What Changes

- `AGENTS-deploy.md` §10.1 在 `carrier` 定义后补「**`local` 合规的理由**」：执行机是薄基线（§6.2，项目工具链只在目标机），`local` 明指目标机本机执行，故不构成「开发机跑测试」；若未来允许执行机本地执行测试，本前提失效，须重裁本条并更新本句。
- 页脚刷新（版本 5.5 / 最后更新 2026-12-10）。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；规范论证补登，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，`carrier` 语义与执行行为不变。）

## Impact

- `norms/flow/AGENTS-deploy.md` §10.1。
- 无代码 / skill 改动；`check_norms` 0 error / 12 warning 不变。

## 触碰路径

```text
norms/flow/AGENTS-deploy.md
```
