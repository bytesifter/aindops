# 迭代三件套起草报告：add-skill-invocation-discipline（2026.11.30）

## 入口指纹

- branch：`feature/add-skill-invocation-discipline`；worktree：`D:\code\andops\.agents\worktrees\add-skill-invocation-discipline`（与 `git rev-parse --show-toplevel` 一致）
- host：`dsh`（Web GUI 127.0.0.1:40768）
- session：`N/A（dsh 不支持当前会话自身 id 映射）`（判据 `base-definition.md` §七）

## 迭代标识（身份自证）

- `feat_dir`：`add-skill-invocation-discipline`
- 迭代目录：`dev-notes/feature/2026.11.30-add-skill-invocation-discipline/`
- 页脚：**批次** 2026.11.30 · **change 清单** `add-skill-invocation-discipline` · **内容面** `mixed`

## 输入解析

| 输入 | 解析结果 |
|---|---|
| 迭代页脚 | 本轮新建（起草前置动作）；批次 2026.11.30、清单 1 项、内容面 mixed |
| change 工件 | proposal / design / tasks 齐；CLI 状态 `all_done`，跟踪任务 14 / 14 完成 |
| diff 范围 | `git diff master...HEAD`：7 文件 / +303 −4；面分布 = `openspec/` 4、`articles/` 2、`norms/` 1 |
| 既有三件套 | `requirements.md` / `design.md` / `test-plan.md` 三份均**缺失** → 可新建，无覆盖冲突 |

## 草案清单（已产出）

| 文件 | 来源映射 | 状态 |
|---|---|---|
| `README.md` | 身份锚（批次 / change 清单 / 内容面） | 新建 |
| `requirements.md` | proposal What Changes + tasks 验证面 → R-1..R-4 | 新建 |
| `design.md` | change design Context / Decisions / Risks → D1..D6 + 关键取舍 | 新建 |
| `test-plan.md` | tasks 验证项 + diff 面 → 覆盖取舍 / 三槽位 / 通过标准 | 新建 |

## 冲突 / 建议增补

- 无既有文件，无覆盖冲突。

## 待确认的三行（人的唯一确认点）

| 层 | 确认取值 | 理由要点 |
|---|---|---|
| unit | `not_needed` | 零代码、零引擎改动，无单元测试面 |
| systest | `not_needed` | 本仓零工作负载，无部署载体，该层无被测单位 |
| e2e | `not_needed` | 同上，本轮不改部署入口与运行链路 |

- 确认记录：确认人 = 用户；时间 = 2026-12-01；结论 = 三层全 `not_needed`。
- 已写入 `test-plan.md` 的 `test-stances` 段（版本 0.2）。

## 未覆盖项与原因

- `lifecycle.json`：准出第 12 门要求，非本 skill 产物。
- `test-reports/`：证据由 `and-feature-qualify` 产出；本 skill 不取证。
- 内容面审计正式结论：属准出阶段（`and-norm-audit` / `and-article-validate`）；本轮仅静态自查——文章机械规则 0 错、`check_norms.py` rc=0、`check_docs.py` rc=0。
- 分层表态：已按人确认写入（见上节），不属未覆盖项。

**最后更新**：2026-12-01
**版本**：0.2
