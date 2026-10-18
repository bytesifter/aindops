# 单元测试报告 switch-base-domain-to-host-ip-nip-io

- 时间：2026-10-18
- 应用：andops
- 分支：`feature/switch-base-domain-to-host-ip-nip-io`
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：231（可计数脚本 8 个；另 6 个脚本按 PASS/FAIL 汇总）
- 通过：231
- 失败：0
- 覆盖率：未测量
- 结论：pass（14 个脚本中 13 个全绿；`registry-ui-surface.test.sh` 的 (a) 项在**未改动的 HEAD 基线树**上同样失败，属预存缺陷，见「关键风险」）

## 明细

| 测试脚本 | 用例数 | 结果 | 覆盖的任务 | 断言要点 |
|----------|--------|------|-----------|----------|
| `skills/and-machine-manage/tests/addressing.test.sh` | 33 | pass | 2.1 / 2.2 | 新增第 (5) 组：地址型基域名与 `HOST` 一致 → 放行；失配 → **非零**、原因同时含基域名与 `HOST`、且不产生 advisory 行 |
| `skills/and-machine-manage/tests/floor.test.sh` | 53 | pass | 回归 | 归属判定与不变量地板未受影响 |
| `skills/and-machine-manage/tests/machine-env-prefix.test.sh` | 43 | pass | 回归 | 声明面键转发（含 `BASE_DOMAIN`）未受影响 |
| `skills/and-machine-manage/tests/owner-coverage.test.sh` | 26 | pass | 回归 | 机制闭集覆盖率未受影响 |
| `skills/and-machine-manage/tests/version-defaults.test.sh` | 49 | pass | 回归 | 版本 / 镜像键「缺失即失败」未受影响 |
| `skills/and-machine-manage/tests/invariants.test.sh` | 11 | pass | 回归 | 不变量地板未受影响 |
| `skills/and-machine-manage/tests/storage-class.test.sh` | 10 | pass | 回归 | `storage_class` 声明与判定未受影响 |
| `skills/and-machine-manage/tests/observe-consistency.test.sh` | 6 | pass | 回归 | 观测面与执行面判定同源 |
| `cpu-quota-default` / `image-name-align` / `observe-readonly` / `prepare-configure-contract` / `provision-dag` | — | pass | 回归 | 各脚本 exit 0 |
| `registry-ui-surface.test.sh` | — | **fail（预存）** | 无关 | (a) 「未解析到机器声明面」——本仓无 `.opencode/machines/active`；在 HEAD 基线树复现同一失败，**非本 change 引入** |

> 用例计数口径：本表按脚本内 `t` 断言数统计。`addressing.test.sh` 基线为 31（有历史报告记为 27，属口径差），本 change 新增 2 条 → 33。

## 契约与规范一致性校验脚本（确定性）

| 脚本 | 结果 |
|------|------|
| `check_norms.py .` | 通过（errors 0 / warnings 0） |
| `check_skill_copy_sync.py` | 通过（副本同步 0 处不一致） |
| `check_declaration_keys.py` | 通过（0 处缺失） |
| `check_no_loose_defaults.py` | 通过（0 处命中） |
| `check_base_definition.py` | 通过（0 处违规） |
| `check_skill_self_ref.py` | 通过（0 处命中） |
| `check_no_action_verbs.py` | 通过（0 处命中） |
| `check_ns_normalization.py` | 通过（60 分支 × 2 前缀，0 处不符） |
| `check_skill_residue.py` | 通过（0 处命中） |
| `openspec validate switch-base-domain-to-host-ip-nip-io --strict` | 通过（`Change ... is valid`） |

## 执行方式说明

编排机（Windows）无可用 POSIX shell（未装 Git bash，WSL 无发行版），故全部 `.test.sh` 在目标机 101 的 LF 副本上执行（同一脚本、同一依赖布局）。为避免环境差异造成假红，另用 `git archive HEAD` 生成**未改动基线树**，两棵树以同一 `env.sh` 注入执行，逐脚本比对结果。

## 本轮准出复核（and-feature-qualify · 2026-10-18）

- 入口门禁：`worktree_ops_gate.py` → `allowed: true`（非 master 的会话 worktree；固化为 `feature/switch-base-domain-to-host-ip-nip-io`）。
- 前置门禁：`worktree_branch_changes.py` → `complete`（1 个 change，13/13）；`worktree_merge_check.py --completeness-only` → `complete`。
- 同步主干：`git merge master --no-edit` → `Already up to date`（无冲突 → 冲突解决「不适用」）。
- 推进：`git push -u origin feature/switch-base-domain-to-host-ip-nip-io` → 新分支建立，tracking 已设。
- 本轮单元层复跑（101，当前分支内容）：

| 脚本 | 本轮结果 |
|------|----------|
| `addressing.test.sh` | pass=33 fail=0 |
| `floor.test.sh` | pass=53 fail=0 |
| `machine-env-prefix.test.sh` | pass=43 fail=0 |
| `owner-coverage.test.sh` | pass=26 fail=0 |
| `version-defaults.test.sh` | pass=49 fail=0 |
| `invariants.test.sh` | pass=11 fail=0 |
| `storage-class.test.sh` | pass=10 fail=0 |
| `observe-consistency.test.sh` | pass=6 fail=0 |
| `cpu-quota-default` / `image-name-align` / `observe-readonly` / `prepare-configure-contract` / `provision-dag` | PASS（exit 0） |
| `registry-ui-surface.test.sh` | FAIL（预存，基线复现） |

## 关键风险

- **`registry-ui-surface.test.sh` 预存失败**：本仓缺 `.opencode/machines/active`（机器声明面指针未声明），该测试 (a) 项直接判 FAIL；(b)–(f) 及两条负向全 PASS。基线树复现，故不阻塞本 change；修复归该测试的属主（需在仓库内声明 `active` 或让该测试接受「未声明」）。
- **真机口径**：单元层不覆盖 dnsmasq 安装与 `systemd-resolved` 路由，真机证据见 `integration-report.md` 的「机器侧真机核对」。
