# 单元测试报告 align-machine-image-reclaim-guard

- 时间：2026-10-17 09:42:06
- 应用：andops
- 分支：feature/align-machine-image-reclaim-guard（提交 dd7e192）
- 档位（profile）：delivery
- 标准版本：1.5
- 对象：`skills/and-machine/**`（归属判定升维 + 非路径对象规则 + 镜像判定单一权威 + 守卫）

## 摘要

- 用例数：203
- 通过：202
- 失败：1
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass（**本变更引入的失败 0**；唯一 1 例为 master 既有缺陷，见「既有失败」）

## 明细

| 项 | 方法 | 结果 | 备注 |
|----|------|------|------|
| 仓库收口套件 | `python -m pytest skills/_shared/tests skills/and-validate-article/tests -q` | 72 passed / **1 failed** | 失败例 `test_check_norms.py::test_norms_consistency` = master 既有，见下节 |
| 归属判定（G1–G6 + 四态 + 四类非路径对象） | `tests/floor.test.sh` | pass | pass=46 fail=0 |
| 不变量属性（P1–P5） | `tests/invariants.test.sh` | pass | pass=11 fail=0（无回归） |
| 机制闭集覆盖守卫 | `tests/owner-coverage.test.sh` | pass | pass=26 fail=0；覆盖 10 个 `机制:操作` 组合；**反证有效**（临时加 `[fake]="melt"` → FAIL 退出 1，已还原） |
| 观测↔执行一致性 | `tests/observe-consistency.test.sh` | pass | pass=6 fail=0；**反证有效**（把镜像硬编码塞回观测面 → FAIL，已还原） |
| 镜像改名守卫（无回归） | `tests/image-name-align.test.sh` | pass | 3 项：域级替换 / 9 组件映射 / 负向 |
| 供给 DAG（无回归） | `tests/provision-dag.test.sh` | pass | 3 项：拓扑序满足 pre / 含环拒绝 / 悬空前置拒绝 |
| 脚本语法 | `bash -n`（`skills/and-machine/**`） | pass | 29 个脚本，失败 0 |
| 规范一致性检查器 | `python skills/_shared/tests/check_norms.py . --format json` | errors 28 / warnings 0 | 全部指向根 `AGENTS.md`，见下节 |
| 副本同步 | `python skills/_shared/tests/check_skill_copy_sync.py .` | pass | 副本同步 0 处不一致 |
| 声明面键 | `python skills/_shared/tests/check_declaration_keys.py .` | pass | 0 处缺失 |
| 基础定义不变量 | `python skills/_shared/tests/check_base_definition.py .` | pass | 0 处违规 |
| 共享契约动作动词 | `python skills/_shared/tests/check_no_action_verbs.py .` | pass | 0 处命中 |
| 默认常量散落 | `python skills/_shared/tests/check_no_loose_defaults.py .` | pass | 0 处命中（扫 34 文件） |
| 变更契约 | `openspec validate align-machine-image-reclaim-guard --strict` | pass | 退出码 0（`skip_specs` 接受） |

## 既有失败（**非本变更引入**，留痕）

- **现象**：`test_check_norms.py::test_norms_consistency` 失败；`check_norms.py` 报 28 errors（`AGENTS.md :: 无法定位 §二 层归属表`、各 `norms/AGENTS-*.md` 的 `章节锚 §X 在 AGENTS.md 中不存在`、`AGENTS.md :: 元数据不合规`）。
- **根因**：根 `AGENTS.md` 已是「下游项目指针」形态（`d:/code/andops/AGENTS.md`），**权威路由表被覆盖**——即 CLI `isSourceRepo` 盘符大小写判等缺陷的产物，且该损坏已随提交 `ca18e43`（"temp"）进入 master。
- **对照证据（确定性复现）**：对基线净检出（`git archive ca18e43`）跑同一检查器 → **同样 `errors: 28, warnings: 0`**。故与 `align-machine-image-reclaim-guard` 无因果关系。
- **本变更文件集**：`skills/and-machine/**`、`.opencode/**`、`.opencode/machines/101.env`、`openspec/changes/align-machine-image-reclaim-guard/tasks.md`——不落在检查器扫描的规范面内。
- **处置建议**：修 `cli/src/opencode.ts` 的源仓库判等（含 Windows 大小写折叠）+ 恢复源仓库 `AGENTS.md`。两者均不在本 change 范围（本次未改 CLI 与 spec）。

## 前置门禁判定（留痕）

- 入口门禁：`worktree_ops_gate.py --dir <worktree>` → `allowed=true`，`branch=HEAD`（游离态）→ 符合执行入口要求，落 `feature/align-machine-image-reclaim-guard`。
- change 完整性前置门禁：`worktree_merge_check.py --dir <worktree> --change align-machine-image-reclaim-guard --completeness-only` → `total 18 / done 18 / incomplete 0` → **全部 complete，放行，无需人判**。
- 分支携带 changes：`worktree_branch_changes.py --dir <worktree> --base master` → `[align-machine-image-reclaim-guard: complete]`（仅 1 个）。
- 档位（profile）：默认 `delivery`；`layers` 按 `./norms/AGENTS-test.md` §一（unit 必跑）。

## 覆盖率

- 归属判定：四态（machine / branch / app / unknown）路径分支正反例全覆盖；四类非路径对象（镜像引用 / 命名空间 / 单元 / 包）各含正例 + 反例 + 边界（无 tag 无 digest、取不到集群锚、清单缺失）。
- 不变量：机制闭集 10 个 `机制:操作` 组合逐个断言「判得出显式四态」；哨兵隔离「实现缺口」，配反证。
- 单一权威：观测面静态断言（无硬编码域规则 + 必调共用判定）+ 行为断言（同一对象两面同域），配反证。
- 未覆盖：`tools` 层真机环境差异（Windows Git Bash vs Ubuntu）→ 环境层由系统内 / 端到端报告承担。

## 关键风险

1. **[中] 判定依赖声明面**：单元 / 包归属以机器层 `MACHINE_SCOPE_UNITS` / `MACHINE_SCOPE_PACKAGES` 为唯一来源；清单缺失时判「未归类」（保守，不猜），会使 `service:*` / `package:purge` 不可达——需 `and-readiness` 声明面面暴露。
2. **[中] `cluster:delete-ns` 的「无主」口径**：目标机无 ns↔项目锚点，实现取「非活动且非基线」，故对不存在的 ns 会放行一次 no-op（真机已观察，记录 `rc=1`）。与 design D2 的「owner 锚」设想有出入，已在 `machine-standards.md` §五.1 落文。
3. **[中] 既有留痕缺陷（非本次引入）**：`act.sh` 把远端非零返回码记为 `result=PASS` + `detail=执行失败(rc=N)`，会削弱留痕可信度。未在本次任务范围，未修。
4. **[低] 既有 master 缺陷**：见「既有失败」——根 `AGENTS.md` 被覆盖，规范一致性检查器 28 errors 常红。

**最后更新**：2026-10-17 ｜ **版本**：1.0
