# Tasks

## 1. append 即渲染（设计 D1）

- [x] 1.1 编写测试：`test_workitem_ledger.py` 增「append 后投影与事件一致（无需手工渲染）」「渲染失败 → 事件行回退且不提交」用例；验证：先跑出失败断言（TDD 红）
- [x] 1.2 实现：`commit_event` 在 `git add` 前调 `render_to_files`，findings 非空走同一回退路径；`ledger.py` 增 `render` 子命令；验证：1.1 用例转绿
- [x] 1.3 文档更新：`ledger-standards.md` §九 落库序列改为「append 即渲染（同一事务）」，`dev-notes/issues.md` 头部口径同步；验证：`check_contracts.py` 绿

## 2. payload 必填键断言（设计 D2）

- [x] 2.1 编写测试：`register` 缺 `编号` / 缺 `领域` → 拒；`update` 空 payload → 拒；合规事件通过；验证：先跑出失败断言
- [x] 2.2 实现：`validate_event` 按 type 校 payload 必填键（F 册 9 / D 册 8；`编号` 恒需；变更类至少一列）；验证：2.1 用例转绿
- [x] 2.3 集成验证：扫最近一月的 append 事件确认无缺键历史事件（不回溯修复，只确认新断言不会误红存量）；验证：扫描输出可复核

## 3. 表行插入模板 + 断表断言（设计 D3）

- [x] 3.1 编写测试：表体插入空行 → `check_issue_ledger` 红；正常表体 → 绿；验证：先跑出失败断言
- [x] 3.2 实现：`check_issue_ledger.py` 与 `check_demand_backlog.py` 增「表体行间无空行」断言；验证：3.1 用例转绿
- [x] 3.3 实现：register / close / dispatch / admit 四 skill 写入义务段固化为三句（不带前导尾随空行、不以标题锚插表行、插入后复核）；验证：`check_skill_contracts.py` 绿
- [x] 3.4 集成验证：实扫 `dev-notes/issues.md` 与 `backlog.md`，确认当前无断表（如有则先现场修复再上线断言）；验证：两本台账均绿

## 4. 复核入口双可达（设计 D4）

- [x] 4.1 编写测试：master 侧 `--require-worktree` 绿；目标树内跑（分支 = `feature/<feat_dir>` 且树已注册）绿；游离树 / 分支不符 → 红；验证：先跑出失败断言
- [x] 4.2 实现：`verify_dispatch_targets` 用 `_master_root` 解析主树并按位置分支校验（三侧路径见 design D4）；验证：4.1 用例转绿
- [x] 4.3 文档更新：`and-workitem-dispatch` SKILL 第 6 步改为「任一侧均可复核」；验证：`check_skill_contracts.py` 绿

## 5. 回归与集成

- [x] 5.1 全量跑 `test_workitem_ledger.py`、`test_check_issue_ledger.py`、`test_check_demand_backlog.py` 与 `check_contracts.py` / `check_norms.py`；验证：全部 rc=0
- [x] 5.2 以一次真实 append（用临时事件）验证「事件 + 投影 + 提交」三面一致后回滚该临时事件；验证：`git status` 回到操作前

## Workflow follow-up

- 归档前满足项目评审要求（由上层治理能力从 `openspec list` 的 `complete` 状态驱动）。
- 合并后由 master 侧复核一次真实登记动作的「append 即渲染」效果。
