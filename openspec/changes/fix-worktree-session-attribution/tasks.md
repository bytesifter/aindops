# Tasks

## 1. 宿主投影事实读取（`skills/_shared/dsh_sessions.py`）

- [ ] 1.1 `read_projections` 兼读 `workingDirectory` 与双 schema worktree 关联（`rows.forgeWorktree.val.created` 优先，缺失回退 `rows.worktree.val.created[-1]`），返回 `working_directory` / `worktree_path` / `worktree_branch` / `worktree_owned` / `last_activity`；先补夹具用例（新旧 schema、字段缺失、双 schema 冲突取新）；验证：`python -m pytest skills/_shared/tests/test_dsh_sessions.py -q -k "projection"` 通过。
- [ ] 1.2 `scan` 的会话行新增 `host_worktree` / `working_directory` / `worktree_branch` / `attribution_source`（`host-worktree` / `dir-map` / `cwd`），`directory` 改按「宿主工作树 → 会话目录映射 → cwd」取值，`working_directory` 保留真实 cwd；验证：`python -m pytest skills/_shared/tests/test_dsh_sessions.py -q` 通过，且既有 `test_scan_attribution_*` 断言不变。
- [ ] 1.3 `scan` 增出「投影有、会话目录无」的记录（`session_dir_present=false`），只用于幽灵面、不并入 `sessions[]`；验证：新增用例断言投影记录被返出且 `sessions` 计数不变，`python -m pytest skills/_shared/tests/test_dsh_sessions.py -q -k "projection_only"` 通过。
- [ ] 1.4 缺失 / 冲突 / 旧 schema / 投影不可读的记因：`attribution_source`、`reasons["projection"]`（`cache-miss` / `unreadable:<n>`）、`reasons["worktree"]` 可区分，[禁止] 静默吞成空值；验证：`python -m pytest skills/_shared/tests/test_dsh_sessions.py -q -k "reason or fallback"` 通过。

## 2. 归属判定与关联（`skills/_shared/worktree_inventory.py`）

- [ ] 2.1 `_normalize_session` 透传 `host_worktree` / `working_directory` / `worktree_branch` / `attribution_source`（存在才透传，OpenCode 形状不变）；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q -k "dsh or normalize"` 通过。
- [ ] 2.2 归属判定改 `norm_key` 精确 + 目录边界包含 + 最长前缀，先 master 后 worktree；`category` 扩为 `master` / `attached` / `orphan` / `ghost`，新增 `worktree_registered`；补子目录 / 大小写 / 内嵌 worktree / `andops2` 相邻前缀四组夹具；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q -k "attribution or category"` 通过。
- [ ] 2.3 `worktree_to_session` 按归属工作树聚合（宿主 worktree、子目录会话均能命中），`session_count` 含子会话；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q -k "worktree_to_session"` 通过。
- [ ] 2.4 `orphans.sessions` 只收 `orphan`、排除 `ghost`；`correlations` 收缩后语义不变；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q -k "orphan"` 通过。

## 3. 幽灵会话面与契约（`worktree_inventory.py` + `inventory-contract.md`）

- [ ] 3.1 构造 `ghost_sessions`：只收 top-level、宿主工作树属本项目 worktree 命名空间且 `on_disk=false` 或 `registered_in_git=false`（含投影有目录无的记录）；行含 design D4 字段与 `ghost_kind`；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q -k "ghost"` 通过。
- [ ] 3.2 增 `ghost_sessions_source` 三态（`observed` / `partial:<reason>` / `unobserved:<reason>`，含 `projection-cache-missing` / `projection-unreadable:<n>`）；未观测 `ghost_sessions: null`，空集 `[]`；验证：新增「空集 vs 未观测 vs partial」三用例，`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q -k "ghost_source or unobserved"` 通过。
- [ ] 3.3 `FILTER_TYPES` 增第 15 类 `ghost_sessions`（锚 `id`，活跃锚 `time_idle`），`FACE_SOURCE_KEYS` 增 `ghost_sessions_source`；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py skills/_shared/tests/test_inventory_scope_contract.py -q` 通过。
- [ ] 3.4 同步 `skills/_shared/references/inventory-contract.md`：`sessions[]` 新字段 / `category` 四值 / `ghost_sessions` 面与 `ghost_kind` / `ghost_sessions_source` / 对象闭集补既有 `target_worktrees` 行并升 15 类 / DSH 投影字段；版本记录与 `**最后更新**` 同轮更新；验证：`python skills/_shared/tests/check_contracts.py` rc=0，且 `python -c "import pathlib; t=pathlib.Path('skills/_shared/references/inventory-contract.md').read_text(encoding='utf-8'); sec=t.split('### 对象类型闭集')[1].split('### ')[0]; rows=[l.split('|')[1].strip().replace(chr(96),'') for l in sec.splitlines() if l.startswith('| ') and 'type' not in l and '---' not in l]; assert len(rows)==15 and 'ghost_sessions' in rows and 'target_worktrees' in rows, rows"` 通过。

