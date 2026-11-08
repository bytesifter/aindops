# change↔代码一致性核对报告 —— declare-registry-ui-surface

> **档位（profile）**：`delivery`
> **核对方式**：openspec 自带 change 一致性核对能力（`openspec-verify-change`），**只读**（未修改代码或 change 产物）
> **结论**：**可复核 CRITICAL 数：0**
> 用途：** [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入** —— G3 只消费 unit / integration / e2e 三份分层报告。

## 三维摘要

| 维度 | 结果 |
|------|------|
| Completeness | 17/17 tasks；specs 非跳过 → delta 含 1 条 MODIFIED requirement |
| Correctness | 1/1 requirement 有实现证据（见下）；scenario 覆盖由本 change 的 e2e 报告承载 |
| Coherence | design 关键决策 D1（同源代理）等有落点；无矛盾 |

## findings

### CRITICAL

无。

### WARNING

无。

### SUGGESTION

无。

## 判定依据（证明非空跑）

核对为**只读**，全部证据为 `<file>:<lines>` 形式：

- 供给枚举中的「人面向浏览器表面」落实：
  - `.opencode/machines/101.env:37-38`（`REGISTRY_UI=on` / `REGISTRY_UI_PORT=5001`）
  - `skills/and-machine-manage/scripts/provision/capabilities.tsv:8`（`ensure-registry-ui|ensure-runtime|configure-registry-ui`）
  - `skills/and-machine-manage/scripts/checks/check.sh:81,83`（`registry-ui` 判定项）
  - `skills/and-machine-manage/scripts/provision/configure-registry-ui.sh`（存在）
  - `skills/and-machine-manage/SKILL.md:81`（脚本表登记）
- design D1（同源代理）：`configure-registry-ui.sh:53` 使用 `NGINX_PROXY_PASS_URL`，全文件**无** `REGISTRY_URL=` 命中。

## 说明

- 本 change 的 e2e / integration 报告由并行会话产出并已随本分支提交（见 `dev-notes/test-reports/declare-registry-ui-surface/{integration,e2e}-report.md`），核对未改动其内容。
- 核对对象为本轮前置门禁**口径重取**的携带 change 列表（`_shared/worktree_branch_changes.py`），由宿主逐个喂入。

**最后更新**：2026-10-18 ｜ **版本**：1.0
