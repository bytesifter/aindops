# Design

## Context

见 `proposal.md - Why`。当前约束：

- 唯一未合并的在途实现是 W1 `add-session-archive-handoff`（13/13，独立 worktree）；
- W2-W5 在 `feature/closeout-refactor`，均 0 task；W3 与 W1 同改 `integration-standards.md`；
- 已合并 worktree 的 active change 是陈旧副本（`add-dsh-state-reader` 等）；
- `release` 是 admit 之后的旁路，不是主链第三阶段；
- 本仓 `openspec/` 不设 specs，本 change `.openspec.yaml` 已声明 `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 用 **A 对象表 + B 动作表 + C 运行实例表** 统一对象、动作、身份、顺序、跳过。
- 覆盖完整生命周期：commit / compile / build / test / deploy / push / merge / archive / promote / reclaim / handoff / audit / delete / release。
- 明确 **临时 / durable / released** 与 **repo / host / machine** 两轴。
- 明确 **qualify → admit 主链**，tidy / discard / release 旁路。
- 让 W1 作为 session 行消费 A/B/C，不再自造三 owner。

**Non-Goals:**

- 不新增 skill / 不新增编排器；
- 不实现 DSH 自动归档 adapter；
- 不实现 `and-version-release`；
- 不清理陈旧 worktree；
- 不在本 change 归档 W1 / W2 / W3。

## Decisions

### D1 两轴：lifetime × owner

**选择**：

```text
lifetime = ephemeral / durable / released
owner    = repo / host / machine
```

- `ephemeral`：只存在于一轮迭代，admit 成功后必须删除 / 回收；
- `durable`：必须留在仓库 / 机器声明，跨迭代存活；
- `released`：durable 经 `and-version-release` 发布后的版本态；
- `external` 不是 lifetime，是 owner（host / machine）；
- `permanent` 不再作为 class；在文档里只作为 `released` 的口语说法。

**理由**：之前把 `external` 当第三类，导致“target ns 是临时还是外部”无法回答；两轴后每个对象都有明确 lifetime + owner。

### D2 A 对象生命周期表

**选择**：列：

```text
object_type | lifetime | owner | produced_by | consumed_by | close_disposition | identity_kind | identity_pattern | authority | validation
```

至少覆盖：

```text
source / compiled-output / build-artifact / image / test-evidence
commit / remote-ref / master-commit / release-artifact
feature-branch / local-worktree / target-worktree
k8s-ns / pod / job / image-tag / build-cache
active-change / archived-change / iteration-docs / report
session / ledger-entry / requirement / declaration / generated-file
```

**理由**：构建、编译、推送、部署、发布产生的对象必须出现在 A；否则 B 产出的对象没有类型。

### D3 B 动作表

**选择**：列：

```text
action_id | phase | consumes | produces | executor | requires | requirement | skip_policy | evidence | failure
```

动作至少：

```text
validate-identity / commit / compile / build / test / ensure-ready
supply-worktree / up / deploy / collect / push / gate / merge / archive
push-master / promote / reclaim / handoff / audit / delete / release / report
```

- `phase` ∈ qualify / admit / tidy / discard / release；
- `consumes` / `produces` 必须引用 A 的 object_type；
- `requires` 声明 DAG；
- `requirement` ∈ required / conditional / optional / manual；
- `skip_policy` 写条件（如 `env=skip`、`plan=not_needed`、`object absent`、`host unsupported`）。

**理由**：动作表不只是“回收”，而是完整生产 / 转换 / 发布 / 处置图。

### D4 C 运行实例表

**选择**：`dev-notes/feature/<iteration>/lifecycle.json`：

```json
{
  "iteration": "<YYYY.MM.DD>-<feat_dir>",
  "branch": "feature/<...>",
  "run_id": "<timestamp>",
  "objects": [
    {
      "object_id": "...",
      "object_type": "session",
      "identity_value": "ses_...",
      "lifetime": "ephemeral",
      "owner": "host",
      "stage": "admit",
      "state": "pending-archive",
      "last_action": "handoff-session",
      "next_action": "archive-session",
      "evidence": "...",
      "blocked": "blocked-host",
      "skip_reason": null,
      "skip_authority": null
    }
  ]
}
```

- 报告只渲染 C；
- C 是 **durable 记录**（随迭代目录入库），不是临时清单；
- qualify 创建，admit 更新，tidy / discard 只读；
- 模板 `integration-report` / `governance-report` 不再各写两张表。

### D5 阶段 owner

**选择**：

```text
主链：qualify → admit
旁路：admit 之后 tidy / discard / release
```

- qualify：创建 / 登记临时对象；记录 durable 证据；不回收。
- admit：当轮对象端到端——promote durable、reclaim ephemeral、handoff 会话；**不把会话交给 tidy**。
- tidy：只读审计历史 / 超期 / 孤儿；发现当轮未收口 → 记「admit 未收口」，不接管。
- discard：只删除经授权孤儿 / 未合并对象；不碰 durable / released。
- release：只消费 durable，产生 released；不参与 admit 主链。

### D6 顺序：阶段 + DAG + 状态

**选择**：

- 阶段顺序固定：qualify → admit；旁路在 admit 后；
- 动作顺序由 B 的 `requires` 组成 DAG，不写固定线性顺序；
- 对象状态顺序：`created → active → promoted/archived → pending-reclaim → reclaimed/deleted`；
- 可并行：`parallel_with`（如 `reclaim-target` 与 `handoff-session`）；
- `C.next_action` 只取依赖满足的 ready 动作。

**理由**：固定线性表无法表达并行、条件跳过和重入。

### D7 跳过语义

**选择**：B `requirement` + C `state`：

| B requirement | 允许的 C 终态 |
|---|---|
| required | done / failed / blocked |
| conditional | done / not_applicable / failed / blocked |
| optional | done / skipped(waived) / not_applicable / failed |
| manual | done / blocked / skipped(waived)（需人授权） |

- `not_applicable`：对象不存在 / 阶段不适用；
- `skipped(waived)`：对象存在但计划 / 门禁允许豁免；
- `blocked`：不能执行，不是跳过；
- `skipped(waived)` 必须带 `skip_reason + skip_authority`；
- `required` 不能 skip；
- checker 断言 B/C 匹配。

### D8 skill 集成

**选择**：每个 skill 启动时：

```text
1. 读 A / B
2. 读或创建 C
3. 按 mode phase 过滤 B
4. 算 ready / skipped / blocked
5. 只执行 executor=本 skill 的 action
6. 更新 C
7. 报告只渲染 C
```

- skill 不复制 A/B 正文，只指针引用；
- `and-feature-qualify` 负责 C 初建与 qualify 动作；
- `and-feature-admit` 负责 C 更新与 admit 动作；
- `and-env-tidy` / `and-feature-discard` 只读 C；
- `and-version-release` 只读 durable / C 的 released 行。

### D9 身份与命名

**选择**：

- 分支：`feature/<iteration>`（优先）与 `feature/<change>`（允许）；禁止嵌套斜杠超过 2 段；
- `feat_dir` = 分支去 `feature/`、`/` 转 `-`；
- `iteration dir` = `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>`；
- `k8s ns` = `<namespace>[-<ns_prefix>]-<branch-normalized>`，DNS-1123，超长截断 + 哈希；
- `target worktree` = `~/.andops/worktrees/<project>/<branch>`；
- `image tag` 与 `branch-normalized` 同源；
- `change` = kebab；`F-xx` / `D-xx` 稳定；`release tag` 由 release 规则；
- `validate-identity` 在 admit 前校验；同 ns / 同 image tag 的并行分支禁止。

### D10 报告只渲染 C

**选择**：

- `integration-report.md` / `governance-report.md` 各只保留一张 `## 生命周期对象清单`；
- 删除「合并后回收」+「待归档会话」两张表；
- C 的 `state` / `next_action` / `skip_reason` 是报告主列；
- T1 / T2 只追加 C 行，不改历史。

