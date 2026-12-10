# Proposal

## Why

F-183 记录 `runs` 证据档案 19,186,097 字节 / 2,496 件超 12,582,912 预算；**2026-12-10 再测**（`volume_report.py`，git-head 基线）为 **11,323,740 字节 / 1,648 件，`over=false`**——超线已随历史收口自然回落。剩余缺口是**没有成文的留存量口径**：`raw-evidence-contract.md` §五只说「仓内留存窗口」，未给天数与最小保留量；`volume` 段只有预算线，没有窗口取值。没有窗口口径，下一次增长仍只能靠人临场决定删什么、会不会丢证据。

## What Changes

- `agents-defaults.yaml` `volume` 段增 `runs_retention_days: 30`（可迭代默认值）。
- `raw-evidence-contract.md` §五明确：`runs` 留存窗口 = 默认 30 天，且每个 `(层 / 被测单位)` 至少保留最新 1 次；窗口外且已有更新一次的可清理，清理前 [必须] 复测预算并留台账；预算线不因超线上调。
- **本 change 不删任何证据**：再测未超线，无删除必要；窗口口径为后续治理轮提供可判定依据。
- 核心快照再生 + `.dsh` 镜像同步。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；取值面与契约文本，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，无删除 / 回收行为变化。）

## Impact

- `norms/agents-defaults.yaml` `volume.runs_retention_days`、`norms/core/raw-evidence-contract.md` §五、生成快照、`.dsh` 镜像。
- 无证据删除；`volume_report` 再测 under budget（证据落本迭代 test-reports）。

## 触碰路径

```text
norms/agents-defaults.yaml
norms/core/raw-evidence-contract.md
```
