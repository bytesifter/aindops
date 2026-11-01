# Tasks

## 1. 测试先行：换锚判据的红灯用例（design D1 / D3 / D4）

- [x] 1.1 在 `skills/_shared/tests/test_worktree_merge_check.py` 新增用例「纯 `.md` 增量 + tasks 引用『实现』→ 档位 1」：临时 git 仓内提交 `norms/y.md`、`docs/x.md`、`openspec/changes/c1/.openspec.yaml`（变更台账）与 `dev-notes/test-reports/.../summary.json`（测试证据），`tasks.md` 任务行含引用他处原文的「实现」，断言 `tier == 1`、`tier_basis == "delta"`、`tier_trigger_files == []`、`per_layer` 为空且 `reasons == []`。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -k delta -q` 报 fail（红灯，判据未实现）
- [x] 1.2 在同一文件新增用例「增量含非 `.md` 产物 → 档位 2」：临时仓提交 `skills/_shared/x.py` 与 `norms/y.md`、台账 / 证据混合增量，断言 `tier == 2`、`tier_basis == "delta"`，且新增字段 `tier_trigger_files` **只**列出该 `.py`（台账 / 证据被排除，不参与档位判定；`reasons` 只装 G3 阻断原因，说明性信息不进阻断通道；design D5 可复核性）。验证：同上命令该用例 fail（红灯）
- [x] 1.3 在同一文件新增用例「增量不可得 → 回退关键词判据」：非 git 目录 + `tasks.md` 含「实现」，断言 `tier == 2`、`tier_basis == "task_keywords"`；再补一例不含「实现」的 `tasks.md` 断言 `tier == 1`、`tier_basis == "task_keywords"`。验证：同上命令该用例 fail（红灯）

## 2. 引擎换锚：判据由任务文本改为增量产物（design D1 / D3 / D4）

- [x] 2.1 在 `skills/_shared/worktree_merge_check.py` 新增增量清单函数（`git diff --name-only <base>...HEAD`，基准取 `git merge-base <base> HEAD`；`base` 默认 `master`，缺失时退 `origin/master`）与「增量扣除 `dev-notes/test-reports/`、`openspec/changes/` 后是否全为 `.md`」判定函数，扣完为空为档位 1；保留原 `has_code_tasks()` 作为回退判据（不删除、不改语义）。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -k delta -q` 中 1.1 / 1.2 用例转绿
- [x] 2.2 `judge()` 接入换锚判据：档位改由增量判定，增量不可得时回退 `has_code_tasks()`；输出新增 `tier_basis`（`delta` / `task_keywords`），其余字段不变。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿，且既有用例（`test_no_code_tasks_tier1_skips_g3`、`test_has_code_tasks_detects_checked_and_unchecked` 等）无改动即通过（1.3 用例同时转绿）
- [ ] 2.3 真实仓自证「不放过真代码」：在本分支（增量含多个 `.py`）运行 `python skills/_shared/worktree_merge_check.py --dir . --change anchor-tier-to-change-delta`，断言输出 `tier: 2`、`tier_basis: "delta"`，且 `reasons` / 复算清单列出 `.py` 触发文件。验证：命令输出与断言一致

## 3. 判据口径同步：skill 内部标准 + 编排 + 元数据

- [ ] 3.1 改写 `skills/and-feature-admit/references/integration-standards.md` §三 的档位判据表述：档位 1 = 增量全部为 `.md`，档位 2 = 增量含非 `.md` 文件；并显式记明两个消费者的分工——任务三类分类（关键词）服务 propose / apply 钩子，门禁档位只看增量事实（design D2）。验证：`Select-String -Path skills/and-feature-admit/references/integration-standards.md -Pattern '增量'` 命中且位于 §三；同文件 `-Pattern '任务是否含「实现」|任务描述含「实现」'` 零命中
- [ ] 3.2 同步 `skills/and-feature-admit/SKILL.md` 门禁义务行（第 49 行附近）档位口径为增量判据，并把 frontmatter `version` 次版本号 +0.1。验证：`Select-String -Path skills/and-feature-admit/SKILL.md -Pattern '档位'` 上下文与 3.1 口径一致；`check_skill_contracts.py` 对 `and-feature-admit` 零 finding
- [ ] 3.3 更新 `skills/and-feature-admit/references/integration-standards.md` 尾部元数据（「最后更新」改当日、「版本」2.4 → 2.5，其余字段不动）。验证：`python skills/_shared/tests/check_norms.py` 元数据项零 error、无重复行
- [ ] 3.4 静态检查全套（不计入测试断言，结论记报告）：`python skills/_shared/tests/check_norms.py`、`python skills/_shared/tests/check_skill_contracts.py`、`openspec validate anchor-tier-to-change-delta --strict`。验证：三项均无 error / valid=true

## Workflow follow-up

- 换锚生效后，若 `sweep-norm-topic-authority-residue` 的工作树仍在，用本分支脚本对其复算一次档位（`python <本分支>/skills/_shared/worktree_merge_check.py --dir <sweep 工作树> --change sweep-norm-topic-authority-residue`），期望档位 2 → 1 且 `tier_basis: delta`；据此决定该分支沿用路线 A 的测试计划还是撤回它。
