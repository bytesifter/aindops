# 2026.11.18 retire-skill-type-doctrine

承载「撤回『类型/环属于 mode 不属于 skill』旧措辞」迭代的现场：本轮只改文档、规范禁则与 skill 抬头（含模板与测试夹具），不动任何行为、入口与引擎判定。

## 说明

- 迭代与 worktree / 分支不绑定：本迭代的 change 由下方清单声明，分支名只作执行场地。
- 证据寻址默认落本目录 `test-reports/`。
- 本轮内容面 `norm`（docs + norms + skill 文本）；验证以静态检查为主（`check_skill_contracts` / `check_docs` / `check_skill_copy_sync` / `check_norms`）+ 全仓 grep 零命中复核。

## 实施发现 / 待登记清单（feature 侧，交 master 单写者）

| 编号（拟） | 领域 | 一句话 | 证据 |
|---|---|---|---|
| 待登记 | 规范 | D-06 索引行的拒绝理由引用了本句「类型属于 mode 不属于 skill」，而该句在本轮已撤；拒绝「全量单 mode 化」的有效理由应改为成本侧（命令面 / 契约重复 / 跨进程交接），非分类学 | `dev-notes/backlog.md:36`；本 change `proposal.md` Why 段 |

**批次**：2026.11.18
**change 清单**：retire-skill-type-doctrine
**分支**：feature/retire-skill-type-doctrine
**内容面**：norm

**最后更新**：2026-11-18
**版本**：0.1
