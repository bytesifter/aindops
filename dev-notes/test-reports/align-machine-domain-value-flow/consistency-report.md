# change↔代码一致性核对报告

- 时间：2026-10-17
- 应用：andops
- 分支：`feature/align-machine-domain-value-flow`（提交 `1d6e2d9`）
- 档位（profile）：`delivery`
- 标准版本：1.6（`references/verify-standards.md`）
- 核对方式：只读（openspec 自带核对能力 = agent skill `openspec-verify-change`；openspec CLI 无 `verify` 子命令，核对由宿主逐个 change 喂入执行）
- 核对对象（步骤 4 **重取**口径，`skills/_shared/worktree_branch_changes.py`）：

| change | 任务 | 来源 |
|--------|------|------|
| `align-deploy-config-attribution` | 20/20 complete | diff |
| `align-machine-domain-value-flow` | 23/23 complete | branch |

## 结论

**可复核 CRITICAL 数：0** → 不停下，继续闭环（推送 / 报告 / 提交）。

## 声明的实现对账

| # | 声明（change:artifact） | 代码 / 文件证据 | 判定 |
|---|--------------------------|-----------------|------|
| 1 | A1 §九 判据扩为两维（env 相关性 → 消费者） | `norms/AGENTS-deploy.md:107`、`:111` | 一致 |
| 2 | A2 §10.1 只留文件形态、归属指针到 §九 | `norms/AGENTS-deploy.md:155` | 一致 |
| 3 | A3 个人项换例 `POSIX_SHELL` + 判别线 | `norms/AGENTS-deploy.md:123`、`:124` | 一致 |
| 4 | A4 前缀可多段 + `ns` 派生输入目标机可达 | `norms/AGENTS-deploy.md:53`、`:54` | 一致 |
| 5 | A5 元数据成对更新 | `norms/AGENTS-deploy.md:159`（2026-10-17）/ `:160`（3.0） | 一致 |
| 6 | A6 `skills/` → `.opencode/skills/` 6 处漂移同步 | `check_skill_copy_sync.py` → `[4.4] 副本同步：0 处不一致`（exit 0） | 一致 |
| 7 | B1 `agents-defaults.yaml` 新增 `machine:` 段 | `norms/agents-defaults.yaml:170` 起，五类分节，**46 叶子** | 一致（键数声明见 W-1） |
| 8 | B2 机制甲：脚本删内置默认、缺失即 `die` | `scripts/lib/common.sh:65-72` 等 **76 处** `:?` 站点，提示含键名与落点 | 一致 |
| 9 | B3 两条转发链共用键表 | `common.sh:82`（`AM_MACHINE_ENV_KEYS` 48 键）、`:83`（`am_machine_env_prefix`）；`provision.sh:100-101`（`AM_EXPORT` 复用 `$(am_machine_env_prefix)`） | 一致 |
| 10 | B3 守卫 fail-safe（落点缺失不回落内置值） | `floor.lib.sh:43`（`不回落字面值：缺失即不归类`）、`:58`、`:67` | 一致 |
| 11 | B4 StorageClass 归机器面 | `common.sh:72`（`:?` 守卫）、`configure-k8s.sh:24/142/146`、`check.sh:87` 均读 `STORAGE_CLASS`；`local-path` 仅余 provisioner 组件名 | 一致 |
| 12 | B5 spec delta 不内联数值 | `openspec/changes/align-machine-domain-value-flow/specs/and-machine-manage/spec.md:7`（「缺省值 SHALL 取自 `norms/agents-defaults.yaml` 的 `machine` 段」） | 一致 |
| 13 | B5 文档键集与落点 | `skills/and-machine-manage/references/machine-standards.md:31-34`（四条，v0.7） | 一致 |
| 14 | 门禁面 | `openspec validate` 两 change 均 `valid: true`；`check_norms.py .` exit 0（errors 0 / warnings 0）；`check_no_loose_defaults.py` exit 0 | 一致 |

## Findings

### CRITICAL

（无）

### WARNING

**W-1 任务清单与设计文档的键数 / 键集与实现不一致（文档漂移，无行为缺失）**

- 位置证据：
  - `openspec/changes/align-machine-domain-value-flow/tasks.md:9` 称「实测 42 项」，其 A 类列举含 `node_ip` / `server_ip` / `dashboards_dir`——三者按同 change 的 D7⑥（`design.md:92`）属「值含变量的派生式」应**排除**，实现确已排除；
  - 同处列举**缺** `storage_class`（4.x 新增）、`monitor`、`registry_title`；
  - `openspec/changes/align-machine-domain-value-flow/design.md:35`（「实测的 42 项」）、`:108`（「段 42 键的可读性」）同写 42。
- 对账事实：实现为 **46 叶子**（`norms/agents-defaults.yaml:170` 起；`dev-notes/test-reports/align-machine-domain-value-flow/integration-report.md` 亦记 46/46 可达）。
- 判定依据：差异仅在**声明文本**，需求行为与验收面均已按 46 键成立（`AM_MACHINE_ENV_KEYS` 46/46 可达）→ 非目标塌，记为 WARNING。
- 建议（归档前，归 `and-feature-admit` 或另起文档回写）：把 `tasks.md:9` / `design.md:35,108` 的 42 改为 46，并增补 `storage_class` / `monitor` / `registry_title`、删去三个派生键。

### SUGGESTION

- **S-1 报告数值差 1**：`dev-notes/test-reports/align-machine-domain-value-flow/integration-report.md` 记「75 处 `:?` 站点」，本轮逐文件计数为 **76**（check 4 / common 8 / netprep 3 / ssh 2 / teardown 1 / observe 2 / configure-buildkit 8 / configure-helm 1 / configure-k8s 11 / configure-logging 1 / configure-monitor 6 / configure-runtime 13 / prepare-buildkit 1 / prepare-helm 1 / prepare-k8s 7 / prepare-monitor 2 / prepare-runtime 5）。不影响判定，已在 integration 报告本轮小节标注。
- **S-2 空默认残留（有意保留）**：`skills/and-machine-manage/scripts/provision/configure-runtime.sh:135` 仍为 `SANDBOX_VERSION="${SANDBOX_VERSION:-}"`。与 D7 裁决「`SANDBOX_VERSION` → B（记为『空默认』）」一致（空值等价无默认），记账不改。
- **S-3 非目标不改动**：`REGISTRY_UI_IMAGE` 的 `:latest` 已由 `proposal.md` / `design.md:109` 登记为独立缺陷，本 change 只登记不修（本轮确认未被顺手改动）。

### 无位置证据的 finding

（无）

## 备注

- 本次核对为只读，未修改任何代码或 change 产物。
- 本报告**不作为** `and-feature-admit` 合并门禁（G3）输入；G3 只消费 `unit-report.md` / `integration-report.md` / `e2e-report.md`。
