# systest 层测试证据 pin-host-baseline-and-gate-provision / andops

- 时间：2026-11-07T11:12:00+08:00
- 层：systest
- 被测单位：andops
- 分支：master
- 档位（profile）：delivery
- 代码指纹：`ec4212522625`
- 执行载体：shared-runner
- 标准版本：2.4

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 256 |
| 通过 | 256 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |

## 用例数变化

- 相对同一「层 × 被测单位」上一份证据：首轮（口径同 master 的 256 例）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests skills/and-article-validate/tests -q` | 通过 | 256 passed（共享引擎 + 守卫 + 文章校验器的整体可用性） |

## 附加检查（不计入测试计数，`norms/AGENTS-test.md` §4.4）

| 检查 | 结果 |
|------|------|
| `check_norms.py .` | errors=0 warnings=0 |
| `check_skill_contracts.py` | 0 处命中（四面 / 旧名 / 模态 / 章结构 / frontmatter 全 0） |
| `check_no_loose_defaults.py` | 0 处命中（扫 40 文件） |
| `check_skill_copy_sync.py` | 0 处不一致（`skills/` 与 `.opencode/skills/` 镜像同步） |
| `openspec validate pin-host-baseline-and-gate-provision --strict` | valid |

证据：`../raw/systest-andops.txt`、`../raw/systest-guards.txt`、`../raw/static-shell-syntax.txt`。

## 关键风险

- 静态守卫判定的是「不运行程序即可判定的属性」，按 `norms/AGENTS-test.md` §4.4 只作附加检查，不充当测试断言。
- 副本同步是运行期生效前提：`skills/` 与 `.opencode/skills/` 任一不一致会让运行期读到旧契约。
