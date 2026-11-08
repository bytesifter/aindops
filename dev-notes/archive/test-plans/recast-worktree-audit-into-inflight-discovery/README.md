# 测试计划 recast-worktree-audit-into-inflight-discovery

- 时间：2026-11-07
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：master（2026-11-07 用户裁决——master worktree 直接实施，不迁 feature worktree；无 feature 分支，证据直落 master）
- 档位（profile）：delivery

## 决策摘要

本 change 将 `and-worktree-audit` 从「处置分类学」重构为「在途发现器」（audit-standards 0.3 → 0.4）。改动面 = **引擎新键**（`skills/_shared/worktree_inventory.py` 新增载体感知活跃字段 `last_activity` 三挂点（per-site = max(会话 `time_updated`, committerdate) / per-branch = committerdate / per-change = change 目录 master 最后提交时间，登记未提交记 `registered-uncommitted`）+ `stale_days` + B 形态分支侧 tasks 读取 `branch_tasks`（`ls-tree` 判存缺 + `git show` 读取 + 勾选解析 `parse_tasks_md`）；`references/inventory-contract.md` 契约同步）+ **标准换代**（`skills/and-worktree-audit/references/audit-standards.md`：在途 = 未完成 × 活跃（14 天政策线）、看板行键 site → change（载体三分入榜）、值得/可以双轴 2×2、L2.5 证据预消化四分类、报告四块 → 三块）+ **编排插入**（SKILL.md 四层 → 五层流水线，插 L2.5 步、口径指针同步）+ **装配面**（`.opencode/skills/` 运行期镜像）。

三层义务全部激活：unit 直测引擎新键（三挂点 fixture + B 形态三态 + 失败存疑反向断言），并对既有基线与 `cli` 回归锁；systest 做全量共享套件回归 + 守卫套件 + 镜像一致性；e2e 经标准入口对真实现场跑完整五层流水线（L0 采集 → L1 状态排除 → L2 核销与镜像 → L2.5 证据预消化 → L3 在途看板），判据 = 看板读数与人工对账一致 + L2.5 收敛（待人工确认区仅剩真未知或空）。

表态依据：本 change 直接修改共享采集引擎源码（新采集路径 + 新可选键），`unit` = needed；新判据与新键触碰装配面（SKILL.md + 运行期镜像），以全量回归、守卫套件与副本一致作系统内回归，`systest` = needed；本 skill 是收敛 / 废弃等**破坏性动作的判定上游**（and-env-tidy / and-feature-discard 依其判定处置），在途误判 / 活跃误判死会传导为误废弃，且其核心价值主张「看板直接回答『什么还在途』且读数与人工对账一致」只有真实现场运行能证明（fixture 无法证明判定质量），`e2e` = needed——以真实现场**只读**试运行承载（本 skill 无写动作路径，试运行破坏风险为零）。

覆盖映射（交付面 → 验证面；方案见 `openspec/changes/recast-worktree-audit-into-inflight-discovery/`，规格层不适用——本仓不设 specs）：

