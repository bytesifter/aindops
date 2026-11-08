# 单元测试报告：deploy-target-local-git-supply

- 时间：2026-10-08
- 分支：`feature/deploy-target-local-git-supply`
- 执行入口：当前会话 worktree（非 master）
- 档位（profile）：delivery
- 运行位置：本地（零依赖）

## 结果

- 用例数：42
- 通过：42
- 失败：0
- 覆盖率：未采集（本仓 `skills/_shared/tests/` 为规范 / 机制 / 契约单测，未配置覆盖率工具）
- 关键风险：无

## 明细

- `python -m pytest skills/_shared/tests -q` → `42 passed`
- 契约自检（同属本地单测面）：
  - `check_norms.py .` → errors=0 warnings=0
  - `check_skill_copy_sync.py` → 0 处不一致
  - `check_no_action_verbs.py` → 0 处命中
  - `check_declaration_keys.py` → 0 处缺失
  - `check_no_loose_defaults.py` → 0 处命中（扫 25 文件）

## change 完整性前置门禁（留痕）

- `worktree_merge_check.py --dir . --change deploy-target-local-git-supply --completeness-only` → `{total: 20, done: 20, incomplete: 0}` → 全部完成，**放行**（无未完成任务交人判）。
