---
name: and-admit
version: 0.3.0
description: "master 侧准入收口（执行入口=master worktree，唯一写主干的 skill）：对已准出、已推送的 feature 分支执行准入闭环——合并门禁判定（消费 and-qualify 产出的 test-reports 与 test-plans，档位分治 + G3）、feature→master 合并（--no-ff）、变更归档、master 收口提交与发布（仅本次产物）、master 集成验证（部署 master + 完整测试）。当需要把已准出分支并入主干并归档 change 时使用。反触发：feature 侧准出（走 and-qualify）、环境看管与游离态固化 + 会话回收（走 and-tidy）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, openspec]
---

# and-admit 准入收口（执行入口=master worktree · 门禁 → 合并 → 归档 → 收口提交与发布 → 集成验证）

本 skill 是 master 侧**准入收口**的唯一入口，也是**唯一写主干的 skill**：对已准出、已推送的 feature 分支执行「合并门禁 → feature→master 合并 → 归档 → 收口提交与发布 → master 集成验证」闭环。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = feature 分支（合并）、master（收口提交）、change（归档）。

**标准权威源**：`references/integration-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`../_shared/worktree_merge_check.py`、`../_shared/worktree_inventory.py`、`../_shared/worktree_gate.py`、`../_shared/worktree_classify.py`。

## 目标（终态，AI 判定）

master 已含该 feature；其 change 已归档（spec 并入主 spec）；已在目标测试环境完成集成验证；产出集成收口报告；本地产物已提交、（领先则）已发布。

## 执行入口

**master worktree**。

## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `profile` | 验收档：`delivery` / `smoke` | `delivery` |
| `only` | 只处理指定 change / 分支 | 全部待合并对象 |

- 默认三级来源：**本次输入 > 项目声明（`.opencode/andops.yaml`）> skill 默认**。
- `smoke` 只放宽「证据强度」（见 `references/integration-standards.md`），[禁止] 放宽安全红线。

## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；只有本 skill 可写主干。
- 集群 / 部署变更 [必须] 经**项目声明的部署入口**（`.opencode/andops.yaml` 的 `deploy.entry`）；[禁止] 直连 `kubectl` / `helm` / 集群 API。
- 不可逆动作（push master / 合并）失败即停；[禁止] `--force`。
- 语义冲突 [禁止] 自动决定解法；收口提交仅限**本次运行产物**。

（共享块见 `../_shared/references/safety-redlines.md`。）

## 需要做的事（义务）

- **[门禁]** 执行入口 = master worktree。
- **[门禁]** 每个待合并对象通过合并门禁（档位 + G3 测试完整性）；未过 → 记「未合并（原因）」，不合并。
- **[义务]** feature→master 合并（`--no-ff`，只本地）；冲突：机械自动解 / 语义停下交人。
- **[义务]** 合并后回收该分支派生 ns（经项目入口；未声明则记原因跳过）。
- **[义务]** 归档资格【合并后复判】+ 归档。
- **[义务]** 收口提交（仅本次运行产物）；`origin/master..master` > 0 则发布。
- **[义务][非门禁]** 经项目入口部署 master 到目标测试环境并跑完整测试（`delivery` 三层全跑 / `smoke` 仅 unit）→ 出报告。

## 停止（目标塌）

非 master / 语义冲突交人 / git 写失败（merge / push / commit）。其余失败记账 + 继续。

## 标准驱动

- 门禁判据（档位分治 / G3）、合并、归档、收口提交与发布、master 集成验证、报告 [必须] 运行时引用 `references/integration-standards.md`（skill 内部唯一权威）。
- 归档钩子遵循 `./norms/AGENTS-openspec.md` §三；测试证据遵循 `./norms/AGENTS-test.md` §三。

## 反触发

- feature 侧准出 / 固化 / 推送 → `and-qualify`，不在本 skill 范围。
- 环境看管 / 游离态固化 / 清理回收 / 会话回收 → `and-tidy`，不在本 skill 范围。
- 普通 git 操作（改文件、rebase 等）不涉及准入收口 → 不触发本 skill。

## 与共享模块的协作边界

- 门禁判定经 `../_shared/worktree_merge_check.py`（只读确定性判定）+ AI 层语义判定。
- 执行入口门禁经 `../_shared/worktree_gate.py` G1 判定（只读，`inventory → gate`）。
- 盘点经 `../_shared/worktree_inventory.py` / `worktree_classify.py`（只读）。
- 本 skill 负责编排、合并、归档、收口提交与发布、报告。