## 4. 报告稳定小节与规范同步

- [ ] 4.1 `skills/_shared/templates/governance-report.md` 新增 `## 幽灵会话（工作树已不在磁盘）`：位置在 `## 已归档会话（可删候选）` 后、`## 目标机游离工作树（detached / 非工作树目录）` 前；含表格、空集 [必须] 落行、「候选 ≠ 授权」填写规则、版本记录；验证：`python -m pytest skills/_shared/tests/test_governance_report_template.py -q` 通过（4.2 完成后）。
- [ ] 4.2 `test_governance_report_template.py` 把新小节加入 `NEW_SECTIONS` 与填写规则断言（字段 `ghost_sessions`），并断言既有三小节顺序 / 列语义未动；验证：`python -m pytest skills/_shared/tests/test_governance_report_template.py -q` 通过。
- [ ] 4.3 `norms/flow/governance-standards.md` §五 增幽灵会话候选义务（归档仅当 `session_dir_present=true`；否则记 `blocked-host` 交 discard；本 skill 不实删）、§六 契约小节清单加入新小节并同轮补齐既有 `## 目标机游离工作树（detached / 非工作树目录）` 缺行（F-85 残项）；验证：`python skills/_shared/tests/check_norms.py` rc=0，且 `Select-String -Path norms/flow/governance-standards.md -Pattern "幽灵会话|目标机游离工作树"` 命中 §五 / §六。
- [ ] 4.4 `skills/aind-env-tidy/SKILL.md` 会话回收义务段补幽灵会话消费点（入报告稳定小节、归档失败记因、交 discard），只写编排不改判据；验证：`python -m pytest skills/_shared/tests/test_session_ops_wiring.py -q` 通过，`python skills/_shared/tests/check_skill_contracts.py` rc=0。

## 5. 回收前置收紧（`aind-feature-admit`）

- [ ] 5.1 `skills/aind-feature-admit/references/integration-standards.md` §五「会话前置」改写为 design D5：删除前 `data_plane.attribution=ok` + DSH 宿主 `ghost_sessions_source=observed` + 归属会话已归档或确无活跃会话（`worktree_to_session` 无行且 `ghost_sessions` 无该工作树行）；降级 fail-closed 保留 + `blocked-host`；保留 `archive_session` / `wait_cleanup_ms` / `archivedSessionIds` / `cleanup` 既有措辞；验证：`python -m pytest skills/_shared/tests/test_closeout_standards.py skills/_shared/tests/test_session_ops_wiring.py -q` 通过。
- [ ] 5.2 在 `test_session_ops_wiring.py` 增文本断言：前置句含「`attribution` 为 `ok`」与「[禁止] 以无目录 / 无映射自证不存在」；验证：`python -m pytest skills/_shared/tests/test_session_ops_wiring.py -q -k "admit"` 通过。

## 6. 镜像与集成回归

- [ ] 6.1 同步 `.dsh/skills/` 镜像（`python skills/_shared/local_copy_sync.py`）；验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0，且 `.dsh/skills/_shared/worktree_inventory.py` / `dsh_sessions.py` 与源逐字节一致。
- [ ] 6.2 跑相关全量测试：`python -m pytest skills/_shared/tests/test_worktree_inventory.py skills/_shared/tests/test_dsh_sessions.py skills/_shared/tests/test_governance_report_template.py skills/_shared/tests/test_session_ops_wiring.py skills/_shared/tests/test_inventory_scope_contract.py -q`；验证：0 failed。
- [ ] 6.3 跑契约 / 规范守卫：`python skills/_shared/tests/check_contracts.py && python skills/_shared/tests/check_norms.py && python skills/_shared/tests/check_skill_copy_sync.py && python skills/_shared/tests/check_host_boundary_rows.py`；验证：全 rc=0。
- [ ] 6.4 只读实跑验收：在 master worktree 跑 `python skills/_shared/worktree_inventory.py --project dsh --master-dir D:/code/andops --only ghost_sessions,git_worktrees --json`；验证：输出含 `ghost_sessions_source`（`observed` 或 `partial:*`，不得缺键），`ghost_sessions` 为数组或 null（空集与未观测可区分）；抽查 1 条 `host_worktree` 与宿主投影 ground truth（`~/.dsh/storages/session_projcache/sessions/*.json` 的 worktree 路径）一致。

## Workflow follow-up

- 合并后下一轮 `aind-env-tidy` 按新稳定小节落报告；幽灵会话删除交 `aind-feature-discard` 授权，本 change 不执行实删。
- 与 `fix-target-face-probe-path` 的合入顺序：后者先（同文件 F-187 面），本 change 后；合并后由 `aind-feature-admit` 在准入报告记本 change 的回收前置演练结论。
