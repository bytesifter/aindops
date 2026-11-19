# Tasks

## 1. 新 skill

- [x] 1.1 建 `skills/and-iteration-draft/`：`SKILL.md`（frontmatter `name/version/description` + 执行入口 + 单行 mode 表 `draft` + 入参 / 安全红线 / 义务 / 停止 / 标准驱动 / 反触发 / 共享模块边界）
- [x] 1.2 `references/draft-standards.md`：输入解析（change 工件 + diff + 迭代页脚）、三件套逐节映射、不覆盖规则、人的唯一确认点（分层表态）
- [x] 1.3 命名与版本：`version 0.1.0`，`metadata.requires.bins: [python]`（若使用脚本则声明）

## 2. 文档与装配面

- [x] 2.1 `docs/reference/mode-matrix.md`：`and-iteration-draft | draft | 能力 | 定义 | 知识` +1 行
- [x] 2.2 `docs/reference/skill-map.md`：定义环行已存在，复核与目录一致（与 `author-skill-map` 对齐）
- [x] 2.3 `python skills/_shared/local_copy_sync.py`；`.dsh/.andops-manifest.json` skills +1（27 → 28，按依赖顺序在删占位桩之后执行）
- [x] 2.4 `check_skill_contracts.py` / `check_skill_residue.py` / `check_skill_copy_sync.py` / `check_docs.py` 全绿

## 3. 台账回写（master 侧）

- [x] 3.1 D-01 / D-02 / D-13 在 master 侧由 `and-workitem-ledger` 推进为 `已立项(add-iteration-draft)` + `承接:` 三名（独立提交 + 推送）；本轮「实施发现」的 F 项不在此列（走 qualify 报告「实施发现 + 去向」→ admit 收口汇总登记）

> 完成留痕（admit 20261119-211552）：D-01 / D-02 / D-13 于本轮立项即随 change 归档、按 ledger-contract.md §三 关闭复核记 已交付(add-iteration-draft)（任务原记「已立项」由同轮归档取代）。
