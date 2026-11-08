# 单元测试报告 define-machine-addressing-and-transient-workspace

- 时间：2026-10-18
- 应用：andops
- 分支：游离 HEAD（opencode 沙箱 worktree，未具名分支）
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：58
- 通过：58
- 失败：0
- 覆盖率：未测量
- 结论：pass

## 明细

| 测试脚本 | 用例数 | 结果 | 覆盖的任务 | 断言要点 |
|----------|--------|------|-----------|----------|
| `skills/and-machine-manage/tests/addressing.test.sh` | 27 | pass | 1.1 / 1.2 / 1.4 | 缺 / 非法 `BASE_DOMAIN` → 守卫与就绪判定**非零**且原因含键名；[禁止] 回落（配置内容为空）；配置生成确定、「内容一致即跳过」幂等、`conf-dir` 含行只补一次；解析判定按本机地址比对 |
| `skills/and-machine-manage/tests/floor.test.sh` | 14 | pass | 1.5 | 路径归属含一次性域：`~/.andops/tmp/*` → 机器域（非「未归类保守拒绝」） |
| `skills/and-machine-manage/tests/provision-dag.test.sh` | 3 | pass | 1.3 / 1.4 | 能力清单拓扑序满足全部 `pre`（10 能力，含 `ensure-addressing`）；含环 / 悬空前置被拒 |
| `skills/and-machine-manage/tests/invariants.test.sh` | 11 | pass | 回归 | 机制闭集与不变量地板未受影响 |
| `skills/and-machine-manage/tests/image-name-align.test.sh` | 3 | pass | 回归 | 镜像本地命名规则未受影响 |
| 合计 | 58 | pass | — | 全部 exit 0 |

> `observe-readonly.test.sh` 未纳入本轮：它经 ssh 直连目标机（本机不可达时阻塞），非本 change 覆盖面。

## 契约与规范一致性校验脚本（确定性）

| 脚本 | 结果 |
|------|------|
| `check_norms.py .` | 通过（findings 0 / warnings 0） |
| `check_declaration_keys.py` | 通过（声明面空头键 0 缺失） |
| `check_skill_copy_sync.py` | 通过（副本同步 0 处不一致） |
| `check_ns_normalization.py` | 通过（54 分支 × 2 前缀，0 处不符） |
| `openspec validate define-machine-addressing-and-transient-workspace` | 通过 |
| `bash -n`（`addressing.lib.sh` / `configure-addressing.sh` / `check.sh` / `common.sh` / `floor.lib.sh` / `addressing.test.sh`） | 通过（6/6） |

## 承接项 ↔ 条款对齐核对（任务 4.2）

| 承接项（`dev-notes/requirements/…/README.md`） | 对应条款 | 核对 |
|----------------------------------------------|----------|------|
| `myagent` ① host 后缀改为机器面基域名 | `AGENTS-deploy.md` §四.1（`host = <ns>.<基域名>`） | 对齐 |
| `myagent` ② `check --json` 暴露 host | §三（就绪读面） | 对齐 |
| `myagent` ③ 工作副本复用工作树 + 一次性产物落 `tmp/` | §五（工作面落点与生命周期） | 对齐 |
| `mynewapi` ① `ns` 补归一 | §四（`ns` 归一规则） | 对齐 |
| `mynewapi` ② 域名迁机器面 + 运行时覆盖 | §四.1（基域名归机器面） | 对齐 |
| `mynewapi` ③ `check --json` 补 host | §三 | 对齐 |
| `mynewapi` ④ 游离克隆归位或删除 | §五（一次性域 / 工作树复用） | 对齐 |

无空项；承接项均为**指针式**（指向条款，不复述规则正文）。

## 与同域 in-progress change 的核对（任务 5.3）

