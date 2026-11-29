# Tasks

文档影响：本 change 是引擎内部取根次序修正，`norms/` 与 `skills/_shared/references/` 均无承载该次序的条文（实测检索 `parents[2]` / 「模块位置」 / 「指纹口径」零命中），故豁免文档任务；改动不改变`fingerprint_scheme` 的语义（排除面集合不变）。

## 1. 取根原语（测试先行）

- [ ] 1.1 编写 `skills/_shared/tests/test_repo_root.py`：三态用例（git 仓解析到 toplevel / 无 git 时按 marker 父链 / 两者皆无返回 `None`）+ 分发位置用例（`<tmp>/.dsh/skills/_shared/` 下的文件解析到 `<tmp>`）；git 不可用时 `pytest.skip("git 不可用")` 并记因；验证：`python -m pytest skills/_shared/tests/test_repo_root.py -q` 此刻为红（被测模块尚未存在）
- [ ] 1.2 实现 `skills/_shared/repo_root.py`：`resolve(anchor)` 次序 = `git rev-parse --show-toplevel` → 沿父链找含 `norms/agents-defaults.yaml` 的目录 → `None`，模块 docstring 记判据来源（F-173）与「[禁止] 再用 `parents[2]` 推根」；验证：`python -m pytest skills/_shared/tests/test_repo_root.py -q` 全通过，且 `python -c "import sys; sys.path.insert(0,'skills/_shared'); import repo_root; print(repo_root.resolve('.'))"` 输出仓根

## 2. 指纹取根修正（测试先行）

- [ ] 2.1 编写分发面回归用例（并入 `skills/_shared/tests/test_worktree_merge_check.py`）：临时目录 `git init` → 写 `norms/agents-defaults.yaml`（`fingerprint.excludes` 用与仓内不同的值）→ `shutil.copytree(skills/_shared, <tmp>/.dsh/skills/_shared)` → importlib 加载副本 → 断言 `FINGERPRINT_EXCLUDES` 等于临时声明清单、`fingerprint_scheme()` 等于源面加载结果；验证：该用例此刻为红（副本仍按 `parents[2]` 取根、得兜底清单）
- [ ] 2.2 实现修正 `skills/_shared/worktree_merge_check.py`：新增 `_defaults_root()`（委托 `repo_root.resolve(Path(__file__))`，失败回 `_MODULE_ROOT`），`FINGERPRINT_EXCLUDES` 改用 `_defaults_root()` 取根；`_resolve_repo_root(anchor)` 改薄委托 `repo_root.resolve`（保留签名）；`_MODULE_ROOT` 注释降级为「仅最后兜底」；验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全通过（含 2.1 新用例）
- [ ] 2.3 口径基线复核：不得改动排除面集合本身（含声明里重复的 `tasks.md`，[禁止] 去重），`fingerprint_scheme()` 仍为 `aeba16f6acd1`；验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q -k parity` 通过，且 `python -c "import sys; sys.path.insert(0,'skills/_shared'); import worktree_merge_check as w; print(w.fingerprint_scheme())"` 输出 `aeba16f6acd1`

## 3. 声明面取根修正（测试先行）

- [ ] 3.1 编写分发面用例（并入 `skills/_shared/tests/test_declaration_root.py`）：临时仓声明 `hosts.dirs: [.foo, .bar]` + `marker: custom.yaml`，复制 `_shared` 到 `<tmp>/.dsh/skills/_shared/` 并加载副本 → 断言 `HOST_DIRS == ('.foo', '.bar')`（取到声明值而非内置兜底）、且 stderr 无「未读到 norms/agents-defaults.yaml」告警；验证：该用例此刻为红
- [ ] 3.2 实现修正 `skills/_shared/declaration_root.py`：`_repo_root()` 改委托 `repo_root.resolve(Path(__file__))`，解析失败回 `parents[2]`（保持既有行为、不抛错）；如实读不到声明文件才保留既有告警；验证：`python -m pytest skills/_shared/tests/test_declaration_root.py -q` 全通过

## 4. 镜像同步与对拍

- [ ] 4.1 跑 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/`（新原语与两处修正必须同时进副本）；验证：`python skills/_shared/tests/check_skill_copy_sync.py .` rc=0
- [ ] 4.2 两面实跑对拍（本 change 的核心验收）：分别从 `skills/_shared/` 与 `.dsh/skills/_shared/` 加载 `worktree_merge_check`，打印 `fingerprint_scheme()`；验证：两处输出相等且为 `aeba16f6acd1`，结论写入本迭代 `test-reports/consistency-report.md`
- [ ] 4.3 六检查器全绿；验证：`check_norms.py` / `check_norm_map.py` / `check_core_snapshot.py` / `check_docs.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 均 rc=0

## Workflow follow-up

- 归档阶段由 `and-feature-admit` 关闭台账 F-173。
- F-174（`fingerprint.excludes` 去重）另行派发；去重会改变 `fingerprint_scheme()`，届时 [必须] 同步更新本 change 记下的基线 `aeba16f6acd1`。
