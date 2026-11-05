# change↔代码一致性核对报告：add-reclaim-reference-and-evidence

- **结论字段**：可复核 CRITICAL 数：**0**
- **档位（profile）**：delivery
- **核对时间**：2026-11-05（master 同步后；部署验证层终态复核 2026-11-05，见文末「部署验证层执行留痕」）
- **核对方式**：openspec 自带核对能力（`openspec-verify-change` 工作流，只读）；核对入参 = 前置门禁口径 change 列表（`skills/_shared/worktree_branch_changes.py` 于本步**重取**，不复用门禁时刻快照）
- **边界声明**：本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入

## 前置门禁与编排留痕（verify-standards §二/§三）

| 步骤 | 结局 | 留痕 |
|------|------|------|
| ops_gate（非 master + 有改动） | 执行，通过 | `worktree_ops_gate.py` allowed=true，分支 feature/add-reclaim-reference-and-evidence |
| change 完成度（branch_changes + completeness-only） | 执行，3 complete + 1 incomplete | A 15/15、B 10/10、原 change 14/14；C 10/13 |
| C 未完成任务人判 | 放行 | 5.1/5.2/5.3（全链契约 / 真集群 recycle / 四层取证）为**部署验证层任务**，本轮 qualify 步骤 7-9 完成后勾选——非 apply 未完成（用户已拍板，语义同 verify-standards §二「archive 阶段任务放行」） |
| 首次 branch_changes 判 undecidable | 记账（工具调用环境问题） | `subprocess.run(["openspec"...])` 在 Windows 解析到 bun 损坏 shim（`C:\Users\nixgn\.bun\bin\openspec.exe` MODULE_NOT_FOUND）→ status 表空 → 误判 undecidable；改传 `--openspec "D:\Program Files\nodejs\openspec.cmd"` 后三态成立。change 本身无恙 |
| docs_triad 门禁（B 新契约） | 执行，全 ok | 补课后 4 个 change requirements/proposals/test-plans 全 ok、cross_refs ok（`worktree_merge_check.docs_triad`）；语义对齐判定见各 change「计划→用例映射表」与本报告 Summary |
| 三方案补课 | 执行 | 原 change requirements 标识修正为 `R-<n>`（引擎判据 `R-\d+`）+ 新增 proposals/test-plans；A、B 各补全套三件（薄文档：R 项 → 决策 → needed 层链覆盖） |
| 本地镜像同步 | 执行 | `local_copy_sync.py` mirrored=4（改前）+ mirrored=2（合并后重建副本）；运行期副本 = 本轮改后契约（qualify SKILL v0.5.1 已随包） |
| 固化 | 执行 | `5a8a8ab`（102 文件：A/B/C 实施 + 三方案补课） |
| 同步主干 | 执行 | merge master（align-language-norm-mechanisms 收口并入）→ 5 处冲突全部**机械冲突**（两侧扩展正交：docs_triad ∪ per_check；版本 3.10 ∪ 4.0 → 4.1）→ `8e76cd5`；无业务语义冲突，未触发人工裁决 |
| 合并后完整性复核 | 执行，全绿 | `pytest skills/_shared/tests/` 191 passed（182 基线 + master 静态检查 9 用例）；`check_norms.py .` 0 errors；`check_skill_contracts.py` 0 命中 |

## Summary Scorecard（4 个 change）

