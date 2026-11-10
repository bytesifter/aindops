# 测试计划 add-worktree-audit-skill

- 时间：2026-11-06
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/add-worktree-audit-skill
- 档位（profile）：delivery

## 决策摘要

本 change 新增 skill `and-worktree-audit`（项目工作现场只读价值盘点：对全部 worktree 含 master 执行入口与全部关联会话定档 A-D + E1-E4 对账），并扩展共享采集引擎。改动面 = **采集扩展**（`skills/_shared/worktree_inventory.py` 新增 `ahead_behind` / `commit_subjects` / `origin_counterpart` / `worktree_change_tasks` 四采集函数与可选键装配；`worktree_branch_changes.py` 抽出 `change_statuses_with_source` 带来源标记版本，`change_statuses` 降为其薄壳）+ **两个新判定模块**（`worktree_archive_reconcile.py` master 归档核销三态、`worktree_mirror_check.py` 滞后镜像四态，各带 CLI）+ **新 skill 面**（`skills/and-worktree-audit/` 的 SKILL.md 与 `references/audit-standards.md`、`.opencode/commands/and-worktree-audit.md`、`.opencode/skills/` 运行期镜像）。

三层义务全部激活：unit 直测采集扩展与两判定模块（fixture 复刻真实滞后副本校准集），并对 `cli` 回归锁；systest 做全量共享套件回归 + 守卫套件 + 镜像一致性；e2e 经标准入口对真实现场跑完整四层流水线（L0 采集 → L1 状态排除 → L2 核销与镜像 → L3 分级报告），判据 = 与 2026-11-06 手工盘点基准一致。

表态依据：本 change 直接修改共享采集引擎源码并新增判定模块，`unit` = needed；新增 skill 触碰装配面（命令文件 + 运行期镜像），以全量回归、四面守卫与副本一致作系统内回归，`systest` = needed；本 skill 是收敛 / 废弃等**破坏性动作的判定上游**（and-env-tidy / and-feature-discard 依其档位处置），档位误判会传导为误回收，且其核心价值主张「对真实现场做出与人手工盘点一致的判定」只有真实现场运行能证明（fixture 无法证明判定质量），`e2e` = needed——以真实现场**只读**试运行承载（与 add-host-govern-skill 的真机 e2e 同构；本 skill 无写动作路径，试运行破坏风险为零）。

覆盖映射（需求项 → 验证面；需求见 `../../requirements/add-worktree-audit-skill/README.md`，方案见 `../../proposals/add-worktree-audit-skill/README.md`）：

