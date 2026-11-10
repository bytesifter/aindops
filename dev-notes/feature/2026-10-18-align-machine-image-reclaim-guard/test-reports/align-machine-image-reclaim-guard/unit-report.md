# 单元测试报告 align-machine-image-reclaim-guard

- 时间：2026-10-18 11:40:15
- 应用：andops
- 分支：feature/align-machine-image-reclaim-guard（提交 2c90867，已并入 master 8c60f08）
- 档位（profile）：delivery
- 标准版本：1.6
- 对象：`skills/and-machine-manage/**`（归属判定升维 + 非路径对象规则 + 镜像判定单一权威 + 守卫）

## 摘要

- 用例数：234
- 通过：234
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 项 | 方法 | 结果 | 备注 |
|----|------|------|------|
| 仓库收口套件 | `python -m pytest skills/_shared/tests skills/and-article-validate/tests -q` | pass | **101 passed / 0 failed**（上轮该套件 1 failed，因 master 已由 `restore-agents-md-index` 修复根 `AGENTS.md`，本提交自然转绿） |
| 归属判定（G1–G6 + 四态 + 四类非路径对象） | `tests/floor.test.sh` | pass | pass=46 fail=0 |
| 不变量属性（P1–P5） | `tests/invariants.test.sh` | pass | pass=11 fail=0 |
| 机制闭集覆盖守卫 | `tests/owner-coverage.test.sh` | pass | pass=26 fail=0（覆盖 10 个 `机制:操作` 组合 + 反证） |
| 观测↔执行一致性 | `tests/observe-consistency.test.sh` | pass | pass=6 fail=0（含静态反证：观测面不得自带域规则） |
| 镜像改名守卫（无回归） | `tests/image-name-align.test.sh` | pass | 3 项 |
| 供给 DAG（无回归） | `tests/provision-dag.test.sh` | pass | 3 项 |
| 脚本语法 | `bash -n`（`skills/and-machine-manage/**`） | pass | 29 个脚本，失败 0 |
| 规范一致性检查器 | `python skills/_shared/tests/check_norms.py . --format json` | pass | **errors 0 / warnings 0** |
| 副本同步 | `check_skill_copy_sync.py` | pass | 0 处不一致 |
| 声明面键 | `check_declaration_keys.py` | pass | 0 处缺失 |
| 基础定义不变量 | `check_base_definition.py` | pass | 0 处违规 |
| 共享契约动作动词 | `check_no_action_verbs.py` | pass | 0 处命中 |
| 默认常量散落 | `check_no_loose_defaults.py` | pass | 0 处命中（扫 34 文件） |
| skill 残留守卫 | `check_skill_residue.py` | pass | 0 处命中（见「环境治理附带项」） |
| 变更契约 | `openspec validate <change> --strict` ×2 | pass | 两个携带 change 均 valid |

## 环境治理附带项（非本变更逻辑，留痕）

- **现象**：主干新增的 `check_skill_residue.py` 报 `空壳 skill 目录：skills/and-validate-article/（缺 SKILL.md）`，使收口套件 1 failed。
- **判定**：该目录**完全未被 git 跟踪**、内容仅陈旧 `__pycache__`/`.pyc`（skill 改名前的 pytest 产物）、**只存在于本 worktree**（master 与主仓 `D:/code/andops` 均无）→ 纯生成残留，非本变更引入，也非仓库内容。
- **处置**：删除该目录（属本 worktree 内卫生清理，已在准出前公布的闭环计划中列明）。复跑：`check_skill_residue.py` 0 处命中、套件 101 passed。
- **未处置**：无。

## 前置门禁判定（留痕）

- 入口门禁：`worktree_ops_gate.py --dir <worktree>` → `allowed=true`，`branch=feature/align-machine-image-reclaim-guard`（非 master）。
- 完整性前置门禁（口径：命名 ∪ diff ∪ 工作树未提交/未跟踪，`worktree_branch_changes.py`）：`verdict=complete`，携带 2 个 change —— `align-machine-image-reclaim-guard`（18/18）、`fix-qualify-completeness-gate-determinacy`（13/13）→ **均 complete，放行，无需人判**。
- 档位（profile）：默认 `delivery`；`layers` 按 `./norms/AGENTS-test.md` §一（unit 必跑）。

## 覆盖率

- 归属判定：四态（machine/branch/app/unknown）路径分支全覆盖；四类非路径对象（镜像 / 命名空间 / 单元 / 包）各含正例 + 反例 + 边界（无 tag 无 digest、取不到集群锚、清单缺失）。
- 不变量：机制闭集 10 个 `机制:操作` 组合逐条断言「判得出显式四态」，哨兵隔离「实现缺口」，配反证。
- 单一权威：观测面静态断言 + 行为断言（同一对象两面同域），均配反证。
- 未覆盖：真机平台差异（Windows Git Bash vs Ubuntu）→ 由系统内 / 端到端报告承担。

## 关键风险

1. **[中] 判定依赖声明面**：单元 / 包归属以机器声明面 `MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES` 为唯一来源；清单缺失 → 判未归类（保守，不猜），会使 `service:*` / `package:purge` 不可达。
2. **[中] `cluster:delete-ns` 的「无主」口径**：目标机无 ns↔项目锚点，实际以「非活动且非基线」判无主 → 对不存在的 ns 放行一次 no-op；已在 `machine-standards.md` §五.1 与 design D2/风险节落文。
3. **[中] 既有留痕缺陷（非本次引入）**：`act.sh` 把远端非零 rc 记为 `result=PASS` + `detail=执行失败(rc=N)`，削弱留痕可信度；未在本次任务范围，未修（建议单开 change）。

**最后更新**：2026-10-18 ｜ **版本**：2.0
