# change↔代码一致性核对报告：add-deploy-execution-read-face

- 核对时间：2026-10-24 23:02（Asia/Shanghai）
- 分支：`feature/add-deploy-execution-read-face`（7758c35）
- 档位（profile）：**delivery**
- 核对口径：`_shared/worktree_branch_changes.py` 本步重取 → `add-deploy-execution-read-face`（complete，6/6）
- 核对方式：openspec change 产物（proposal / design / tasks）↔ 分支实现（`git diff master --name-only` + 内容抽验）只读核对，未修改任何代码或 change 产物

## 结论

**可复核 CRITICAL 数：0** —— 未发现引用具体 `<file>:<lines>` 证据的 CRITICAL finding，继续闭环（推送分支）。

## 前置门禁留痕（verify-standards §二）

| 门禁 | 判定 | 依据 |
|------|------|------|
| 执行入口（非 master 会话 worktree） | 放行 | `worktree_ops_gate.py`：`allowed=true`（worktree 游离态，经 `git switch -c` 落分支） |
| 改动存在 | 通过 | 3 个规范文件修改 + 未跟踪 change 目录（4 文件），共 7 文件入库 |
| change 完整性三态 | **complete** | `worktree_merge_check.py --completeness-only`：6/6 任务完成，无未完成 / 不可判定项 |
| 本地镜像同步（本轮改 skills/ 时） | **不适用（本轮未改 skills/）** | `git diff master --name-only` 未命中 `skills/` |

## 步骤结局留痕（三态）

| 步骤 | 结局 | 记录 |
|------|------|------|
| 固化（游离态落分支 + 提交） | 执行 | `7758c35`，7 文件 149 行 |
| 同步主干（merge master） | 执行 | Already up to date，无冲突 |
| change↔代码一致性核对 | 执行 | 本报告 |
| 推送 | 执行 | 见分支远端（随证据一并推送） |
| unit | 执行 | skills 154/154 pass；cli 100/100 pass（指纹 `d25a1156059c`） |
| 部署（ensure-ready / build / up） | **不适用（已声明 skip）** | `.opencode/andops.yaml` `env: "skip"`（本仓为规范/工具仓，无部署、无环境层） |
| systest / e2e | **不适用（已声明 skip）** | 同上；证据记 `not_executed`（`latest/systest/{skills,cli}/`、`latest/e2e/`） |

偏序合规：选中步骤集 `S={unit}`，对 `unit < build < up < systest < e2e` 前缀封闭（其余步均 `not_applicable`，理由如上）。

## 核对明细（按证据强度分组）

### CRITICAL（带 `<file>:<lines>` 证据）

- 无。

### WARNING

- `proposal.md`「Impact」节出现英文词「enforcement」，与语言政策（AGENTS-language，产物禁中英夹杂）不符——**无位置证据**（措辞级 finding，未逐字定位到行；记账继续，不阻断；修正将使证据指纹失效，留待下轮随改随验）。

### SUGGESTION

- `tasks.md` 组 4 任务编号在实施期曾自 4.2 起跳（漏 4.1），apply 中已顺正为 4.1/4.2 并随提交 `7758c35` 入库——无遗留缺陷，仅留痕。

### 核对通过项（抽样举证）

- What Changes 声明的三文件改动全部落地：`norms/AGENTS-deploy.md`（新增 §3.1，104-119 行）、`norms/agents-defaults.yaml`（`deploy:` 段 163-172 行）、`norms/AGENTS-glossary.md`（「执行读面」行 42）。
- 「明确不改」核对通过：`git diff master --name-only` 共 7 文件，均在本 change 声明范围内；`skills/`、`openspec/specs/` 零改动。
- §3.1 引用锚点真实性：`norms/AGENTS-test.md` §3.2（86 行）、§4.3（155 行）；`norms/agents-defaults.yaml` `deploy.progress_heartbeat_seconds`（172 行）；根 `AGENTS.md` §六.5 默认值分离。
- `skip_specs: true`（`.openspec.yaml`）与 AGENTS.md §六.9「规范变更不建行为 spec」一致；`openspec validate --changes` 通过。