| 对象 | 文件交集 | 处置 |
|------|----------|------|
| `align-machine-domain-value-flow` | `norms/AGENTS-deploy.md`、`norms/agents-defaults.yaml`、`skills/and-machine-manage/{references/machine-standards.md, scripts/checks/check.sh, scripts/lib/common.sh, scripts/lib/floor.lib.sh, scripts/provision/provision.sh, tests/floor.test.sh}`、`skills/and-feature-qualify/references/verify-standards.md`（+ `.opencode/` 副本） | **键集并集**：本 change 的 `BASE_DOMAIN` 已入 ① `am_load_machine` 的导出列表（其 `machine:` 段/键集所在文件）；② `provision.sh` 的 `AM_EXPORT`（其两个转发点之一）；③ `check.sh` 读面前缀（另一转发点）。另按设计**未**向 `act.sh` / `observe.sh` 前缀补该键——两者无 `BASE_DOMAIN` 消费者（记录于此，避免空管线）。合并时按两侧改动叠加，无同键两处定义 |
| `align-machine-image-reclaim-guard` | 内容交集：`floor` 的 owner 判定与 `tests/floor.test.sh`、`.opencode/machines/101.env`；**路径无交集**（该分支基于重命名前路径 `skills/and-machine/**`，与本次 `skills/and-machine-manage/**` 不重叠） | 本 change 只在 `fl_owner_of` **新增一条 case 分支**（`"${home}/tmp/"*` → 机器域），[禁止] 改动既有 owner 判定；其 `owner-coverage.test.sh` 若断言封闭集合，需在其 rebase 后自行纳入 `tmp` 域——登记为其承接项，本 change 不代改 |
| `align-deploy-config-attribution` | 无同键：`BASE_DOMAIN` 仅出现在**机器面**（`.opencode/machines/*.env` 与 `agents-defaults.yaml.machine`），未出现在项目声明面 `deploy/envs/` | 无冲突 |

## 环境层测试归因（任务 5.4）

- **不适用**：本仓 `.opencode/andops.yaml` 声明 `env: skip`，且无 `deploy/deploy.sh` 标准入口 → 无环境层对象（不部署、不跑系统内 / 端到端）。
- 后果：本 change 的机器侧供给（`configure-addressing`）**未经真实目标机执行验证**；其可验证部分已由离线单测覆盖（配置生成 / 幂等判据 / 就绪判据），**真实执行**需在具备目标机的环境按 `and-machine-manage` 供给流程人工触发（登记为承接，见下）。

## 关键风险

- **真机未执行**：机器侧供给（`configure-addressing`：dnsmasq 安装 / 绑定 / `systemd-resolved` 本域路由）**未在目标机实测**；若目标 systemd 版本的全局 `Domains=` 路由不生效，回退为 per-link（`resolvectl domain <dev> ~<基域名>`）——回退前 [必须] 让 `check` 的「外部入口泛解析」项变红，[禁止] 静默跳过。
- **环境层不适用**：本仓 `env: skip`、无标准入口 → 系统内 / 端到端无对象（见 `integration-report.md` / `e2e-report.md`，均记「未执行」）。

## 本轮准出复核（and-feature-qualify · 2026-10-18）

- 入口门禁：`worktree_ops_gate.py` → `allowed: true`（非 master 的会话 worktree）。
- 完成度前置门禁：`worktree_merge_check.py --completeness-only` → `complete`（20/20）。
- 同步主干：`git merge master` → Already up to date（无冲突 → 冲突解决「不适用」）。
- 环境层适用性：`.opencode/andops.yaml` 声明 `env: "skip"` → 记「**不适用（已声明 skip）**」，不部署、不跑环境层测试。
- 本轮单元层复跑（本地）：

| 脚本 | 本轮结果 |
|------|----------|
| `addressing.test.sh` | pass=27 fail=0 |
| `floor.test.sh` | pass=14 fail=0 |
| `provision-dag.test.sh` | PASS（10 能力） |
| `invariants.test.sh` | pass=11 fail=0 |
| `image-name-align.test.sh` | PASS |
| `check_norms.py .` | exit 0（findings 0 / warnings 0） |
| `check_declaration_keys.py` | exit 0（0 处缺失） |
| `check_skill_copy_sync.py` | exit 0（0 处不一致） |
| `check_ns_normalization.py` | exit 0（55 分支 × 2 前缀，0 处不符） |

## 承接与未决

1. **机器侧真机执行**：`provision` 下 `ensure-addressing`（dnsmasq 安装 / 绑定 / systemd-resolved 本域路由）未在目标机实测；若全局 `Domains=` 路由在目标 systemd 版本上不生效，回退路径为 per-link（`resolvectl domain <dev> ~<基域名>`）——回退前 [必须] 先让 `check` 的「外部入口泛解析」项变红，[禁止] 静默跳过。
2. **`act.sh` / `observe.sh` 前缀未含 `BASE_DOMAIN`**：无消费者，故不补管线；若后续机器域动作需要本键，随该动作一并补。
3. **外仓承接**：`myagent` / `mynewapi` 见 `dev-notes/requirements/define-machine-addressing-and-transient-workspace/README.md` §二。
