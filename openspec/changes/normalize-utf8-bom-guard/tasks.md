# Tasks

## 1. 检查器

- [x] 1.1 新增 `skills/_shared/tests/check_bom_free.py`：白名单受管面（`norms/` `skills/` `cli/` `deploy/` `docs/` `articles/` `scripts/`）+ 后缀白名单 + 字节级判定（前 3 字节 `EF BB BF` 即 error，`rc=1`）；docstring 记「新增受管目录须同轮加白名单」约束；验证：`python skills/_shared/tests/check_bom_free.py .` 在当前树实跑，红项恰为分发面 2 件（`check_declaration_keys.py`、`test_worktree_value_fields.py`），多出任何一件即停下报告而非扩大清洗面
- [x] 1.2 新增夹具用例：临时目录写入带 `b"\xef\xbb\xbf"` 前缀的文件 → 断言守卫报红且 rc=1；写入同内容无前缀 → 断言绿且 rc=0；验证：`python -m pytest skills/_shared/tests/test_check_bom_free.py -q` 全通过

## 2. 清洗与镜像同步

- [x] 2.1 清洗分发面 2 件首字节（读入 → 去首个 `\ufeff` → UTF-8 无 BOM 写回，内容不变）；验证：`check_bom_free.py .` rc=0，且 `git diff --stat` 对这两件显示内容无实质差异（仅首字节）
- [x] 2.2 刷新 `.dsh/skills/` 镜像并复核；验证：`python skills/_shared/local_copy_sync.py` 成功，`python skills/_shared/tests/check_skill_copy_sync.py .` rc=0，且 `.dsh/skills/_shared/tests/` 两件首 3 字节不再是 `EF BB BF`

## 3. 接进准出门禁

- [x] 3.1 `skills/and-feature-qualify/references/verify-standards.md` §三 前置门禁表末尾增第 14 行（命令 + 「红即停」+ 判据指针指向新检查器）；验证：该表行数由 13 增至 14，`python skills/_shared/tests/check_skill_contracts.py` rc=0
- [x] 3.2 按门禁表内的命令实跑一次确认可执行；验证：`python skills/_shared/tests/check_bom_free.py <仓库根>` 返回 rc=0 并把输出记入本迭代 README 的「实施记录」节（`consistency-report.md` 属准出阶段产物，实施期不改）
- [x] 3.3 改 `skills/` 后同步副本；验证：`local_copy_sync.py` 成功且 `check_skill_copy_sync.py` rc=0

## 4. 集成复核

- [x] 4.1 六检查器 + 新守卫全绿；验证：`check_norms.py` / `check_norm_map.py` / `check_core_snapshot.py` / `check_skill_contracts.py` / `check_docs.py` / `check_skill_copy_sync.py` / `check_bom_free.py` 七个命令均 rc=0
- [x] 4.2 冻结面未被改动（红线复核）；验证：`git status --porcelain -- openspec/changes/archive dev-notes` 为空，且归档工件 24 件与证据面 19 件的 BOM 计数仍为原值（写入 `test-reports/consistency-report.md`）

## Workflow follow-up

- 归档阶段由 `and-feature-admit` 关闭台账 F-97。
- 另登记一行：消费端 BOM 宽容策略不一致（`ledger.py` 拒读 vs `worktree_classify.py:514` 容错），涉 `ledger.py` 多处 `read_text` 口径裁决，不在本 change 范围。
