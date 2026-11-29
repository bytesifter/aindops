# Design

## Context

- **无声明面**：`.gitattributes` 从未存在。行尾去向由本地 `core.autocrlf=true` 决定（Windows 检出 CRLF、入库 LF）；Linux / macOS 默认 `false`，同一文件在那边检出就是 LF，提交也是 LF——今天两边一致纯属巧合（索引全 LF）。
- **索引现状**（2026-11-29 实测）：`git ls-files --eol` 全 `i/lf`、工作区 `w/crlf`、`attr/` 空；`i/crlf` 命中 0。台账 F-26 的 12 件假脏本轮未复现（当时那批索引内 CRLF 文件已被重写）。
- **本轮实测的现场样本**：派发报告提交时 git 告警 `warning: LF will be replaced by CRLF the next time Git touches it`——说明同一份文件在索引与工作区可以持不同行尾，而仓库无法表态。
- **分发边界**：`.gitattributes` 不进 `and init` / `and update` 的分发面（分发面是 `norms/` / `skills/` / `cli/`），本 change 只约束本仓。
- **PowerShell 脚本面**：仓内 `.ps1` 均为 LF，无 CRLF 依赖；`deploy.sh` / `.sh` 为 bash，LF 是硬要求。

## Goals / Non-Goals

**Goals:**

- 仓库自带行尾策略：文本 LF 入库、LF 检出，不随开发机 git 配置漂移。
- 策略可验证：`git ls-files --eol` 与 `git check-attr` 能直接读出结论，不靠约定俗成。
- 归一不动内容：`git diff --ignore-cr-at-eol` 为空即「只差行尾」。

**Non-Goals:**

- 不写新检查器、不接准出门禁表：`.gitattributes` 由 git 自身强制，不是「交付即终态」的空转工具；再叠一层 `git ls-files --eol` 扫描属可选加固（若将来要接，归准出门禁接线类 change，不在本条）。
- 不下发到下游项目（分发面携带策略是另一决策，需 `cli/` 侧改动）。
- 不改历史提交的行尾（无 `filter-branch` / 无重写式 rebase）。
- 不动 `.gitignore`、不动 `.env` 类排除规则。

## Decisions

### D1 `* text=auto eol=lf`，而不是 `* text=auto`（留 `core.autocrlf` 决定检出）

- 理由：本仓是跨平台协作（Windows 开发机 + 目标机 Linux + 下游 clone）。只写 `text=auto` 时，检出形态仍由各自 `core.autocrlf` 决定——正是当前问题的成因。`eol=lf` 让**检出也强制 LF**，两端一致。
- 代价：Windows 上编辑器若强制 CRLF 保存，会立刻显示为「已修改」——这正是想要的反馈（策略面生效）。
- 备选：`eol=crlf`。否决——目标机 Linux 与分发面是 bash 脚本为主，LF 是硬要求。

### D2 二进制后缀显式 `binary`

- 理由：`*.png` / `*.zip` / `*.gz` / `*.pdf` 等若被 `text=auto` 误判为文本，归一或 diff 会损坏内容。
- 名单只收仓内真实存在或明确会引入的二进制形态；不预置一堆用不到的后缀。
- 备选：不写二进制规则，靠 `text=auto` 的启发式判定。否决——启发式对大二进制不可靠，且失败是**内容损坏**级。

### D3 一轮 `--renormalize`，不重写历史

- 理由：索引已全 LF，归一预期零差异；跑一遍是为了让「属性面生效后的索引」与属性一致，并把任何潜在 `i/crlf` 一次性归零。
- 若归一后出现差异，处置：逐条 `git diff --ignore-cr-at-eol` 判纯行尾；出现内容差异即停下报告（说明有文件被误判为文本）。
- 备选：不跑归一，只加属性。否决——属性只影响**未来**的 add；现有索引若有 `i/crlf` 会继续被检出成 CRLF，问题留一半。

### D4 验收用 git 自带的读面，不自建脚本

- 口径：`git ls-files --eol`（索引 / 工作区 / 属性三列）+ `git check-attr`（属性生效性）+ `git status --porcelain`（不引入脏面）。
- 理由：能直接读出结论的机制不需要再造一个只读副本；再造就是「同一判据两份实现」。

## Risks / Trade-offs

- **Windows 侧全树要件被改写**：`eol=lf` 会让下一次检出把所有文本文件写为 LF ~ 处置：本 change 提交后先在本树与主树各跑一次 `git status` 与 `git diff --ignore-cr-at-eol`，确认「工作区形态变化但内容不变」；不干净即停下报告，不带着脏面继续。
- **`--renormalize` 触发大面积重算**：可能让 `git diff` 显示大量行尾差异 → 处置：判据固定为 `git diff --ignore-cr-at-eol --stat` 为空；不为空则说明有内容级差异，停下。
- **与 `.dsh/` 副本面叠加**：副本由 `local_copy_sync.py` 克隆生成，归一后面同步刷新与否由后续 change 决定；本 change 只保证属性面覆盖 `.dsh/`（`*` 通配包含它）。
- **策略在旧 clone 上不生效**：旧 clone 需要重新检出才会采纳 `eol=lf` → 处置：任务里记录「已存在 clone 需 `git rm --cached -r . && git reset --hard` 或重新 clone」，作为迁移说明落迭代 `consistency-report.md`，不改任何人的工作区。

## Open Questions

（无）
