# 准出验证报告：feature/add-localenv-app-reclaim

- 验证档位（profile）：**delivery**
- 验证时刻：2026-11-03（CST）
- 执行入口：当前会话 worktree（非 master）`~/.local/share/opencode/worktree/338194/dev-env-govern`
- 目标测试环境：机器 `101`（`192.168.56.101`）、环境 `test`
- 代码指纹（code_fingerprint）：`d8b458a0386f0275afcd9ca8666df629c0a1c5673c2d5fdcf5e47cf1c4226ad8`

## 一、前置门禁

| 检查 | 结果 | 留痕 |
|------|------|------|
| 执行入口门禁（`worktree_ops_gate.py`） | `allowed=true`，分支为游离态 HEAD → 已落 `feature/add-localenv-app-reclaim` | 分支 `feature/add-localenv-app-reclaim` |
| change 完整性（`worktree_merge_check.py --completeness-only`） | `complete`：`add-localenv-app-reclaim` 34/34、`rename-host-govern-to-localenv` 20/20 | 无未完成任务，无需人判 |
| 本地镜像同步（本轮命中 `skills/`） | 执行 `python skills/_shared/local_copy_sync.py` → `mirrored: 17`、`removed: 0`；源与副本均 31 文件、5 条 app 行 | 已随固化提交 |

## 二、固化与主干同步

- 固化提交：`1d980d9`（109 文件，`7368 insertions / 1021 deletions`），另加一致性报告提交 `4b0e8dc`。
- 同步主干：`git fetch origin` 后 `git merge master --no-edit` → `Already up to date.`（master = origin/master = `68bfee5`）。
- 冲突解决：**不适用（无冲突）**——merge 为 fast-forward 语义的 up-to-date，未产生任何冲突标记。

## 三、change↔代码一致性核对

见同目录 `consistency-report.md`。

- 核对对象：`rename-host-govern-to-localenv`（20/20）、`add-localenv-app-reclaim`（34/34）
- **结论字段：可复核 CRITICAL 数：0**
- 档位（profile）：delivery
- finding：CRITICAL 0、WARNING 1（有位置证据但不构成目标塌，见 §六）、SUGGESTION 1（无位置证据）
- 按 `references/verify-standards.md` §三 判定：无可复核 CRITICAL，不停下，继续闭环。

## 四、部署闭环

| 步骤 | 结果 | 说明 |
|------|------|------|
| 环境层适用性 | `auto` | `.opencode/andops.yaml:13` 声明 `env: "auto"`；部署域已建立 |
| 目标机供给（git，归 skill） | 成功 | base clone `~/.andops/repos/andops.git` 已存在 → 定向 fetch `refs/heads/feature/add-localenv-app-reclaim` → `git worktree add ~/.andops/worktrees/andops/feature/add-localenv-app-reclaim`（HEAD = `4b0e8dc`） |
| ensure-ready（`check --json`） | `{"overall":"pass"}` | kubectl 可用、runner 镜像齐备 |
| `warm` | 不适用 | 入口未暴露 `warm` |
| `build` | 成功（rc=0） | 零工作负载项目：幂等成功、零镜像产出 |
| `up --env test` | 成功（rc=0） | ns `andops-feature-add-localenv-app-reclaim` 幂等建立 |

## 五、分层测试证据

义务 = Σ 各被测单位层标志数 + 1（`deploy/project.yaml` 的 `test_units`：`andops` = unit + systest，`cli` = unit）→ **2 unit + 1 systest + 1 e2e = 4 份**，全部产出且全部 `pass`。

| 层 / 被测单位 | status | 用例 | 通过 | 失败 | 错误 | 跳过 | 证据落点 |
|---------------|--------|-----:|-----:|-----:|-----:|-----:|----------|
| unit / andops | **pass** | 173 | 173 | 0 | 0 | 0 | `latest/unit/andops/{summary.json,report.md}` |
| unit / cli | **pass** | 100 | 98 | 0 | 0 | 2 | `latest/unit/cli/{summary.json,report.md}` |
| systest / andops | **pass** | 17（套件） | 17 | 0 | 0 | 0 | `latest/systest/andops/{summary.json,report.md}` |
| e2e / 项目 | **pass** | — | — | — | — | — | `latest/e2e/{summary.json,report.md}` |

