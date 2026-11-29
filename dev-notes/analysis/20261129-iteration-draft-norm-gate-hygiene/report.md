# 迭代三件套起草报告：norm-gate-hygiene（2026.11.29）

## 入口指纹

- branch：`feature/norm-gate-hygiene`；worktree：`D:\code\andops\.agents\worktrees\norm-gate-hygiene`（与 `git rev-parse --show-toplevel` 一致）
- host：`dsh`（Web GUI 127.0.0.1:19458）
- session：`N/A（dsh 不支持 当前会话自身 id 映射——宿主 119 条会话、多条 dir=D:\code\andops，无法唯一指认）`（判据 `base-definition.md` §七）

## 迭代标识（身份自证）

- `feat_dir`：`norm-gate-hygiene`
- 迭代目录：`dev-notes/feature/2026.11.29-norm-gate-hygiene/`（其 `README.md` 页脚声明 **批次** 2026.11.29 + **change 清单** 四项 + **内容面** mixed）

## 输入解析

| 输入 | 解析结果 |
|---|---|
| 迭代页脚 | 批次 `2026.11.29`；change 清单 = `audit-migration-logic-in-norms`，`align-fingerprint-scheme-replica-root`，`normalize-skill-version-anchor`，`add-eol-policy`；内容面 `mixed` |
| change 工件 | 四条 change 的 proposal / design / tasks 均齐（CLI 状态 `all_done`，跟踪任务 10 / 9 / 10 / 16 = 45 全完成） |
| diff 范围 | `git diff master...HEAD`：89 文件、+1385 / -84；面分布 = `skills/` 33、`.dsh/` 33、`openspec/` 16、`norms/` 3、`dev-notes/` 2、`.gitattributes` 1、`AGENTS.md` 1 |
| 既有三件套 | `requirements.md` / `design.md` / `test-plan.md` 三份均**缺失** → 可新建，无覆盖冲突 |

## 草案清单（已产出）

| 文件 | 来源映射 | 状态 |
|---|---|---|
| `dev-notes/feature/2026.11.29-norm-gate-hygiene/requirements.md` | 四条 change 的 What Changes + tasks 分组；R-1..R-7（全迭代唯一编号，按 change 归组） | 已产出草案 |
| `dev-notes/feature/2026.11.29-norm-gate-hygiene/design.md` | 四条 change 的 Context / Decisions / Risks 收敛为 D1..D6 + 关键取舍 | 已产出草案 |
| `dev-notes/feature/2026.11.29-norm-gate-hygiene/test-plan.md` | tasks 验证项 + diff 面（覆盖取舍与通过标准）；分层表态**待人确认后写入** | **未产出**（等表态确认） |

- R 编号 ↔ change 归属：R-1 = `add-eol-policy`；R-2 / R-3 = `normalize-skill-version-anchor`；R-4 / R-5 = `align-fingerprint-scheme-replica-root`；R-6 / R-7 = `audit-migration-logic-in-norms`。
- 优先级依据取自台账总分与档位（F-108 64 / F-26 61 / F-173 59 / F-123 54，均 P1），不新造等级。

## 冲突 / 建议增补

- 三件套三份均缺失：无「建议增补 / 冲突」条目；按不覆盖规则全部新建。
- 一处**口径提示**（不属冲突）：`design.md` D3 声明「版本形态措辞张力承接 F-112」——若后续 F-112 裁决为 `x.y`，本迭代的 R-2 / R-3 取值与断言需按其结论回调（回调面已收敛在 `_VERSION_RE` 一处）。

## 分层表态确认记录（人的唯一确认点）

- 确认人：用户（DSH 会话内答复）
- 确认时间：2026-11-29（会话内确认）
- 确认结果：`unit = needed`、`systest = needed`、`e2e = needed`（三层均取 needed；其中 systest / e2e 与起草建议相反，按人的选择写入）
- 已写入 `test-plan.md` 的 `test-stances` 段；systest / e2e 的理由文本按「人判 + 依据 + 确认人 + 时间」口径记录

> **后果提示（已留痕，不代改判）**：本项目零工作负载（deploy/ 空镜像清单、无应用入口），systest / e2e 取 `needed` 意味着准出时刻 [必须] 在目标测试环境产出该两层证据（单位 = `andops` / `cli`，e2e 整项目一份）。若届时无目标机或不出证，该两层判 `missing` 并阻断准出。

| 层 | 建议 stance | 建议理由文本 | 证据锚 |
|---|---|---|---|
| unit | `needed` | `deploy/project.yaml` `test_units` 声明 `andops` / `cli` 两单位，unit 为义务层；本轮改引擎取根与检查器断言，须过契约套件与单测 | `deploy/project.yaml:27`（`test_units`）；本迭代已落 186 + 56 用例 |
| systest | `not_needed` | 本项目零工作负载（`openspec/config.yaml` context：deploy/ 空镜像清单、无应用入口），本轮改动无运行时对象可验 | `openspec/config.yaml` context「接口清单」段 |
| e2e | `not_needed` | 同上；本轮不触碰入口动词与部署链路，无端到端链路对象 | 同上 + 本轮 diff 面零 `deploy/` 改动 |

## 未覆盖项与原因

1. **测试证据未产出**：本 skill 不跑测试、不写 `test-reports/`；证据由 `and-feature-qualify` 产出（当前迭代 `test-reports/` 只有 `consistency-report.md` 草案期证据）。
2. **`test-plan.md` 未产出**：分层表态未确认，按标准 §四留待确认后写入（本轮唯一人工门）。
3. **`**分支**` 行**：三件套按模板保留 `- 分支：feature/norm-gate-hygiene`（模板字段）；迭代身份以页脚声明为准（`AGENTS-docs.md` §1.8 声明制）。
4. **F-112 承接项**：版本格式分派措辞不在本迭代范围（见「冲突 / 建议增补」口径提示）。
5. **diff 面未逐文件叙述**：89 文件的改动性质已按面归类（见输入解析），逐文件清单见各 change 的 `tasks.md` 与提交记录（6 笔：`51ec56e3` / `2d236fdf` / `bb1d6f1f` / `6666c97b` / `49072818` / `f7c0a8fe`）。

## 报告落点说明

按 `references/draft-standards.md` §五：唯一落点 `dev-notes/analysis/<YYYYMMDD>-iteration-draft-<feat_dir>/report.md`，本报告即该路径产物；同日多迭代因含 `feat_dir` 天然互异。

**最后更新**：2026-11-29
**版本**：0.1