| change | Completeness | Correctness | Coherence |
|--------|--------------|-------------|-----------|
| add-reclaim-reference-and-evidence | 14/14；Spec Coverage Not applicable（skip_specs） | Not applicable（纯规范变更，无 delta spec） | §3.2 判据正文唯一权威在位（13 处锚点命中）；§三/§四/§八 指针化不回声 |
| align-skill-norm-pointer | 15/15；Not applicable（skip_specs） | Not applicable（同上） | norms_resolver 在位（NormUnreachableError fail-closed）；守卫三检查入 check_norms（norm-discipline-header / restatement / pointer-health 均在输出契约）；AGENTS-skill §四 v2.11 + 根 AGENTS v4.10 注记互恰；191 测试含守卫与解析器用例全绿 |
| institute-iteration-doc-triad | 10/10；Not applicable（skip_specs） | Not applicable（同上） | AGENTS-docs §1.8「迭代三方案齐备与对齐」条款在位（无引擎字段名）；docs_triad 引擎实测 4 change 全 ok；FINGERPRINT_EXCLUDES 含 governance；qualify v0.5.1 / admit 同语义门禁条目在位 |
| align-recycle-entry-contract | 10/13（5.1-5.3 部署验证层任务，人判放行见上）；Not applicable（skip_specs） | Not applicable（同上） | verb_recycle §3.2 四步实现在位：七类闭集（kubectl 短名 deploy/sts/ds/rs/job + cronjob + pod）、排除目标 ns、digest=引用方映射、四态计数、rc 聚合、`--json` 兜底置位（真 bug 已修）；契约测试矩阵 5-a~5-g 在位（25 锚点）；deploy/README 四态口径 3 锚点；离线 18 PASS/0 FAIL 证据已入库（打红验证 12 FAIL 证断言有效） |

## CRITICAL

无。

## WARNING

无。

## SUGGESTION

1. **branch_changes 在 Windows 的 openspec 可执行解析健壮性**——`skills/_shared/worktree_branch_changes.py:126` 以裸名 `openspec` 调 subprocess，Windows CreateProcess 只补 `.exe`，PATH 上损坏的 bun shim 被误选 → status 表静默为空 → 三态误判 undecidable。建议引擎侧按 `shutil.which` 解析或对空表输出附「openspec 可执行解析失败」原因（本次以 `--openspec` 显式传参绕过，不影响本轮判定）。判定依据：`skills/_shared/worktree_branch_changes.py:126-133`。

## 判定依据明细（关键锚点）

| 检查 | 结论 | 依据 |
|------|------|------|
| 原 change §3.2 判据在位（合并后仍完整） | 符合 | `norms/AGENTS-deploy.md` §3.2：§3.2/引用快照/全停 13 处命中、digest 8 处命中；版本 4.1（合并产物 3.10 ∪ 4.0） |
| A 解析器 fail-closed | 符合 | `skills/_shared/norms_resolver.py`（NormUnreachableError 8 处命中）；`test_norms_resolver.py` 在 191 用例内 |
| A 守卫三检查 | 符合 | `check_norms.py` 输出含 skill-discipline-header / skill-restatement / skill-pointer-health 三规则；`check_norms.py .` 对仓库根 0 errors |
| A 宪法触点 | 符合 | `norms/AGENTS-skill.md` 尾「版本：2.11」+ references 指针/活读定位条款；根 `AGENTS.md` v4.10 注记 |
| B 规范条款 | 符合 | `norms/AGENTS-docs.md`「迭代三方案齐备与对齐」2 处命中（义务 + 机械判据，无引擎字段名） |
| B 引擎 docs_triad + 排除项 | 符合 | `skills/_shared/worktree_merge_check.py` docs_triad() 实测 4 change 全 ok；FINGERPRINT_EXCLUDES governance 1 处命中 |
| B skill 门禁 | 符合 | `skills/and-feature-qualify/SKILL.md` v0.5.1 [门禁] 区三方案校验条目（判据指针句 + 引擎 + AI 留痕） |
| C recycle 四步 | 符合 | `deploy/deploy.sh` verb_recycle：§3.2 之 1-4 分步注释与实现逐一对应；四态 6 锚点；hard_stop 全停路径在位 |
| C 契约测试 | 符合 | `deploy/tests/entry-contract.test.sh` 5-a~5-g 25 处锚点；`evidence-contract-offline.md`（18 PASS / 0 FAIL / 5 SKIP + 打红 12 FAIL） |
| C 入口契约文档 | 符合 | `deploy/README.md` 四态口径 3 锚点（v1.2） |
| C 快照类型闭集形态说明 | 符合 | 七类以 kubectl 短名形态写死（`deploy,sts,ds,rs,job` + `cronjob` + `pod`），与 proposals D2「类型闭集写死」一致——grep 大写全名不命中属形态差异，非缺失 |