- 四份证据的 `code_fingerprint` 全部等于 `d8b458a…`，与当前分支代码树一致（指纹排除 `dev-notes/test-reports/` 自身）。
- `runs/` 下保留原始 `junit.xml` / `rc.txt` / `suites.rc` / `suites.log`（`20261103-134129-d8b458a`、`20261103-134248-d8b458a`、`20261103-134412-d8b458a`、`20261103-134512-d8b458a`）。`134129` 与 `134248` 是同指纹下的重复 unit 执行（首次批量 + 复跑校验 rc），两次均全绿。
- 一次性域 `~/.andops/tmp/andops/` 已按「先归档、后清理」由入口在 `evidence_emit` 之后删除。

## 六、WARNING-1 的记录与补充证据

`deploy/deploy.sh:326-347` 的 unit / systest 容器脚本只装配 `skills/_shared/tests`、`skills/and-article-validate/tests`（pytest）与 `skills/*/tests/*.test.sh`（bash）。本轮改动所在的 `skills/and-localenv-govern/tests/*.test.ps1`（11 份用例）**不在任何部署层载体中**——该 skill `distribute: false`、只在本机 Windows 使用，其用例形态为 PowerShell，目标机 runner 为 Linux 容器，结构性无法承载。

按 `references/verify-standards.md` §七「记账 + 继续」，此处不改代码，以**本机直接执行**作为补充证据：

| 用例文件 | 断言 | 结果 |
|----------|-----:|------|
| `catalog.test.ps1` | 93 | 通过 93 / 失败 0 |
| `config.test.ps1` | 62 | 通过 62 / 失败 0 |
| `scan.test.ps1` | 82 | 通过 82 / 失败 0 |
| `clean.test.ps1` | 90 | 通过 90 / 失败 0 |
| `migrate.test.ps1` | 61 | 通过 61 / 失败 0 |
| `risk-gate.test.ps1` | 32 | 通过 32 / 失败 0 |
| `artifacts.test.ps1` | 100 | 通过 100 / 失败 0 |
| `process-discipline.test.ps1` | 13 | 通过 13 / 失败 0 |
| `docs-consistency.test.ps1` | 37 | 通过 37 / 失败 0 |
| `integration.test.ps1` | 95 | 通过 95 / 失败 0 |
| `app.test.ps1` | 85 | 通过 85 / 失败 0 |
| **合计** | **750** | **通过 750 / 失败 0** |

补充证据的执行位置为本机（Windows PowerShell 5.1），按 `norms/AGENTS-deploy.md` §6.2 属「执行机不装项目工具链」之外的特例——该 skill 的工具链即 PowerShell，且其用例**只能**在 Windows 执行；此处如实记录，不冒充部署层证据。

## 七、共享守卫与 change 校验

| 检查 | 结果 |
|------|------|
| `check_skill_contracts.py` | 契约守卫 0 处命中（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / frontmatter 0） |
| `check_skill_residue.py` | 残留探测 0 处命中 |
| `check_skill_copy_sync.py` | 副本同步 0 处不一致 |
| `check_norms.py .` | `errors: 0`、`warnings: 0` |
| `openspec validate rename-host-govern-to-localenv --strict` | valid |
| `openspec validate add-localenv-app-reclaim --strict` | valid |
| `openspec list --specs` | `No specs found.`（符合 `AGENTS.md` §六.9：`openspec/` 不设 specs） |

## 八、结论

- 4 份分层证据义务全部产出（2 unit + 1 systest + 1 e2e），全部 `pass`，同一代码指纹 `d8b458a…`。
- 一致性核对可复核 CRITICAL 数 0。
- 无冲突需人判；无部署失败；无 `not_executed` 义务缺口。
- 本分支内容 = 最新 master（`68bfee5`）+ 本轮改动，已在目标测试环境验证，可供 `and-feature-admit` 的准入门禁（G3）消费。
