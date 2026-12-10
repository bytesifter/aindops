# Proposal

## Why

内容面审计路由的取值闭集只到 `code` / `article` / `norm` / `design` / `mixed` 五项，而体系内已有 `aind-implementation-audit`（实现 vs 设计）与 `aind-upstream-audit`（change 上游引用）两个审计能力，却没有任何一条把它们接进路由（`norms/core/closeout-orchestration.md` §三 路由表 + 快照 `skills/_shared/references/closeout-orchestration.md`）。结果是「实现面跑偏」「change 上游断链」两类改动在收口时无语义审计编排，只能靠人偶然想起（先例 F-42 记录了准出侧把 design 面判 N/A 并误用先例）。且台账登记时未记录这是「有意排除」还是「漏接」——连「不需要」这个判断本身都没有留痕。

## What Changes

- `norms/core/closeout-orchestration.md` §三 内容面路由表：**把 `implementation` 与 `upstream` 两个内容面纳入取值闭集**，各绑定一个审计 skill（F-14 的拟立去向即 `complete-content-face-routing`，语义为补全而非新建面）。
- 同一节增**「裁决留痕」义务**：任一内容面若**不纳入**路由，[必须] 在该节写明排除理由与复议触发点——把「有意排除」变成可复核的判据，而不是沉默的缺项。
- `**内容面**` 取值闭集同步到判据侧：`norms/core/AGENTS-docs.md` §1.8（迭代页脚取值闭集）与 `skills/_shared/references/gate-rubric.md` 中「不适用（无 audit 面）」口径对齐，避免两处闭集分叉。
- 快照由 `skills/_shared/sync_core_snapshot.py` 重新生成（[禁止] 手改快照，`AGENTS.md` §二 契约面规定）。

## Capabilities

（无——纯规范与编排文本修订，不改变系统可观测行为；按项目惯例 `skip_specs: true`，依据 `AGENTS.md` §六.9「openspec 不设 specs」）

## Impact

- **规范源**：`norms/core/closeout-orchestration.md` §三（闭集 + 裁决留痕义务）。
- **契约快照**：`skills/_shared/references/closeout-orchestration.md`（重生成，禁手改）。
- **判据侧同步**：`norms/core/AGENTS-docs.md` §1.8 内容面取值闭集；`skills/_shared/references/gate-rubric.md` 的「无 audit 面」口径。
- **消费方**：`skills/aind-feature-qualify/SKILL.md`、`skills/aind-feature-admit/SKILL.md`（二者只指 `closeout-orchestration.md` §三，指针不变则无改动，需核对无硬编码闭集）。

## 触碰路径

```
norms/core/closeout-orchestration.md
norms/core/AGENTS-docs.md
skills/_shared/references/closeout-orchestration.md
skills/_shared/references/gate-rubric.md
skills/_shared/sync_core_snapshot.py
skills/aind-feature-qualify/SKILL.md
skills/aind-feature-admit/SKILL.md
```
