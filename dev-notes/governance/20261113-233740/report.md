# 集成收口报告 20261113-233740

- 时间：2026-11-13 23:37:40
- 应用：andops
- 执行入口：M（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md 2.9

## 要点（先看这里）

- 本轮合并：2 个分支（add-ghcr-mirror-acceleration / closeout-chain-gaps，承载 3 个 change）；未合并：2 个（machine-pinning-guard / retire-fallback-evidence-face）
- 归档：3 个 change；收口提交 / 发布：T1 与 T2 证据均已提交并推送
- 集成验证：unit / static / systest 全绿（指纹 10f129f1）；e2e 中止（contract 步在显式 EV_ROOT 下挂起，F-46）——需人工跟进
- 需要你处理 / 异常：两个未合并对象回 qualify 重验；115 add-ghcr ns 残留交 and-feature-discard 丙档；并发收口遗留 F-27 台账重复已更正（F-44）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-ghcr-mirror-acceleration | 2026.11.13-add-ghcr-mirror-acceleration | add-ghcr-mirror-acceleration | unit=needed / systest=not_needed / e2e=not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons 空；评估器 disposition=allow） | 已合并(--no-ff, 3219630c，形态 ok) | 成功（随 T1 收口推送） |
| closeout-chain-gaps | 2026.11.13-closeout-chain-gaps | closeout-chain-gaps + guard-update-host-targets | unit=needed / systest=needed / e2e=not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons 空；评估器 disposition=allow） | 已合并(--no-ff, 9cfae8a6，形态 ok) | 成功（随 T1 收口推送） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ 迭代 ↔ change 双向一致（`iteration_binding` 判定块，判据见 AGENTS-openspec.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断。
- 判定取值：add-ghcr `per_layer` unit=pass / systest=skipped / e2e=skipped，`per_check` shell-syntax=pass，证据指纹 669ba2fb；closeout `per_layer` unit=pass / systest=pass / e2e=skipped，`per_check` shell-syntax=pass，证据指纹 557c8545。两者 `task_completeness` 均 complete（10/10、22/22；guard-update-host-targets 16/16）。
- `worktree_merge_form.py`：两分支 precheck 均 `pending`；postmerge 均 `ok`（add-ghcr 3219630c、closeout 9cfae8a6）。
- 合并时点 master：3032f9fa（并发收口 20261113-231612 的 T1 结果）；本 skill 在**任何副作用前**已校验合并形态。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-add-ghcr-mirror-acceleration | 全覆盖：R-1 → D1/D7 → unit 通过标准（proxy.conf 落盘 + daemon Environment 加载 + fallback 实拉 1.8s 留档）；R-2 → D3 → unit 通过标准（proxy-no-proxy-invariant 静态断言）；R-3 → D4/D5 → 文件存在性判据（115.env 注释段 + design D3/D7） | 对齐 | 准入时刻重判：requirements / design / test-plan 三层互引无缺口，systest / e2e 豁免由表态段承载（理由非空） |
| 2026.11.13-closeout-chain-gaps | 全覆盖：R-1 → D1/D2/D4 → unit/systest 通过标准（local 派发形态 + 四件证据 + 载体声明回退）；R-2 → D3 → unit 通过标准（证据指纹 vs 引擎现算）；R-3 → D4 → 计划通过标准（async 组合 fail-closed 断言） | 对齐 | 准入时刻重判：两 change 均在迭代清单内；技术决策逐条覆盖 R 项；散文表与表态段对 systest 表述不一致（表态段 needed 从严执行，散文表不参与激活判定，记实施发现） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-ghcr-mirror-acceleration | 过（unit needed；systest/e2e 豁免） | 已归档（archive/2026-11-13-add-ghcr-mirror-acceleration） | 不适用（skip_specs: true，本仓无 specs） | 是（T1 结构提交 cf777b3e） |
| closeout-chain-gaps | 过（unit/systest needed；e2e 豁免） | 已归档（archive/2026-11-13-closeout-chain-gaps） | 不适用（skip_specs: true） | 是（T1 结构提交 cf777b3e） |
| guard-update-host-targets | 过（随 closeout 分支同树；unit/systest 证据同指纹） | 已归档（archive/2026-11-13-guard-update-host-targets） | 不适用（skip_specs: true） | 是（T1 结构提交 cf777b3e） |

