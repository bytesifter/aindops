# Tasks

## 1. 测试计划（前置承诺）

- [x] 1.1 产出 `dev-notes/test-plans/retire-gate-tier-residue/README.md`：改动面摘要 + ` ```test-stances ` 机器读表态段 + 分层映射与通过标准 + 覆盖取舍 + 最后更新 / 版本。三层的表态与理由：`unit` = `needed`（直接改门禁引擎）；`systest` = `needed`（`skills/_shared/tests` 全量回归 + `skills/` 与 `.opencode/skills/` 镜像一致性）；`e2e` = `not_needed`（不触碰入口装配、部署域与证据落点）。验证：`python -c "import sys; sys.path.insert(0,'skills/_shared'); import worktree_merge_check as m; print(m.extract_declared_stances(open('dev-notes/test-plans/retire-gate-tier-residue/README.md',encoding='utf-8').read()))"` 解析出三层表态且无错误。

## 2. 回潮守卫与残留清理（TDD 配对）

- [x] 2.1 编写测试：在 `skills/_shared/tests/test_worktree_merge_check.py` 新增 `test_tier_machinery_absent`，断言三件事——① 模块内不存在档位符号的定义（`TIER_EXCLUDES`、`TIER_BASIS_DELTA`、`TIER_BASIS_TASK_KEYWORDS`、`DOC_SUFFIXES`、`DEFAULT_BASE_REFS`、`_git`、`resolve_base`、`changed_files`、`delta_tier`、`same_path`、`normalize`）；② `judge` 输出不含 `tier` / `tier_basis` / `tier_trigger_files` 键；③ `--help` 文本不含 `--base`。断言落在**定义形态与对外契约**上，不做整份源码的子串匹配（避免误伤注释里「档位已退休」这类正当表述）。验证：新增用例先红。
- [x] 2.2 实现代码：按引用可达性删除 11 个符号——直接孤儿 `TIER_EXCLUDES` / `TIER_BASIS_DELTA` / `TIER_BASIS_TASK_KEYWORDS` / `_git` / `resolve_base` / `changed_files` / `delta_tier`，传递孤儿 `DOC_SUFFIXES` / `DEFAULT_BASE_REFS` / `same_path` / `normalize`；同时删 `main()` 的 `--base` 参数与对它的转发。验证：2.1 全绿，且 `python -c "import ast,sys; src=open('skills/_shared/worktree_merge_check.py',encoding='utf-8').read(); t=ast.parse(src); names={n.name for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,))}; print(sorted(names))"` 中不再出现被删函数名。
- [x] 2.3 实现代码：以 `rekey` 侧为基准**整段重写** `judge` 的 docstring，只保留「计划表态 → G3」与 `change_dir` / `expected_fingerprint` / `feature` 三段参数说明。验证：`judge.__doc__` 不含 `档位` / `tier_basis` / `has_code_tasks` / `base`（用 `python -c "import sys; sys.path.insert(0,'skills/_shared'); import worktree_merge_check as m; d=m.judge.__doc__; print([k for k in ('档位','tier_basis','has_code_tasks','base') if k in d])"` 输出空列表）。

## 3. 回归与镜像

- [x] 3.1 全量回归：`python -m pytest skills/_shared/tests -q`。验证：全部用例通过、零失败、零错误，且用例总数不少于改动前（新增 1 例）。
- [x] 3.2 同步镜像：`python skills/_shared/local_copy_sync.py`，再跑 `python skills/_shared/tests/check_skill_copy_sync.py`。验证：后者 exit=0，且 `skills/_shared/worktree_merge_check.py` 与 `.opencode/skills/_shared/worktree_merge_check.py` 逐字节相同（SHA256 相等）。

## 4. 文档口径与取代声明

- [x] 4.1 更新 `docs/technical/skill-system/governance-loop.md`：把门禁契约行的「档位分治 + G3 门禁口径」改为计划表态口径（计划表态 + G3；无计划即阻断），并按该文件既有体例更新末尾「最后更新」。验证：该文件内 `Select-String '档位'` 不再命中门禁档位义（仅可能命中 `profile` 义），且 `python skills/_shared/tests/check_norms.py . --format text` exit=0。
- [x] 4.2 在 `openspec/changes/rekey-test-evidence-and-retire-tier/proposal.md` 补取代声明：「本变更取代 `archive/2026-11-01-anchor-tier-to-change-delta` 的档位判据（该判据自本变更起前向失效，归档不回改）」。不改归档目录内任何文件。验证：该句存在于 proposal，「非目标／What Changes」段落的既有语义未被改动（`git diff` 只增加该行）。

## 5. 生成物与守卫套件

- [x] 5.1 在**主工作树**（`D:/code/andops`，非 linked worktree）执行 `and update`。验证：报告「0 处变更」；若报变更，逐项确认是 `.opencode/commands/and-feature-admit.md` 的 `description` 与 `skills/and-feature-admit/SKILL.md` 对齐后的再生结果，然后再跑一次确认收敛为 0。
- [x] 5.2 守卫套件回归：`python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/tests/check_verification_pipeline.py`、`openspec validate retire-gate-tier-residue`。验证：三条均 exit=0。

## Workflow follow-up

- 本 change 的 apply **前置条件是 `feature/add-host-clean-skill` 已合入 master**——残留是合并的产物，合并前被删的符号仍在生效。
- 合并落地、证据刷新与归档由上层状态驱动（见 `norms/AGENTS-openspec.md` §二），不在本文件承载。