- D-1（引擎活跃新键）：unit × andops `test_worktree_activity_fields.py`（`_epoch_seconds` 毫秒/秒归一、`stale_days_of` 取整 / 未来按 0 / None 存疑、`ref_committerdate` 三失败态、`site_last_activity` max/并列/双缺、`master_change_activity` 三态含 `registered-uncommitted` 新生 stale 0、装配三挂点、registry 目录缺失存疑不外呼、真实仓库冒烟）+ 既有基线零回归。
- D-2（引擎 B 形态进度键）：unit × andops 同文件 `parse_tasks_md`（x/X + 任意间距算 done、畸形与编号行不计）+ `branch_change_tasks` 三态（有副本解析 / 分支缺文件 / 读取失败存疑，[禁止] 臆断为「无任务」）+ 装配 `branch_tasks` 挂 change 行。
- D-3（契约同步）：systest `check_norms.py .` 零 error（引用健康）+ e2e 消费端按契约字段取数（活跃列直接读 `last_activity` / `stale_days`，不现场另算）。
- D-4（标准换代 0.4）：systest `check_norms.py` / `check_skill_contracts.py` 零 error（模态标记 / 章结构 / 指针健康）；e2e 报告按三块结构产出且头条语义单一句法。
- D-5（编排插入 L2.5）：systest `check_skill_contracts.py` 零命中（编排层只持指针不写死判据）；e2e 真实现场流水线走满五层（L2.5 步实际执行）。
- D-6（镜像）：systest `check_skill_copy_sync.py` 退出 0 + 副本一致；加载路径由 e2e 覆盖。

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
| 单元 × andops | needed | 新测试文件全绿：`test_worktree_activity_fields.py`（10 用例：活跃三挂点解析与装配、`registered-uncommitted` 新生 stale_days=0、None 存疑反向断言、B 形态三态、勾选解析口径、真实仓库冒烟）；`python -m pytest skills/_shared/tests -q` 全过、零失败零错误，基线 230（既有）+ 10 新增 = 240，既有用例零回归（新键全部为可选键，tidy / gate 既有消费不变）；`cli` 侧既有单元套件回归（`npm ci` → `npm run build` → `node --test`；本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | `pytest skills/_shared/tests` 全量 rc=0；`check_skill_contracts.py` / `check_norms.py .` / `check_skill_copy_sync.py` / `check_no_loose_defaults.py` / `check_verification_pipeline.py` 均 exit=0；`skills/` 与 `.opencode/skills/` 副本一致；`openspec validate --strict` 通过 |
| 端到端 × 项目 | needed | 经标准入口加载 `and-worktree-audit` 对本项目（master 入口 `D:/code/andops`）跑完整五层流水线，产出报告落 `dev-notes/analysis/`。**载体三分现形**：[A] 既有 feature worktree + 本 change 自身（master 直接实施：登记与实施同在 master 站点，核对站点行的在途表达）；[B] 无自然实例以单元 fixture 兜底；[C] 快瞬态——当轮恰有天然标本则顺带核对、没有则不阻塞（机械覆盖归 1.1 单元 fixture，`pin-host-baseline-and-gate-provision` 即历史实例：起草时未提交、实施前已归档）。**看板判据**：读数与人工对账一致，每行字段有证据指针，进度来源标注齐备，「零在途」头条语义核对通过。**L2.5 收敛**（任务 5.3）：预消化后待人工确认区仅剩真未知或空，残影 / 过期副本类均附定谳证据——fixture 为正式轮 quiet-knight 61 处不等 / add-host-clean-skill 卡死合并，两 worktree 若已先被 tidy 收走则以已提交的正式轮报告 `dev-notes/analysis/20261106-worktree-audit-full-run.md` 录证回放。报告三块结构齐备且含 master tip 指纹记因；e2e 证据落 `dev-notes/test-reports/<change>/latest/e2e/summary.json`，`code_fingerprint` 与当前树一致 |

## 覆盖取舍

- **None 按存疑必须有反向断言**：`ref_committerdate` / `site_last_activity` / `master_change_activity` / `branch_change_tasks` 的失败态逐一配用例，断言「None = 不可得，[禁止] 臆断为 0 / 无任务 / 非活跃」——这是本 change 的安全不变量：活跃不可得判死会传导为误废弃，漏报的代价高于误报（base-definition 价值序）。
- **时间注入而非真实时钟**：`stale_days` 判定经 `_now()` 注入固定时刻，用例不依赖真实时间、不 sleep；未来时间戳（时钟偏斜）按 0 有专项断言。
- **C 形态快瞬态的机械覆盖**：`registered-uncommitted` 新生语义（stale_days = 0 恒活跃）锁定在单元 fixture——天然标本不可依赖（pin-host 一生即实例：登记未提交的 change 数日内即被提交或归档），e2e 层见到天然 C 标本是彩蛋不是义务。
- **向后兼容靠既有用例锁定**：新键全部为可选键，不新增「扩展字段必须存在」的破坏性断言；tidy / gate / classify 的既有行为用例零回归即是兼容证据；`changes_registry` 为顶层新键，旧消费方按未知键忽略。
- **e2e 与任务 5.2 / 5.3 真实现场试运行合一**：试运行报告（`dev-notes/analysis/`）是 e2e 的判定载体，不另行设计演练场景；L2.5 收敛判据允许录证回放兜底（worktree 现场可能先被 tidy 收走，正式轮报告已提交可回放）。
- **静态检查不计入测试计数**：`check_norms.py`、`check_skill_contracts.py`、`check_skill_copy_sync.py`、`openspec validate` 属「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 记入 `report.md` 附加检查，不计入 `summary.json` 计数桶。
- **场景覆盖映射记不适用**：本仓不设 openspec specs（`skip_specs: true`，AGENTS.md §六.9），无行为契约场景可映射；skill 行为契约以 `references/audit-standards.md` 判据 + e2e 人工对账承载。
- **证据采集时点**：计划与试运行报告均不在指纹排除面（`FINGERPRINT_EXCLUDES` 仅含 `test-reports/` 与 `governance/`），故证据 [必须] 在本计划与试运行报告落盘**之后**采集。

**最后更新**：2026-11-07 ｜ **版本**：1.0