- 归档在合并之后执行；归档资格复判：三分支均已合并 master（本轮 merge_sha 如上），三个 change 任务均 complete（22/22、22/22、16/16），归档组任务由 `openspec archive` 通过即达成。
- 归档前后均以 `feature` 尖端 SHA 跑 `worktree_merge_form.py`：`already_merged`（3219630c / 9cfae8a6 / 9cfae8a6），形态 ok 后归档。
- 归档锁：并发收口 20261113-231612 遗留 `openspec/changes/archive/.openspec-archive.lock`（其 pid 已退出、无 archive 进程运行），按工具报因「无 archive 进程时移除 stale claim」删除后归档成功。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: add-ghcr-mirror-acceleration + closeout-chain-gaps 收口（归档 3 change + 技能副本同步）` | 成功 | T1 结构提交：归档产物 + 新增守卫测试的 `.dsh` 副本随此提交入库（cf777b3e） |
| M | `docs(admit): 集成收口报告骨架 20261113-233740` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加（8305d880） |
| M | `docs(admit): T2 集成验证证据与报告填实 20261113-233740` | 成功 | T2 证据提交：evidence/ 回传 + 本报告填空（只追加） |
| M | `fix(ledger): F-27 关闭行移出开放表（修 985ec3d8 遗留重复）+ F-44/F-45 登记` | 成功 | 更正提交：并发收口遗留台账重复（e71bc79e） |
| M | `fix(ledger): 登记 F-46（e2e contract 步继承显式 EV_ROOT 致 T2 e2e 必 fail）` | 成功 | 更正提交：F-46 登记（17617454） |

- 收口判定：提交仅限本次运行产物（归档产物 + 守卫测试副本 + 报告骨架）；HEAD 领先 origin/master → 发布；两者解耦，in-progress change（add-dsh-state-reader）不门控。
- 未纳入本次提交：`.dsh/.andops-manifest.json`（CLI 生成物，工作区既有改动，owner=andops-cli）与 `norms/business/.andops-norms.json`（CLI 生成空锁）；均非本次运行产物，记「异常」备查。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 幂等成功（零镜像清单）+ `up` 建 ns `andops-master`；T2 使用隔离 detached worktree `master-t2-233740`（F-38 复发回避，见异常） |
| unit | 已执行 | unit/andops 417/417 pass + unit/cli 115/117（2 skipped、0 failed）pass；static `shell-syntax` rc=0；指纹 `10f129f1` |
| integration（系统内） | 已执行 | systest/andops 29/29 pass；指纹 `10f129f1` |
| e2e | 未执行(中止) | entry-contract 步在显式 EV_ROOT 下挂起 >50 分钟（F-46），进程已终止、contract ns 已回收；最终树无 e2e 证据 |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行（见 integration-standards.md §九）；失败不阻断收口，仅出报告驱动新迭代。
- T2 追加注记（2026-11-14 01:30）：「一轮一目录」实证成立——unit / static / systest 全部经显式 `EV_ROOT=dev-notes/governance/20261113-233740/evidence`、`EV_LATEST=.` 落同一档案袋，指纹统一 `10f129f1`；`runs/` 原始件同目录回传入库。
- 取证树演进（如实记账）：首轮在 8305d880（指纹 aa43946a）取证后，并发收口 T2 证据提交 985ec3d8 改动 `dev-notes/issues.md` 使树变；其后 985ec3d8 / bc681f9a 两轮证据（含 F-27 台账重复导致的 unit fail 现场）保留在 `runs/` 历史，**最终以 17617454 树（指纹 10f129f1）为准**，`latest/` 只含该树证据。
- e2e 失败非代码回归证据：无 `EV_ROOT` 单跑 `deploy/tests/entry-contract.test.sh` 为 200/200 pass；显式 `EV_ROOT` 被 `deploy/deploy.sh:1272` 的 contract 步继承，破坏其默认落点断言（F-46 已登记，含本轮实测的「挂起 + 覆盖同目录 unit 证据」后果）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/machine-pinning-guard | 2026.11.13-machine-pinning-guard | add-machine-pinning-guard + align-machine-active-format | unit=needed / systest=needed / e2e=not_needed | unit/andops 证据缺失（承诺未兑现，指纹 1e683eb）；systest/andops 证据缺失；checks/shell-syntax 指纹过期 |
| feature/retire-fallback-evidence-face | （无迭代） | retire-fallback-evidence-face | 全层 needed（无计划 = 未表态） | 孤儿 change（携带但未被任何迭代清单声明，fail-closed）；无迭代声明；测试计划缺失；unit/systest/e2e 证据缺失（指纹 c693ff5）；checks/shell-syntax 指纹过期 |

- machine-pinning-guard 重验指引（`reverify` 透传，[禁止] 手工转录）：`expected_fingerprint=1e683eb70f201b9da54a2bd23495b847622bf19dd7a1c17ed42baae572cf3d64`；`needed_layers` unit=[andops, cli] / systest=[andops]；`machine_pointer=101`；`master_ahead_commits=21`。
- retire-fallback-evidence-face 重验指引（`reverify` 透传）：`expected_fingerprint=c693ff53e9ee72adcdb557f948a368e3279d0e171301b01dc9887a80d0726d4b`；`needed_layers` unit=[andops, cli] / systest=[andops] / e2e=null；`machine_pointer=101`；`master_ahead_commits=21`；且 `iteration_binding.status=violated`（orphans=[retire-fallback-evidence-face]）、`iteration_status=missing`——回 qualify 先补迭代声明与三件套。
- git 状态类（未推送 / 未提交工作 / 游离）由各 skill 的固化链自愈，不列为未合并原因。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.13-add-ghcr-mirror-acceleration | code | （无审计路由，F-14 既有缺口） | 不适用（code 面按路由无审计 skill；单元/静态证据承担） | — |
| 2026.11.13-closeout-chain-gaps | code | （无审计路由，F-14 既有缺口） | 不适用（同上；unit/systest/静态证据承担） | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 并发收口 | 运行中检测到并发 admit 20261113-231612（23:16 合并 fix-ev-root-clobber-in-verb-test、23:23 完成 T1 并推送 3032f9fa）；本 skill 等待其 T1 收敛后再动 master，未复用其报告，未改写其产物 |
| 变更归档 | 并发收口遗留 stale `openspec/changes/archive/.openspec-archive.lock`（claim pid 12908 已退出、无 archive 进程）——按 openspec 报因指引移除后归档成功，未绕过检查 |
| 收口提交范围 | `.dsh/.andops-manifest.json`（既有工作区改动，含 and-feature-assess / and-workitem-ledger 登记）与 `norms/business/.andops-norms.json`（untracked 空锁）为 CLI 生成物，非本次运行产物，未纳入提交；owner=andops-cli，不阻断收口 |
| 目标机 worktree | 101 现有 master worktree 因未跟踪证据（`20261113-231612/evidence/` 等）无法 `merge --ff-only`（F-38 复发）；T2 改用 `~/.andops/worktrees/andops/master-t2-233740`（detached 于最终树，F-43 隔离方向），用完经 git `worktree remove` 回收，未删任何未跟踪文件 |
| 并发收口遗留 | 985ec3d8 关闭 F-27 时把关闭行留在开放表，`check_issue_ledger` 判重、master unit `test_repo_ledger_passes` 红（416/417）；本轮按 openspec 报因移出开放表并复跑转绿，登记 F-44 |
| e2e 中止 | 显式 `EV_ROOT` 泄漏进 entry-contract：用例挂起 >50 分钟并覆盖同目录 unit 证据；终止进程（pid 1493358 等）、回收 `andops-contract-guard-1794586939`，重跑 unit/static/systest 恢复；根因登记 F-46，[禁止] 本轮改代码 |
| 回收残留 | 115 的 `andops-feature-add-ghcr-mirror-acceleration` ns 无法经 active=101 入口回收（已不存在=1）；目标机工作树已经 115 git 删除；ns 残留交 and-feature-discard 丙档（显式 `--ns`） |
| 存量残留 | 101 上历史 `andops-contract-guard-1794584246` / `-1794585707` ns（前轮契约测试，Job 终态）不属本轮对象，记存量，交 discard 对账 |
| 实施发现 | closeout `test-plan.md` 散文表把 systest 写「否」与表态段 `needed` 冲突（F-45）；T2 证据提交后未复跑门禁致台账重复（F-44）；e2e contract 步继承 EV_ROOT（F-46）——均已在台账登记并给去向 |

> 更正（T2，2026-11-14 01:38）：上表「并发收口」行的「未改写其产物」应读作**未改写其报告与证据产物**；其 `dev-notes/issues.md` 的 F-27 关闭行重复已按 F-44 更正并留痕，不属改写他人裁定。

## 图例

- 短把手：M = D:\code\andops（master worktree）。
