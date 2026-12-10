<!-- andops:snapshot from norms/core/raw-evidence-contract.md @ b102184a072b -->
﻿# raw 证据外置契约（raw-evidence-contract）
> 类型：**契约**

本文档是 raw 原始件**外置形态的跨能力契约**（change repo-volume-budget，D-26 裁决 B1）：raw 原始件不入仓，仓内只留可校验指针。消费方：`aind-feature-qualify`（收证外置）、`aind-env-tidy`（审计与预算测量）、`aind-localenv-clean`（外置根保护）、`aind-feature-discard`（回收对账）。

> 引用基准：AINDops 仓库根。

## 一、对象与落点

| 对象 | 落点 | 说明 |
|---|---|---|
| 外置原件 | `~/.aindops/evidence/<项目>/` | zip 压缩包，按采集轮次命名 |
| manifest | `dev-notes/raw/manifest.jsonl` | 仓内唯一指针面，append-only JSONL |
| 外置工具 | `./skills/_shared/scripts/raw_evidence.py` | 外置 + 守恒校验的唯一入口 |

## 二、manifest 行 schema

```json
{"path": "<原仓内路径>", "sha256": "<原始字节哈希>", "bytes": <n>, "archive": "<外置相对路径>", "round": "<采集轮次标识>", "ts": "<ISO 时刻>"}
```

- `sha256` 对**原始字节**（非 zip 包）：校验语义 = 可复核原件。
- `archive` 为相对外置根的路径（如 `2026.11.20-ledger-systemization/raw.zip`）。
- 幂等键 = `path + round`；重复外置同键报 `duplicate` 不重写。

## 三、守恒判据（外置即校验）

外置动作 [必须] 逐件：zip 外置 → 解压回读 sha256 对拍原文件 → manifest 追加。任一失配 [禁止] 删原文件、[禁止] 记 manifest——即停交人。

## 四、保护

外置根 `~/.aindops/evidence/` [必须] 在 `aind-localenv-clean` 的 deny-list（机器清理硬地板）。

## 五、与 `test-reports/runs` 的边界

- `runs` 留档件不是 raw 原始件：本契约的 raw 外置通道 [禁止] 用于 `runs`，[禁止] 把 `runs` 混入 `dev-notes/raw/manifest.jsonl`。
- `runs` 的体积治理 = **仓内留存窗口**（默认 `./norms/agents-defaults.yaml` 的 `volume.runs_retention_days` 天，且每个 `(层 / 被测单位)` 至少保留最新 1 次）+ 归档压缩 + 台账登记；预算线不因超线上调（见 `./norms/agents-defaults.yaml` 的 `volume` 段）。窗口外且已有更新一次的可清理，清理前 [必须] 复测预算并留台账（不删仍在窗口内的留档）。
- 把 `runs` 原件外置到外置根属 `relocate-runs-volume` 的独立通道（`skills/_shared/scripts/runs_evidence.py` + 同根 `runs/manifest.jsonl`），本契约不为其授权；该通道的 manifest 与守恒判据另立，[禁止] 借用本契约的 manifest schema。

**最后更新**：2026-12-10
**版本**：1.3
**相关文件**：`./skills/_shared/scripts/raw_evidence.py`、`./dev-notes/raw/manifest.jsonl`、`./norms/agents-defaults.yaml`（volume 预算段）
