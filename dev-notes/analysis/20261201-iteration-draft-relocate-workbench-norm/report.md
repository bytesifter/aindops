# 迭代三件套起草报告：relocate-workbench-norm（2026.12.01）

## 入口指纹

- branch：`feature/relocate-workbench-norm`；worktree：`D:\code\andops\.agents\worktrees\relocate-workbench-norm`（与 `git rev-parse --show-toplevel` 一致）
- host：`dsh`（Web GUI 127.0.0.1:40768）
- session：`N/A（dsh 不支持当前会话自身 id 映射）`（判据 `base-definition.md` §七）

## 迭代标识（身份自证）

- `feat_dir`：`relocate-workbench-norm`
- 迭代目录：`dev-notes/feature/2026.12.01-relocate-workbench-norm/`
- 页脚：**批次** 2026.12.01 · **change 清单** `relocate-workbench-norm`，`rewrite-skill-invocation-article` · **内容面** `mixed`

## 输入解析

| 输入 | 解析结果 |
|---|---|
| 迭代页脚 | 本轮新建（起草前置动作）；批次 2026.12.01、清单 2 项、内容面 mixed |
| change 工件 | 两条齐备：`relocate-workbench-norm`（19/19）、`rewrite-skill-invocation-article`（12/12），CLI 状态均 `all_done` |
| diff 范围 | `git diff master...HEAD`：48 文件 / +404 −178；面分布 = `skills/` 12、`.dsh/` 12、`norms/` 10、`openspec/` 8、`cli/` 2、`docs/` 2、`AGENTS.md` 1、`articles/` 1 |
| 既有三件套 | `requirements.md` / `design.md` / `test-plan.md` 三份均缺失 → 可新建，无覆盖冲突 |

## 草案清单（已产出）

| 文件 | 来源映射 | 状态 |
|---|---|---|
| `README.md` | 身份锚（批次 / 两条 change / 内容面） | 新建 |
| `requirements.md` | 两 change 的 proposal What Changes + tasks 验证面 → R-1..R-6 | 新建 |
| `design.md` | 两 change 的 design Context / Decisions / Risks → D1..D8 + 关键取舍 | 新建 |
| `test-plan.md` | tasks 验证项 + diff 面 → 覆盖取舍 / 三层表态 / 通过标准 | 新建 |

## 冲突 / 建议增补

- 无既有文件，无覆盖冲突。

## 人的确认点（分层表态）

| 层 | 取值 | 理由要点 |
|---|---|---|
| unit | `needed` | 程序面 program；unit 为义务层，跑 `test --layer unit` 与六检查器 |
| systest | `needed` | 从严口径，与 `norm-gate-hygiene` 先例同档；零工作负载，证据经标准入口取证 |
| e2e | `needed` | 与 systest 同源从严；整项目一份 e2e 义务 |

- 确认记录：确认人 = 用户；时间 = 2026-12-01；结论 = 三层 `needed`。确认发生在起草之前（对话中口头确认），本 skill 按确认写入，未代选。
- 已写入 `test-plan.md` 的 `test-stances` 段（版本 0.1）。

## 未覆盖项与原因

- `lifecycle.json`：准出第 12 门要求，由准出阶段创建。
- `test-reports/`：证据由 `aind-feature-qualify` 产出；本 skill 不取证。
- 内容面审计正式结论：属准出阶段（`aind-norm-audit` / `aind-article-validate`）；本轮仅静态自查——`check_norms` errors=0、文章机械规则 0 错。
- 三层证据：本轮不开跑，准出阶段经标准入口执行。

**最后更新**：2026-12-01
**版本**：0.1
