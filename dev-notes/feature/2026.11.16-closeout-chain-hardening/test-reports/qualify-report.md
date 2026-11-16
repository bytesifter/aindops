# 准出验证报告 2026.11.16-closeout-chain-hardening

- 时间：2026-11-16 18:20（闭环完成时刻）
- 应用：未解析出 40 位 projectID（`project_id_source=dsh`；DSH 装配面）
- 执行入口：`D:/code/andops/.agents/worktrees/closeout-chain-hardening`（非 master）
- 数据面：dsh（`session_source=dsh` / `worktree_source=git` / `idle_source=file-mtime`）+ 目标机 101（`HOST=192.168.56.101`）
- 受众面：人读面 = 要点 / 门禁 / 步骤 / 偏差；交接面 = 「门禁判定」「三件套语义对齐」两张表语义固定；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9（`skills/and-feature-qualify/references/verify-standards.md`）

## 要点（先看这里）

- 门禁：8 道全过（`iteration_binding=ok` / `docs_triad` 四项全 `ok` / 计划表态 `unit=needed, systest=not_needed, e2e=needed`）；第 3 道 change 完整性 `incomplete 13` 经人判接受（门槛项归属 master 侧，见偏差记账）。
- 闭环：11 步走完 9 步有内容，2 步不适用（固化无未提交 / 冲突解决无冲突）；三层证据全部通过：**unit pass（andops 491 / cli）/ e2e pass（全动词演练 + entry-contract）/ static pass（shell-syntax）**；systest 按计划豁免。
- 回传：三项验收全满足——文件名集合相等、逐件 blob 相等、**目标机工作树 `git status --porcelain -uall` 清空（count 0）**。
- 未完成 / 异常：无阻塞；偏差 3 项（见「偏差记账」）。

## 门禁判定（8 道，按序 fail-closed）

| # | 门 | 结果 | 明细 / 证据 |
|---|----|------|-------------|
| 1 | 执行入口 | 过 | `git rev-parse --abbrev-ref HEAD` = `feature/closeout-chain-hardening`（非 master） |
| 2 | 改动门槛 | 过 | 相对 master 86 文件；工作树未提交 / 未跟踪 = 0 |
| 3 | change 完整性 | 过（**人判**） | surface 29/29 · refactor 19/19 · reclaim 19/27 · prevention 13/18 → `incomplete` 13 条**经人判接受**（门槛项留 master 侧：真实删除演练需授权、入口测试需推送后目标机、台账单写者在 master 侧） |
| 4 | 迭代↔change 双向一致 | 过 | `iteration_binding.status = ok`（orphans `[]` / undeclared `[]`） |
| 5 | 迭代三件套齐备 | 过 | `docs_triad = {requirements: ok, design: ok, test-plan: ok, cross_refs: ok}` |
| 6 | 计划表态装配 | 过 | `test-stances` 段解析成功：`unit=needed / systest=not_needed（理由：零工作负载、无服务端行为变化）/ e2e=needed` |
| 7 | 本地镜像同步 | 过（不适用） | `local_copy_sync.py` → `mirrored: 0`（改动已在过程中逐段同步；`check_skill_copy_sync.py` rc=0） |
| 8 | 机器取值自查 | 过（advisory） | `machine_pinning.items = 1`（`closeout-residue-surface/proposal.md:7`，属 `dated` 历史事实形态 → 不提示）；同刻环境快照 `machines/active = 101` |

## 验证闭环步骤（11 步 + 三态结局）

