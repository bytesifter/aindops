# 单元测试报告 align-skill-naming

- 时间：2026-10-17 13:50:15
- 应用：andops
- 分支：feature/align-skill-naming
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：52
- 通过：51
- 失败：1
- 覆盖率：—（本仓无覆盖率采集）
- 结论：fail

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `pytest skills/_shared/tests/`（47 用例） | 46 pass / 1 fail | 见下行 |
| `test_check_norms.py::test_norms_consistency` | fail | 断言 `check_norms` errors==0，实际 28 |
| `check_skill_copy_sync.py`（副本同步） | pass | 0 处不一致 |
| `and-machine-manage/tests/floor.test.sh` | pass | pass=13 fail=0 |
| `and-machine-manage/tests/invariants.test.sh` | pass | pass=11 fail=0 |
| `and-machine-manage/tests/provision-dag.test.sh` | pass | PASS |
| `and-machine-manage/tests/image-name-align.test.sh` | pass | PASS |
| `bash -n`（29 个脚本） | pass | 语法校验，0 失败 |

## 关键风险

- **unit 层唯一失败为「既存」**：`test_check_norms` 断言 `check_norms` errors==0，而 master 的根 `AGENTS.md` 是 182B **指针桩**（缺 §一…§六 索引）→ `check_norms` 报 28 个"章节锚不存在"。修复在在飞分支 `feature/restore-agents-md-index`（182B 桩 → 10,616B 索引）。**非本分支引入**；本分支的改名不涉该断言对象。
- `and-machine-manage/tests/observe-readonly.test.sh` **未跑**：其文件头自身声明"前置：目标机可达（默认 101）"，本执行机无目标机。