## 部署验证层执行留痕（qualify §三 步骤 6-9 终态，2026-11-05）

> 一致性核对（f54747a）之后、部署验证层执行过程中暴露的三个实现缺陷与修复闭环；四层终态全绿，C change 5.1-5.3 据此勾选（13/13）。

| 步骤 | 结局 | 留痕 |
|------|------|------|
| 101 检出 | 执行 | worktree `~/.andops/worktrees/andops/add-reclaim-reference-and-evidence` ff 至分支头；旧一轮 fail 证据归档 `~/.andops/tmp/andops/stale-evidence-20261105/`（先归档后清理） |
| ensure-ready | 执行，rc=0 | `deploy.sh check` 就绪；观察：`--json` 在 `--env` 之后不生效（只认首个 verb 参数），RC=0 即就绪，JSON 缺失记观察不阻断 |
| e2e 首跑 | **fail（recycle 演练 rc=2 全停）→ 已修复** | 快照含死引用（`myagent/myagent-platform:7109dc3395c2` registry 404 MANIFEST_UNKNOWN，他项目删镜像未删 Pod 的陈旧引用）触发「判据无法建立全停」——§3.2「全停」语义保护的是采集失败，死引用（digest 域确定不共享、不可能再拉起）不应阻断判据。修复：`_recycle_image_digest` 新增 rc=8 档（404=死引用，不贡献保留集、不阻断判据；采集非零/其余失败仍全停），快照循环死引用 continue、候选循环死引用→「已不存在」态 |
| 第二缺陷（同轮暴露） | **已修复** | Completed Pod 入候选——已完成 Job 的 Pod 仍被算作候选，共享 runner 基建镜像会被误判 ns 专属候选而删除。修复：候选采集加 `--field-selector=status.phase=Running` |
| 第三缺陷（修复验证暴露） | **已修复** | 入口 `source machines/<机>.env` 无条件覆盖预设 REGISTRY，契约测试桩接管承诺失效（全走非本-registry 保守路径，5-i「零删除」断言打红逮住）。修复：source 前保存显式预设、source 后恢复（预设 > 机器面 > HOST 派生） |
| 第四缺陷（桩调试暴露） | **已修复** | curl 桩 digest 按 tag 派生致同 tag 异 repo 碰撞（5-h「DELETE 已发起」断言打红逮住）。修复：桩 digest 改按 `repo:tag` 派生 |
| 契约矩阵复跑 | 执行，全绿 | 离线矩阵 24 PASS / 0 FAIL / 5 SKIP（含新场景 5-h/5-i，二次打红留痕）；`evidence-contract-offline.md` 已更新（dac7259） |
| fingerprint 漂移修复 | **已修复** | B 任务给引擎 `FINGERPRINT_EXCLUDES` 加 governance 排除后入口 `fingerprint()` 未同步（「字节级对齐」注释成空头声明）——证据指纹与门禁寻址指纹永不相等。修复：入口直接调用引擎 `code_fingerprint()`（单一权威，结构性消除双实现漂移）（5e27a04）；修复前 94165d0 四层证据作废归档后重跑 |
| 四层终态重跑 | 执行，全 pass | 101 @ 5e27a04：unit/andops、unit/cli、systest/andops、e2e（recycle ×2 rc=0、runner 镜像零误删、死引用快照不再全停）全 pass；证据回传 `latest/`，指纹 87fd437f == 门禁 `code_fingerprint` |
| 静态检查证据 | 执行，rc=0 | `checks/shell-syntax.json`（rc=0，指纹 87fd437f） |
| 门禁 judge 预演 | allowed=True | per_layer 全 pass（4 份义务证据寻址成功）+ per_check pass + docs_triad 全 ok、reasons=[] |
| C change 收口 | 执行 | tasks 5.1-5.3 勾选（13/13）；`branch_changes` verdict=complete（4 change 全 complete）→ 7c1091f 已推送 |