| 步骤 | 结局 | 结果 / 明细 |
|------|------|-------------|
| 1. 固化 | 不适用 | 游离态无；本轮改动已在此前 6 个提交中固化 |
| 2. 同步主干 | 不适用 | `git rev-list --left-right --count master...HEAD` = `0 7`（落后 0，已同步；merge 为 no-op） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | `test-reports/consistency-report.md`：**可复核 CRITICAL 数 0**；13 条未完成任务属「无位置证据」形态、人已判接受 |
| 5. 推送（先推后拉） | 执行 | `feature/closeout-chain-hardening` 已推 origin（首次 push 建 ref）；本步后又在 11 步再推 |
| 6. 检出（供给） | 执行 | 目标机 base clone `fetch` → `worktree add ~/.andops/worktrees/andops/feature/closeout-chain-hardening` @ `075db76e` |
| 7. 单元测试 | 执行 | ensure-ready（`check --env test --json` rc=0）→ `test --layer unit --async`（`andops-unit-andops-2028b726` / `andops-unit-cli-2028b726`）→ `wait` → `collect`：**andops 491 passed / 0 failed；cli 通过** |
| 8. 构建 / 部署 | 执行 | `build`（零工作负载幂等成功、零镜像）→ `up`（幂等建 `andops-feature-closeout-chain-hardening` ns） |
| 9. 系统内 / 端到端 | 执行 / 豁免 | e2e：`test --layer e2e`（同步，[禁止] async）全动词演练 build→up→check→smoke→recycle×2→**entry-contract**，**rc=0**；systest：计划豁免（`not_needed`） |
| 9b. 静态检查 | 执行 | `test --layer static` → shell-syntax rc=0（Job `andops-static-shell-syntax-1794824101`） |
| 10. 证据 | 执行 | 分层证据落 `test-reports/latest/{unit,e2e,checks}/`；原始件回传 `test-reports/runs/`（3 个 run 目录）；回传验收 ①文件名集合相等 ②逐件 blob 相等 ③目标机工作树清空（count 0） |
| 11. 提交推送 | 执行 | 验证产物提交（4 个 `docs(qualify)` 提交）→ 推送 |

### 关键证据指纹

- `code_fingerprint`（三层一致）：`7e2ea25f…`（64 位全值见各 summary.json）
- unit/andops：`counts = {cases: 491, passed: 491, failed: 0, errors: 0, skipped: 0}`，`carrier=shared-runner`
- unit/cli：`counts = {cases: 117, passed: 115, failed: 0, errors: 0, skipped: 2}`（2 例为 Windows 专用卷/盘符用例，skip 理由为文本，`invalid_skips=0`）
- e2e：`status=pass`，`counts = {cases: 1, passed: 1, failed: 0, errors: 0, skipped: 0, not_executed: 0}`（套件级按 1 例，口径行已落 `report.md`）
- checks/shell-syntax：`pass`

## 阶段耗时与目标

| 阶段 | 实测 | 目标 |
|------|------|------|
| ensure-ready + 供给 | < 2 min | 无硬目标 |
| unit（两个被测单位，异步 + 轮询） | ≈ 3 min（含 118s 等待心跳） | 无硬目标 |
| build / up | < 10 s | 入口幂等 |
| e2e 全动词演练 | ≈ 8 min（含 6 次入口子调用 + entry-contract） | 无硬目标 |
| static（shell-syntax） | ≈ 1 min | 无硬目标 |

## 偏差记账

1. **change 完整性 13 条未完成，经人判接受**：门槛项按用户裁决留到 master 侧一轮（真实删除演练 5.2/5.3/9.2 需 master 入口 + 逐对象授权；入口测试 6.1/6.2/7.1/4.2/4.3/6.1/6.2 需目标机运行级；台账 9.4/6.3 归 master 侧与三件套下游）。**不作为「实现完成」记录**，已在 `consistency-report.md` 与 tasks 行内加注留痕。
2. **e2e 未按 `--async` 执行**：入口明确「e2e 演练 [禁止] `--async`（整项目一份语义保持同步）」，故同步执行；长动作异步义务对 e2e 让位于入口自身约束。
3. **`check_norms` 参数口径更正**：正确形态为 `check_norms.py .`（仓库根）；以 `norms` 作参数会产生 20 项「文件缺失」假红。本报告所有守卫结论以 `.` 形态为准。
4. **`iteration_binding` 首轮违规已修**：迭代 README 的 `**change 清单**` 原用中文顿号分隔，引擎 `re.split(r"[,，]")` 不按顿号拆分 → 全部被判「孤儿 + 声明没做」；改英文逗号后 `ok`。
5. **目标机证据副本已按通道 2 清理**：回传后以白名单 `git clean -fd -- <test-reports/latest|runs>` 清副本（路径集来自逐件取证、证据已入库可还原、零 `--force`），清理后工作树 `status` 为空——这是「证据不入工作树」判据的首次实证，也是通道 2 的首次真实演练。

## 实施发现（含去向，供 master 侧登记）

诊断 evidence_shape 根因与重跑的过程中暴露三个**真实缺陷**（均非本迭代声明范围，不修不闭合）：

