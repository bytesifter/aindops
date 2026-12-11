---
name: aind-iteration-draft
version: 0.2.2
description: "迭代三件套起草（能力 · 只读输出草案）：从 change 工件（proposal / design / tasks）+ 本轮 diff + 迭代页脚派生 requirements / design / test-plan 草案（按 _shared 模板三段契约），分层表态留空待人确认；不覆盖已有文件、不代人选表态、不生成测试证据。当用户要求为本迭代起稿或补齐三件套时使用。反触发：准出 / 准入（走 aind-feature-qualify / aind-feature-admit）、需求采集（走 aind-requirement-harvest）、台账登记（走 aind-workitem-register）、项目审计（走 aind-project-audit）。"
metadata:
  requires:
    bins: [python]
---

# aind-iteration-draft 迭代三件套起草（能力 · 只读输出草案）

本 skill 是**迭代三件套起草**的唯一入口：把 change 工件与 diff 翻译成三件套草案，人只确认分层表态。它不覆盖、不取证、不评分。

**执行入口 vs 操作对象**：执行入口 = **当前项目**（能解析出唯一迭代目录）；操作对象 = 该迭代目录、本轮 change 工件、`master...HEAD` diff。
**标准权威源**：`references/draft-standards.md`（skill 内部唯一权威）。

## 执行入口

**当前项目**；迭代目录 = `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`（页脚声明制）。解析不唯一 → 停，不猜。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `draft` | 能力 | 知识 | observe→assess→prepare | — | — | report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `迭代` | 可选 | 自动解析 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `change` | 可选 | 迭代页脚 `**change 清单**` | 路径 | 不适用（无引擎消费面） | 取声明默认 |

- `迭代`：迭代目录（可解析时自动）
- `change`：本轮承载的 change 名


## 安全红线（永久 · 不随档位放宽）

- **只读源码与 diff**；[禁止] 改写代码 / skills / norms / change 工件。
- **不覆盖**：三件套已存在时只出「建议增补 / 冲突」报告，[禁止] 静默重写。
- **不代人选表态**：`test-stances` 的 `needed` / `not_needed` 与理由 [禁止] 预填，只列「需要人确认的三行」。
- **不生成证据**：不跑测试、不写 `test-reports/`；证据由 `aind-feature-qualify` 产出。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`。

## 需要做的事（义务）

- **[义务] 解析输入**：迭代页脚（批次 / change 清单 / 内容面 / 分支）+ change 的 proposal / design / tasks + `git diff master...HEAD`。
- **[义务] 派生三件套草案**：按 `skills/_shared/templates/dev-notes/` 的 requirements / design / test-plan 三段契约；R 编号全迭代唯一，测试计划以同一 R 编号互引（判据 `./norms/flow/AGENTS-test-flow.md` §1.1）。
- **[义务] 冲突报告**：已有文件与派生草案不一致处逐条列出（建议增补 / 冲突）；报告落点与命名 [必须] 运行时引用 `references/draft-standards.md` §五（本条款不复述路径）。
- **[义务] 人的唯一确认点**：分层表态（unit / systest / e2e）——只给槽位与建议理由，等人口确认后才写入。
- **[义务] 报告留痕**：草案来源（change / diff 范围）与未覆盖项。

## 停止（目标塌）

迭代目录不可解析 / change 工件不可读 / 三件套已存在且人未确认覆盖 → 停、报告，不猜。

## 标准驱动

- 输入解析、三件套映射、不覆盖规则、人的确认点、报告落点 [必须] 运行时引用 `references/draft-standards.md`。
- 三件套结构权威 = `skills/_shared/templates/dev-notes/`（模板即结构，本 skill 不复述）。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 反触发

- 准出 / 准入 → `aind-feature-qualify` / `aind-feature-admit`。
- 需求采集 → `aind-requirement-harvest`；台账登记 / 定级 → `aind-workitem-*`。
- 审计 → `aind-project-audit` / `aind-project-audit` / `aind-project-audit` / `aind-project-audit`。

## 与共享模块的协作边界

- 模板与结构检查器（`dev_notes_layout.py`）是唯一结构权威；本 skill 只产出草案，不判门禁。
- 判断（分层取舍建议）归人；本 skill 只给「验证成本 x 风险」的建议文本，不代选。
