# Tasks

## 1. 能力登记与安全地板

- [x] 1.1 编写测试：新增 `skills/_shared/tests/test_session_ops_wiring.py` 的第一组断言——`inventory-contract.md` 能力表 dsh 行含「工具可用则 skill 可写」与 host-ui 回退、`reclaim-contract.md` 不再写「人经宿主 UI 归档」为唯一通道、`safety-redlines.md` 明确「经宿主工具删除合法 / 直删宿主文件禁止」；验证：`python -m pytest skills/_shared/tests/test_session_ops_wiring.py -q` 先失败（红）。
- [x] 1.2 改 `skills/_shared/references/inventory-contract.md`：能力表 dsh 的 `sessions` / `session_archive` 改为工具通道 + 回退，删除「删除仍为 N/A」的绝对句，补版本记录；验证：1.1 对应断言转绿，`python skills/_shared/tests/check_contracts.py` rc=0。
- [x] 1.3 改 `skills/_shared/references/reclaim-contract.md` 与 `skills/_shared/references/safety-redlines.md`：会话 owner 表述改为「admit / tidy 经工具归档，discard 经授权删除；人只在回退时执行」，安全地板区分「工具通道」与「直删文件」；验证：1.1 对应断言全部转绿。

## 2. A / B / C 生命周期契约

- [x] 2.1 扩展测试：断言 `lifecycle-object-contract.md` 的 session 行 `close_disposition` 含 delete（仅经授权）、`archive-session` executor 含 admit / tidy 与工具、B 表新增 `delete-session` 行且 9 列齐备（phase=discard、requires=archive-session、failure=失败即停）、§五 discard 动作集含 `delete-session`、§六.4 改为「经宿主工具通道 archive / delete」、DAG 含 `archive-session --> delete-session`；验证：`python -m pytest skills/_shared/tests/test_session_ops_wiring.py -q` 先红。
- [x] 2.2 改 `skills/_shared/references/lifecycle-object-contract.md`（A 表 session 行、B 表 `archive-session` executor 与新增 `delete-session`、DAG、§五、§六.4、变更记录）；验证：2.1 断言转绿，且 `python skills/_shared/tests/check_lifecycle_object_list.py` 与 `python -m pytest skills/_shared/tests/test_check_lifecycle_object_list.py -q` 均 rc=0。
- [x] 2.3 改文档投影 `docs/architecture/contracts/reclaim.md`（会话 owner 与四态账表述随契约）；验证：2.1 中「文档投影与契约一致」断言转绿，且该文件不再出现「handoff → 人归档」为唯一路径的句子。

## 3. admit：归档直驱后再删本地工作树

- [x] 3.1 扩展测试：断言 `skills/and-feature-admit/SKILL.md` 与 `references/integration-standards.md` 含——`archive_session` 直驱（带 `wait_cleanup_ms`）、归档后复核 `archivedSessionIds`、cleanup 四态如实入报告、工具拒绝记「宿主拒绝」与工具缺失记「通道不可用」、本地工作树删除前置仍是「会话已归档或不存在」、回退 host-ui 仍保留；验证：测试先红。
- [x] 3.2 改 `skills/and-feature-admit/SKILL.md` 与 `references/integration-standards.md` 满足 3.1；验证：3.1 断言转绿，且 `python skills/_shared/tests/check_skill_contracts.py` rc=0。

## 4. tidy：闲置会话批量归档（不删除）

- [x] 4.1 扩展测试：断言 `skills/and-env-tidy/SKILL.md` 与 `references/governance-standards.md` 含——闲置会话经 `archive_session` 批量归档、**不执行 delete**、当前会话与活跃会话保护不变、宿主拒绝 / 通道不可用两种保留原因；并断言 `skills/_shared/templates/governance-report.md` 的会话结果取值含「已归档（cleanup=…）」「保留（宿主拒绝）」「通道不可用」且不再出现 `N/A（dsh 不支持 会话删除）`；验证：测试先红。
- [x] 4.2 改 `skills/and-env-tidy/SKILL.md`、`references/governance-standards.md` 与 `skills/_shared/templates/governance-report.md` 满足 4.1；验证：4.1 断言转绿，且 `python -m pytest skills/_shared/tests/test_dev_notes_templates.py skills/_shared/tests/test_report_contract.py -q` rc=0。

## 5. discard：经授权删除已归档会话

- [x] 5.1 扩展测试：断言 `skills/and-feature-discard/references/discard-standards.md` 含——删除序列第 4 步用 `delete_session`（先 `dry_run:true` 预览、再显式 `dry_run:false`）、已归档前置、未归档先归档、会话删除不删工作树/分支且 `present:true` 如实记录、工具不可用回退人工并记原因；验证：测试先红。
- [x] 5.2 改 `skills/and-feature-discard/references/discard-standards.md` 满足 5.1；验证：5.1 断言转绿。

## 6. 镜像同步与集成回归

- [x] 6.1 运行 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills`，并跑 `python skills/_shared/tests/check_skill_copy_sync.py`；验证：rc=0 且镜像无漂移。
- [x] 6.2 全量守卫回归：依次跑 `check_contracts.py`、`check_lifecycle_object_list.py`、`check_skill_contracts.py`、`python -m pytest skills/_shared/tests -q`；验证：全部 rc=0，无新增失败。
- [x] 6.3 文档影响分析定稿（`norms/AGENTS-docs.md` §三）：确认本次仅 `docs/architecture/contracts/reclaim.md` 需随契约更新，其余文档映射不受影响；验证：把结论写入 tasks 勾选说明或本 change 的 design.md「Migration Plan」，且 `docs/` 下无残留旧表述（`rg "handoff|人经宿主 UI 归档" docs/` 无命中）。

## Workflow follow-up

- 准出：按 `and-feature-qualify` 在当前 worktree 固化、部署验证、分层测试并推送。
- 准入：按 `and-feature-admit` 合并、归档本 change、master 集成验证。
- 关闭台账：D-07 由该 change 交付后在 `dev-notes/backlog.md` 索引段记「已交付」；F-51 不随本 change 关闭。