| # | 缺陷 | 证据（可复核） | 后果 | 去向 |
|---|------|---------------|------|------|
| G1 | **目标机共享 worktree 被并发改动（含 `reset --hard`）→ 在跑 Job 读不一致树 → 卡死且不报错** | `andops-unit-andops-e187e85d`：`startTime=2026-11-16T10:40:51Z`、`activeDeadlineSeconds=3600`、pod 1/1 Running 46 分钟仍未完成；其 `hostPath` 指向 `~/.andops/worktrees/andops/feature/closeout-chain-hardening`，而该目录在 Job 运行期间被 `git reset --hard 79699e51` 替换 | 本机 load 冲到 113、SSH 连接被重置、测试无效却**没有任何错误信号**（只能从 `counts` 空/超时反推） | 承接 change（拟）：目标机 Job 与 worktree 变更的互斥或快照；与 F-43（T2 共享树干扰）同源，可合并 |
| G2 | **同名 Job 已存在时 `test --async` 静默返回旧句柄**，不报「已存在 / 不可复用」 | 19:30 重跑提交返回句柄 `andops-unit-andops-e187e85d`（与 18:40 的卡死 Job 同名）；`kubectl get jobs` 仍只有旧的一个（0/1） | 误以为提交成功，实际在等一个死 Job；`wait` 表现为超长无终态 | 承接 change（拟）：提交前探测同名 Job 终态，非终态即 [必须] 显式报「不可复用（原因）」 |
| G3 | **F-36 防护（本轮 R-10 实现）只判「ns 含 Running pod」，无 deadline / 时长感知** | `bash deploy.sh recycle --env test --branch feature/closeout-chain-hardening` → 「不应删（目标 ns 含运行中 pod，拒收回：…）」；其时该 ns 内的 Running pod 全是卡死实例 | 僵尸 pod 清不掉，只能等 `activeDeadlineSeconds`（3600s）到期自清；回收通道在该场景下**不可用** | 承接 change（拟）：防护增「pod age > activeDeadline / Job 非终态且超期 → 允许回收并在报告记因」；F-36 的判据需从「有无 Running」扩为「有无**健康** Running」 |

> 三条均属**入口 / 机器域**缺陷，不在本迭代四个 change 的声明范围；本迭代只如实记录并给出去向，不顺手扩大 scope 去改（改 `deploy.sh` 的回收语义会再次变更指纹、且需要集群侧验证）。

## 三件套语义对齐结论（AI 判定）

| 链 | 覆盖 | 结论 | 依据 |
|---|---|---|---|
| R-1 … R-13 → D1 … D17 → needed 层通过标准 | 全覆盖 | 对齐 | 每条 R 在 `design.md` 有对应决策（R-1→D1/D2/D12、R-2→D4、R-3→D5、R-4→D7、R-5→D8、R-6→D9、R-7/R-8→D10/D11、R-9→D13、R-10→D14、R-11→D15、R-12→D16、R-13→D17）；needed 层（unit / e2e）的通过标准在 `test-plan.md`「通过标准」逐条可判定，且 unit 的覆盖映射（用例 ↔ 需求）已列出 |

## 内容面审计

- 路由取值：迭代页脚 `**内容面**：norm` → 调 `and-norm-audit`（八维度）
- 报告：`test-reports/norm-audit.md`（findings 逐条带位置 + 统一去向）
- 结论摘要：**可复核 CRITICAL 数 0**；八维度无 CRITICAL（无第二份安全地板 / SKILL 无跨 skill 重复正文残留 / 三通道与四项核查自洽 三项重点全过）；4 WARNING + 4 SUGGESTION 已记录，**统一处置为「转入下轮」**——原因：它们全部落在 `skills/_shared/references/` 或 `norms/`，均**不在** `code_fingerprint` 排除面，提交即改变指纹并使本轮三层证据失效。
- 五检查器 rc：`check_norms . ` 0 / `check_contracts` 0 / `check_skill_contracts` 0 / `check_docs` 0 / `check_no_action_verbs` 0

## 评估器结论（and-feature-assess）

| gate | status | 来源 |
|------|--------|------|
| `triad_chain` | pass | requirements R-1..R-13 × design D1..D17 × test-plan 通过标准，链无缺口 |
| `evidence_shape` | **fail** | `latest/e2e/summary.json:8-13`（计数五桶全 `null`、`report.md` 渲染 `None`、无口径标注）；`latest/unit/cli/summary.json:12` + `runs/20261116-180653-2028b72/unit/cli/junit.xml`（`<skipped message="true"/>` 无真实理由 → `invalid_skips=2`） |
| `task_judgment` | pass | `consistency-report.md` 13 条未完成经人判接受（门槛项归属 master 侧） |
| `content_face` | pass（本轮已落盘） | 本报告「内容面审计」节 + `test-reports/norm-audit.md`（评估时点为 `unknown`，现已补齐） |
| `waiver` | pass | `test-plan.md` 的 `test-stances`：`systest=not_needed` 带非空 reason，与执行面一致 |
| `docs_triad` | pass | 四项全 ok |

