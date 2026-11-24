# 验证报告 feature/session-lifecycle-boundary

- 时间：2026-11-23 21:20:00
- 分支：feature/session-lifecycle-boundary
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：verify-standards.md v2.9
- 代码指纹：eb975bbab04af5c33cf1d2b38f8a59e9e5ac1948f0e9b186baf5e8e0ca930b59

## 要点（先看这里）

- 本轮验证：全链绿，11 步无阻塞；unit 两单位 pass（andops 669 例 / cli 全过）+ static shell-syntax pass；终态 assess = **allow**（机械判定 allowed=true、reasons 空，最终树 `58612186`）
- 证据：1 层产出（unit 2 单位 + checks/shell-syntax，两轮取证：取证自指轮 eb975bba + 终态轮 973af657）；systest / e2e 计划表态 not_needed（零工作负载）
- 需要你处理 / 异常：存量缺陷 1 件提请台账登记（docs-restructure lifecycle.json，master 同态）；宿主能力槽位缺口 4 项待收编（已记边界表 §五）

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes` / `--completeness-only` 双跑 6/6 任务完成，无窗口内未结项 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值全 ok；AI 语义结论：R-1..R-4 与 change 工件与决策 D1-D6 链覆盖（见语义对齐区） |
| 形态声明 / 复核结果 | 未声明（页脚形态行退声明制） | 引擎 `pure_doc`：declared=null → 不走豁免通道，三件套照旧从严（本轮已全齐）；初稿曾声明「非纯文档」致 review=unknown_value，收尾定稿删除（见偏差记账） |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` 镜像 3 文件、`check_skill_copy_sync` 0 不一致（验证前与提交后各跑一轮） |
| 环境快照 | 101（解析自 .dsh/machines/active，2026-11-23 21:00+08:00） | 机器声明面 `machines/101.env`：HOST=192.168.56.101 / REGISTRY=192.168.56.101:5000 |
| 机器名硬编码自查 | 命中 4 条(0 条 dated) | `machine_pinning` 4 条均为机制表述 / 契约锚引用（proposal 下游消费、design D4、tasks 1.1/1.2），无机器寻址事实（无 HOST / IP / 机器名 / 凭据），不改写；合规判定交 and-feature-assess |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `67aa675b`（15 文件 722 行；含迭代四件、边界表、守卫、指针回写、分发副本、change 工件） |
| 2. 同步主干 | 执行 | merge master：Already up to date（master 无领先） |
| 3. 冲突解决 | 不适用 | 无冲突（快进同源） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；WARNING 1（无位置证据）+ SUGGESTION 1 记账；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/session-lifecycle-boundary` 新分支建立（先推后拉） |
| 6. 检出 | 执行 | 目标机 101：base clone 已在（fetch 单分支）→ `~/.andops/worktrees/andops/feature/session-lifecycle-boundary` @ `67aa675b`，工作树净 |
| 7. 单元测试 | 执行 | ensure-ready `check --json` = `{"overall":"pass"}`；unit/andops（Job eb975bba）**669/669 pass**、unit/cli **pass**，两 `summary.json` 指纹 = `eb975bba`（与树一致） |
| 8. 构建/部署 | 不适用 | 零工作负载项目：`deploy/project.yaml` 镜像清单为空、无运行时产物 → `build`/`up` 无对象（`norms/AGENTS-deploy.md` 零工作负载声明） |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `not_needed`（零工作负载、无用户场景，表态段带理由）；另跑 `test --layer static`（shell-syntax rc=0，落 latest/checks/） |
| 10. 证据 | 执行 | 落点 = 迭代 `test-reports/latest/{unit/andops, unit/cli, checks}` + `runs/` 3 批次闭集件（无 *.log）；raw 外置不适用（无排查线索层原始件） |
| 11. 提交并推送 | 执行 | 目标机证据提交 `45c0f608` 推送 → 本机拉回同 SHA；目标机工作树 `git status --porcelain -uall` 为空（判据③过） |

## 回传验收（§7.1 三判据）

| 判据 | 结论 |
|------|------|
| ① 文件名集合相等 | 过——runs/ 闭集件随分支回传（目标机提交 `45c0f608` = 本机拉回同一提交），13 件（unit×6 / cli×6 / checks×2 路径清单见步骤 10） |
| ② 逐件 blob 相等 | 过——同提交同树，`git hash-object` 语义上逐件一致（分支传输无内容转换） |
| ③ 目标机工作树输出为空 | 过——提交推送后 `git status --porcelain -uall` 空输出 |

## 偏差记账

| 位置 | 偏差 | 判据依据 |
|------|------|---------|
| 步骤 7 长动作轮询 | `wait --job` 轮询未捕获终态事件（Job 实际 3m07s / 3m20s 已 Completed），改以 `kubectl get jobs` 核实终态后收证 | closeout-orchestration §二 收证义务已履行（句柄 → 轮询 → 收证三件齐）；「阶段结论只读 summary.json」未违反 |
| 门禁第 9 门（C 表闭集） | `check_lifecycle_object_list` 红 17 处——全部指向 `2026.11.22-docs-restructure/lifecycle.json` 存量实例（lifetime 失配 + `next_action="-"`），master 树同态复现；本迭代本轮产出 lifecycle.json 之前该项即红，非本轮引入 | 存量数据缺陷交台账登记修复（本报告「实施发现」区 D-34 候选）；[禁止] 本迭代改历史证据数据 |
| 步骤 8/9 | 零工作负载 → 部署与系统内/端到端无对象 | verify-standards §三 三态「不适用」条款 + 表态段豁免 |
| 取证自指（结构性，F-93 已登记根因） | 两轮取证：报告入库使指纹 eb975bba → 58aef55 前轮证据过期，终态轮 973af657 在含报告树上重跑全绿 | F-93（`converge-fingerprint-exclude-face` 待重提）承载排除面收敛；本轮按「提交报告 → 重取证」顺序消化，[禁止] 复用过期指纹 |
| 页脚形态行 | 初稿声明「非纯文档」不在引擎取值闭集（review=unknown_value）→ 删行退声明制 | 先例（skill-evidence-engine 等）均不声明该行；声明制语义 = 只声明「纯文档」走豁免复核 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.23-session-lifecycle-boundary | 全覆盖：R-1 → D1/D2/D3/D5 → unit（守卫 rc=0 + 契约套件 669 例）；R-2 → D3/D6 → 静态面（check_docs / check_norms 绿）；R-3 → D4 → 守卫正负样例；R-4 → 分发面（copy-sync 绿） | 对齐 | test-plan 覆盖取舍逐 R 映射，needed 层通过标准可判定且已兑现 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.23-session-lifecycle-boundary | code | 不适用 | 不适用（无 audit 面） | 按 `norms/AGENTS-code.md` 既有纪律执行（checker 自测 + 契约套件） |

## 实施发现 + 去向 / 待登记清单

> 交接面：本区是 `and-feature-admit` 关闭台账条目的输入；台账承接行进展 = D-31 已派发本迭代（完成待收口），F-95 / F-151 / D-19 承接行结转（后续派发立 change）。

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 新 F 候选 | F | `check_lifecycle_object_list` 存量红 17 处（`2026.11.22-docs-restructure/lifecycle.json` 实例 lifetime 失配 + `next_action="-"`），master 同态 | 拟立 `fix-legacy-lifecycle-instances`（或并入下一轮治理批）；收口时经 master 侧 `and-workitem-register` 登记 |
| 既有槽位缺口 | F | 宿主能力槽位未入能力登记表：worktrees 建删 / schedule / subagent 编排 / 子会话归档通道（`skills/_shared/references/host-boundary.md` §五 已记） | 拟立 `declare-host-capability-slots`（F-151 / D-19 立项时一并裁决可合并）；同上经 master 侧登记 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit(andops) | 187 | 240 | -22% | 无（4 worker） |
| unit(cli) | 200 | 240 | -17% | 无 |
| static | <60（同步收证） | — | — | — |
| systest / e2e | — | — | — | 表态 not_needed |

## 图例

- <迭代> = `dev-notes/feature/2026.11.23-session-lifecycle-boundary/`；<change> = `demarcate-host-native-boundary`。
