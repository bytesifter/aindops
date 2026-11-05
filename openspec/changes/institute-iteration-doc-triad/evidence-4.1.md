# institute-iteration-doc-triad 任务 4.1 证据（收口套件全量跑）

- 日期：2026-11-05
- 命令：`python -m pytest skills/_shared/tests -q` → **182 passed**（含 worktree_merge_check 的 docs_triad 新用例 6 个 + FINGERPRINT_EXCLUDES governance 用例 + check_norms 三检查 + norms_resolver 测试 + 验证流水线一致性 + skill 契约守卫）
- `python skills/_shared/tests/check_norms.py . --format json` → **errors: 0, warnings: 0**（含 3.1/3.2 门禁条目的复述守卫通过）
- 存量只读门禁留档：`evidence-2.3/`（3 个在途 change 三方案全 missing 被拦，fail-closed 向前生效）
- 端到端两态演练留档：`evidence-4.2/`（缺 test-plans 被拦 → 补齐放行）
- 引擎接入说明：`docs_triad` 判定内聚于 `worktree_merge_check.py judge()`，qualify / admit 双门复用同一结果（design D5 风险项「双门重复劳动」的消解）

## 本 change 触及文件 SHA256 指纹

| 文件 | SHA256（前 16 位） |
|------|--------------------|
| `norms/AGENTS-docs.md` | `2ac639a786e4251a` |
| `skills/_shared/worktree_merge_check.py` | `eb723578ebd8ad61` |
| `skills/_shared/tests/test_worktree_merge_check.py` | `0dc54b39b26c8e74` |
| `skills/and-feature-qualify/SKILL.md` | `d8d0d2b234419d48` |
| `skills/and-feature-admit/SKILL.md` | `87acff0d90a3b2a7` |
| `openspec/config.yaml` | `5c722cf78834842d` |