- `recommended_disposition`：**block**（触发条件 `evidence_shape=fail`）
- 可复核 CRITICAL 数：**2**（上表两条 `evidence_shape` 命中，均带 `<file>:<lines>`）
- 原始 `recommended_disposition`：**block**（`evidence_shape=fail`）
- **人工裁决（waiver）**：用户于 2026-11-16 会话内裁定 **放行**（记录见下），故本 skill 的 `allowed` 计算结果为 **true（经人判覆盖）**，留痕不隐藏。

### evidence_shape 两条：**根因已修复，证据已重取**（原 waiver 已撤回）

首次取证时 `evidence_shape` 判 fail（e2e 计数全 `null` / cli skipped 理由为空）。当时记了 waiver 转下轮；随后确认「无论如何都要重跑」（`lifecycle.json` 使指纹变更），waiver 的前提不再成立，遂**改为修根因**：

| 项 | 修法 | 落点 |
|----|------|------|
| F1 e2e 计数 | e2e 的 `evidence_emit` 传套件级 counts（`cases=1`，pass/fail 二态）；口径注记由仅 `systest` 扩为 `systest\|e2e` | `deploy/deploy.sh`（e2e 分支 + `evidence_emit` 的 note 段） |
| F2 skipped 理由 | ① 测试侧：两处 `{ skip: process.platform !== "win32" }` 改为带理由字符串；② 解析侧：`derive_verdict` 的 junit 解析增 `invalid`（`message` 为 `""`/`"true"`/`"false"` 视为无理由 → `invalid_skips>0` 即判 fail） | `cli/test/{cli,paths}.test.mjs`、`deploy/deploy.sh`（derive_verdict） |

**重跑结果（指纹 `7e2ea25f`）**：unit/andops pass（491/491）、unit/cli pass（117 例 / 115 passed / 2 skipped 且理由为文本）、e2e pass（`cases=1 passed=1`，含 entry-contract）、static pass（shell-syntax）；契约套件 `pass=205 fail=0`。

**过程中修出的二次回归**：首版 `invalid` 只在 junit 分支赋值，`systest` 路径未定义 → `set -u` 下判定链炸、契约套件 `(13-f)` 组 5 项回归（200/5）。已在 `derive_verdict` 的 `local` 声明处补 `invalid=0` 覆盖两条路径，复跑 `pass=205 fail=0`。



| 项 | 内容 |
|----|------|
| 豁免对象 | `evidence_shape` 的 F1（e2e 计数五桶 `null` + 无口径标注）与 F2（unit/cli 两个 skipped 用例理由为空 → `invalid_skips=2`） |
| 理由 | 两项均**非本迭代引入**：F1 根因在入口 `deploy.sh` 的 e2e 证据生成分支（从未填 `counts`）；F2 根因在 junit→summary 的 skipped 理由透传与既有 `cli/test/*.mjs` 的跳过标记写法。修任一项都要改 `deploy.sh` 或 `cli/`（均**不在** `code_fingerprint` 排除面）→ 提交即改变指纹、三层证据全部失效并须整套重跑；且改动面超出本迭代四个 change 的声明范围 |
| 确认人 | 用户（本会话内显式裁决） |
| 时间 | 2026-11-16 |
| 去向 | 下一轮：① `deploy.sh` e2e `evidence_emit` 补 `counts`（套件级按 1 例）与 report 计数口径行；② `junit → summary.json` 的 skipped 理由透传（空理由须记 `invalid_skips` 并使该证据 `fail`）；③ 既有两个 cli 跳过用例补真实理由 |
| 边界 | 本 waiver **不放宽安全红线**，也不改变「可复核 CRITICAL 数 = 2」这一事实记录；它只表示「该两条 CRITICAL 经人判不阻断本轮推送」 |

## 图例

- M = 不适用（本报告执行入口为 feature worktree）
- 证据根 = `dev-notes/feature/2026.11.16-closeout-chain-hardening/test-reports/`
- 目标机工作树 = `~/.andops/worktrees/andops/feature/closeout-chain-hardening`

**最后更新**：2026-11-16
**版本**：0.1
