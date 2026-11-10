# Tasks

## 0. 开工前置

- [x] 0.1 在本 worktree 先同步镜像并跑既有基线（`python skills/_shared/local_copy_sync.py` → `python -m pytest skills/_shared/tests -q` → `python -m pytest skills/_shared/tests -q -k worktree`），确认改动前全绿；验证：两侧退出 0，且镜像 `[4.4] 0 处不一致`

## 1. 引擎：集合与双向核对

- [x] 1.1 编写 `iteration_binding` 用例：carried ⊆ 清单（通过）；carried 有孤儿（fail-closed）；清单有未做（fail-closed）；无迭代声明（按档位记账）；验证 `python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q -k binding`
- [x] 1.2 实现 `iteration_binding`：由 `touched_iterations` + 页脚清单做双向核对，替换 `branch_binding`；验证 1.1 转绿，且原「基数违规」两例已删除或改写
- [x] 1.3 改 `resolve_iteration`：按 diff/工作树路径确定 `touched_iterations`，页脚只读 `批次` + `change 清单`（`**分支**` 读入忽略）；验证 `test_worktree_merge_check.py -q -k iteration` 全绿（含旧格式兼容例）
- [x] 1.4 改 `worktree_branch_changes.collect()`：输出 carried 与来源（diff / worktree / named），去掉基数语义；验证 `test_worktree_branch_changes.py` 全绿

## 2. 引擎：档位与文档义务

- [x] 2.1 编写档位用例：`delivery` 缺三件套 → 阻断；`smoke` 仅放宽证据强度、三件套仍阻断；`removal` 三件套与四关系 exempt、移除清单缺失仍阻断；验证 `pytest -q -k profile`
- [x] 2.2 实现 `--profile delivery|smoke|removal` 输入与对应判定分支（`docs_triad` 在 removal 返回 exempt）；验证 2.1 转绿
- [x] 2.3 改 `docs_triad` 按 `touched_iterations` 逐个判（不再是"按分支解析单一迭代"）；验证既有三件套用例迁移后全绿
- [x] 2.4 在 `judge()` 输出补三类 reason（孤儿 change / 声明了没做 / 清单缺失（旧格式））并补对应断言；验证 `pytest -q -k judge` 全绿

## 3. 规范与标准

- [x] 3.1 改 `norms/AGENTS-docs.md` §1.8：页脚 schema 改为 `**批次**` + `**change 清单**`，删除 `**分支**` 必填；补"存量旧格式兼容读取"一句；验证 `python skills/_shared/tests/check_norms.py .` errors 0
- [x] 3.2 改 `norms/AGENTS-openspec.md` §六：删「幂等键与绑定判定」的 1:1 表述，改写为"worktree/分支与 change 无绑定 + 双向核对 + 档位"；验证 `check_norms.py .` errors 0
- [x] 3.3 改 `and-feature-qualify/references/verify-standards.md`：三档位语义与检查顺序（含 `removal` 语义边界"仅用于删除场景"）；验证 `check_skill_contracts.py` 0 命中
- [x] 3.4 改 `and-feature-admit/references/integration-standards.md`（准入侧消费同一判定）与 `and-feature-discard/references/discard-standards.md`（removal 档判据与授权留痕）；验证 `check_skill_contracts.py` 0 命中

## 4. 本迭代声明与自举

- [x] 4.1 建 `dev-notes/feature/2026.11.10-add-dsh-target/` 三件套（requirements/design/test-plan），README 页脚按新 schema 声明本迭代承载的 change 清单（含 add-dsh-target、iteration-as-declared-unit，视实际携带增删）；验证 `worktree_merge_check.py --dir . --change add-dsh-target` 的 `docs_triad` 与 `iteration_binding` 均通过
- [x] 4.2 用新引擎重跑本 worktree 门禁（`--profile delivery`），确认 reasons 为空或仅剩完成度记账；验证命令输出 `status=ok`（或仅 `incomplete` 记账，无结构违规）

## 5. 集成验证

- [x] 5.1 跑全量单测：`python -m pytest skills/_shared/tests -q`，全绿且无 skipped 新增
- [x] 5.2 跑守卫套件：`check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 全部退出 0
- [x] 5.3 对拍两场景：① 单 change 分支（旧行为等价）；② 多 change 分支含未开工 change（新规则放行）；验证两次 `worktree_merge_check.py --json` 输出符合预期