- R-1（skill 面）：systest 四面守卫（`check_skill_contracts.py` 零命中）+ `openspec validate --strict`；e2e 真实现场运行覆盖「skill 可加载、入口纪律生效」。
- R-2（采集扩展）：unit × andops `test_worktree_value_fields.py`（12 用例）+ 既有基线零回归。
- R-3（核销 / 镜像）：unit × andops `test_worktree_archive_reconcile.py`（10 用例）+ `test_worktree_mirror_check.py`（11 用例）；e2e 覆盖真实现场核销判定（`reconciled` 命中与零漏报红线）。
- R-4（口径抽层）：unit × andops 既有 `test_worktree_branch_changes.py` / `test_worktree_inventory.py` 零回归（薄壳行为不变）。
- R-5（报告口径）：e2e 报告四块结构 + master tip 指纹记因 + 判定与 2026-11-06 手工盘点基准一致。
- R-6（命令面 / 镜像）：systest `check_skill_copy_sync.py` 退出 0 + 副本 SHA256 全等；命令面存在性由 e2e 加载路径覆盖。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | 三个新测试文件全绿：`test_worktree_value_fields.py`（12 用例：四采集函数解析含空区间 `[]` 与失败 `None` 区分、装配可选键、detached 以 head sha 充当 ref、真实仓库冒烟含 origin 推送差距）、`test_worktree_archive_reconcile.py`（10 用例：三态 + 日期前缀剥除精确同名匹配 + 后缀撞名负例）、`test_worktree_mirror_check.py`（11 用例：四态 + rename 原路径跳过 + 存疑分支不判镜像）；`python -m pytest skills/_shared/tests -q` 全过、零失败零错误，基线 230（197 既有 + 33 新增），既有用例零回归（扩展字段为可选键，tidy / gate 既有消费不变） |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（`npm ci` → `npm run build` → `node --test`；本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | `pytest skills/_shared/tests` 全量（共享引擎 + 守卫）rc=0；`check_skill_contracts.py` / `check_norms.py .` / `check_skill_copy_sync.py` / `check_no_loose_defaults.py` / `check_verification_pipeline.py` 均 exit=0；`skills/` 与 `.opencode/skills/` 副本 SHA256 全等；`openspec validate --strict` 通过 |
| 端到端 × 项目 | needed | 经标准入口加载 `and-worktree-audit` 对本项目（master 入口 `D:/code/andops`）跑完整四层流水线，产出盘点报告落 `dev-notes/analysis/`：8 个 git worktree 全覆盖，来源记因（`project_id_source` / `session_source` / `changes_source`）如实呈现；判定与 2026-11-06 手工盘点基准一致——add-runner-go-image A（11/0 领先 + 4 change 全完成）、rebind-115-draft C（3 提交自述固化）、upgrade-buildkit 与 add-owner-gate 核销 `reconciled`（E4 候选）、rebind-andops-machine-115 E1（merged + clean）、stellar-meadow E2（detached）；零漏报红线：有真实工作的现场（本 change worktree 的 15 处 not-mirror、quiet-knight 的 61 处 not-mirror）[禁止] 判入 E 对账；报告四块结构齐备（一行结论 / 价值榜 / E 对账清单 / 待人工确认区）且含 master tip 指纹记因；e2e 证据落 `dev-notes/test-reports/*/latest/e2e/summary.json`，`code_fingerprint` 与当前树一致 |

## 覆盖取舍

- **存疑分支必须有反向断言**：核销 `undecidable`（多归档 / tasks.md 缺失或空 / 归档未全勾）与镜像 `undecidable`（status 失败 / hash-object 失败 / ls-tree 失败）逐一配用例，断言「存疑一律不静默作废、[禁止] 存疑下判 mirror（宁误报为真实工作，不漏报真实工作为镜像）」——这是本 change 的安全不变量：E4 误判会传导为回收动作，漏报的代价高于误报。
- **校准集复刻而非抽象**：核销 fixture 直接用真实滞后副本数字（upgrade-buildkit 0/23 对归档 23/23、add-owner-gate 12/13 对归档 13/13），保证测试与真实现场同构；镜像 fixture 以「master 前进、旧 worktree 写入与 master 相同内容」复刻滞后副本 dirty 面（陷阱 3 姊妹面：未提交不等于有价值）。
- **向后兼容靠既有用例锁定**：扩展字段全部为可选键，不新增「扩展字段必须存在」的破坏性断言；tidy / gate / classify 的既有行为用例零回归即是兼容证据。
- **e2e 与任务 4.2 真实现场试运行合一**：试运行报告（`dev-notes/analysis/`）是 e2e 的判定载体，不另行设计演练场景；qualify 阶段据此产出 e2e `summary.json`。计划与分析报告均不在指纹排除面（`FINGERPRINT_EXCLUDES` 仅含 `test-reports/` 与 `governance/`），故证据 [必须] 在本计划与试运行报告落盘**之后**采集。
- **静态检查不计入测试计数**：`check_norms.py`、`check_skill_contracts.py`、`check_skill_copy_sync.py`、`openspec validate` 属「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 记入 `report.md` 附加检查，不计入 `summary.json` 计数桶。

**最后更新**：2026-11-06 ｜ **版本**：1.1
