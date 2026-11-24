# Design

## Context

- 冲突两处正文：`norms/AGENTS-openspec.md:130-131`（分支兜底 / DSH 宿主 name 传 change 名）与 `skills/and-workitem-register/references/ledger-standards.md:80`（批次建 `<feat_dir>` 树、只建一棵）。
- 同文件 `norms/AGENTS-openspec.md:129` 已声明「worktree / 分支与 change **无绑定**——一条分支可承载 0..N 个 change」：批次树与该条**自洽**，冲突只发生在 :131 的宿主建树口径（该口径写于批次派发能力落地之前）。
- `ledger.py dispatch-verify` 已断言「三名一致」（feat_dir / worktree / branch）。

## Goals / Non-Goals

**Goals**

- 让批次派发在规范下可达，消除「按 A 即违 B」的双向违规。
- 保留单 change 场景的强身份锚（name = change 名），不因例外弱化。
- 判据可机械复核，不留「谁算批次」的人工裁量。

**Non-Goals**

- 不改派发标准（per-change 建树方案被否，理由见 D1）。
- 不改 `dispatch-verify` 实现（已覆盖三名一致）。
- 不回溯改写历史迭代 README。

## Decisions

### D1 改 openspec 侧而非改派发侧

派发标准「一棵树承载 N change、一次一个会话」是批次派发的成本优势来源；改 per-change 建树会把 N 条 change 摊成 N 棵树 + N 会话，与「锁定先于建树」「一棵树」契约整体重写。

- 备选：派发改 per-change 建树——改动面覆盖 `ledger-standards` §8、`SKILL.md` 六步、`dispatch-verify`、`dispatch-plan` 的在途派生；否决。

### D2 例外判据

批次树 [必须] 同时满足：① `feat_dir` 与任一台账行 `change` 名不等；② 台账存在 `承接:` 指向该树的已派发行；③ 该批次承载 change 数 ≥1。

- 单 change 且 name 恰为该 change 名时走原规则；判据由 `dispatch-verify` 的「三名一致」输出体现，规范侧只写判据、不复述实现。

### D3 条文的写法（指针而非复述）

openspec 条只写：批次派发例外 + 判据 + 指针（`ledger-standards.md` §八）；派发标准 §8.1 加一行指针回指。判据正文单点在派发标准（已有），openspec 侧不复制流程细节。

- 理由：`AGENTS.md` §六.4 引用方向条件——A 以承载判据方式引用 B 时「A 加载 ⇒ B 加载」须成立；此处 openspec 条承载的是**规则适用例外**（自身需本地完整），流程判据指向派发标准。

## Risks / Trade-offs

- [Risk] 例外被滥用成「任何多 change 都叫批次」→ 判据三条同时成立才算，且承接行必须已推送（锁定成功判据）。
- [Risk] 与 §129「无绑定」表述重复 → 例外只写宿主建树口径，不再复述无绑定结论，避免第二处语义。
- [Trade-off] 不改 `check_norms.py` 增断言 → 规则靠 `dispatch-verify` 机械覆盖，规范侧仅文本一致；可接受（代价是口头一致性靠评审）。

## Migration Plan

1. 改 `norms/AGENTS-openspec.md` 分支兜底段（保留单 change 句，增批次例外与判据）。
2. 改 `ledger-standards.md` §8.1 加指针。
3. 复跑 `check_norms.py .` 与 `check_skill_contracts.py .`；以本轮批次树（`workitem-object-model`）为样例核对 `dispatch-verify` 输出 `ok: true`。
4. 回滚：纯文本 revert，无机制影响。

## Open Questions

无。

## 附节：建树口径推演表（迁自迭代 design 占位，2026-11-24）

| 场景 | `AGENTS-openspec.md` 结论 | `ledger-standards.md` §8.1 结论 | 一致 |
|---|---|---|---|
| 单 change（非批次派发） | DSH `create_worktree` name = change 名；分支 `feature/<change>` | 不适用（派发标准只约束批次） | 是 |
| 批次派发（`and-workitem-dispatch`，≥1 条台账项且 `feat_dir` ≠ 任一 change 名） | 树名 = `<feat_dir>`、分支 `feature/<feat_dir>`；change 清单由迭代页脚承载 | 建一棵 `<feat_dir>` 树、分支 `feature/<feat_dir>`，六步同值承接 | 是（例外条与派发标准同文案） |
| 改测试机 / 机器调整 | 仍为单 change 规则（name = change 名） | 不适用（非派发动作） | 是 |

判据三条：① `feat_dir` 与任一拟立 change 名不等；② 台账存在指向该树的 `承接:` 已派发行；③ 承载 change 数 ≥1。三条同时成立才走例外。

实例复核：本轮批次树 `workitem-object-model` ①四条 change 名均不等 ②台账四行承接指向该树 ③承载 4 条 → 走例外；`dispatch-verify --feat-dir workitem-object-model --item D-29 --item D-32 --item F-115 --item D-37 --require-worktree` 输出 `ok: true`（`entry` 如实记录执行位置）。