### D11 W1 集成

**选择**：W1 **不合并**，标为 `superseded`：

- W1 的三 owner（admit / tidy / discard 都只交接）与 A/B/C 冲突；
- 只移植 session 机制：`archivedSessionIds` 复核、`blocked-host`、本地工作树删除前置、session 测试；
- session 行由本 change 的 A/B/C 定义，admit 拥有 `archive-session` 动作；
- W1 分支 / commit `bb680ccb` 保留为 pilot / 证据，不直接合并；
- W1 的 change 在后续独立归档，不阻塞本 change。

**理由**：先合 W1 会先引入一版错误 ownership，再由本 change 改掉；架构正确性优先，W1 只作为输入。

### D12 审计结论与迁移

**选择**：

- 已合并 worktree 的 active change 是陈旧副本，冻结勿用；
- W1 标 superseded；W3 直接消费本 change 的 A/B/C；W2 在 W3 后；
- W4 / W5 与本 change 无直接冲突，可独立；
- 本 change 不改陈旧 worktree，不清理、不删除。

## Risks / Trade-offs

- [B 表变 god table] → 用 `phase` + `executor` + `requires` 分段；A/B 静态、C 运行，报告只 C。
- [C 文件成为第二个权威] → `lifecycle.json` 只记录实例；type/action 必须来自 A/B，checker 拒未声明值。
- [命名歧义] → `validate-identity` 在 admit 前阻断；branch 两种模式都要可解析。
- [host 无删除能力] → `blocked-host`，不伪造 `deleted`；不把 session 改判 durable。
- [W1/W3 冲突] → W1 先合；W3 只引用不复制；W2 后。
- [旧 active change 被误用] → 已合并 worktree 的 active change 冻结；以 master / W1 为准。
- [release 被塞进主链] → release 是旁路；B 的 release phase 只由 version-release 消费。

## Migration Plan

1. 定义 `lifecycle-object-contract.md`（A/B/C）。
2. 改 `reclaim-contract` / `inventory-contract` 为指针 + session 行。
3. 改四个 closeout skill 的 SKILL / references，接入 A/B/C。
4. 改报告模板与 checker。
5. W1 合入后 update-change 成 C 行。
6. W3 消费 A/B/C；W2 后。
7. 跑 checker / 419 套件 / docs。
8. 回滚：revert 本 change；旧 closeout 契约恢复；不涉及宿主写入。

## Open Questions

- `lifecycle.json` 首版是否只做 schema + 示例，不做运行时写入？本 change 只规划，实现时定。
- release 是否复用 version-release 占位，还是先只声明 `release` 动作？首版只声明。
- W1 的 `archive-session` 是否在 W1 合入前改，还是 W1 合入后 update-change？本 change 默认后者。
- 陈旧 worktree 是否在本 change 归档 / 删除？非目标，冻结即可。
