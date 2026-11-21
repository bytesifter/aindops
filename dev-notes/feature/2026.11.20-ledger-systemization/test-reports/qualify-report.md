# 验证报告：ledger-systemization（台账系统化裁决批）

- 分支：feature/ledger-systemization @ 2acb01ab（+ 本报告提交）
- profile：delivery
- 承接 change：ledger-event-store（10/10）· ledger-query-dispatch（11/11）· repo-volume-budget（11/13）

## 要点（先看这里）

- unit 双载体 pass（andops 563/563、cli，指纹 aefd85f）；投影对拍守卫激活后三 change 全链 checker 绿。
- 门 5 交人判放行：三个历史/已合并迭代被引擎多迭代判定误判三件套（F-108 实现面实例，人确认 2026-11-21）——本迭代三件套齐备。
- master 侧并发直编台账（组 B 派发 + D-28 登记）已事件化补录 7 事件（merge-reconcile），对拍恢复绿——过渡期裂缝的现场实例。

## 门禁判定

| 门 | 结果 | 事实 |
|---|---|---|
| 1 执行入口 | ok | feature/ledger-systemization 非 master |
| 2 改动门槛 | ok | 引擎 / 迁移 / 接线 / 工件多提交 |
| 3 change 完整性 | 人判放行 | event-store 10/10、query-dispatch 11/11 complete；volume-budget 11/13——余 4.4（reclaim 归档基线）/ 5.2（下一治理轮）为显式外部触发点依赖，非 apply 未完成 |
| 4 迭代↔change 绑定 | ok | 引擎 iteration_binding ok，携带三件全被页脚声明 |
| 5 三件套 | 人判放行 | 本迭代三件套齐备 cross_refs ok；9 reasons 中 8 条来自考古/已合并迭代误扩面（F-108 实例），判据 §1.8 优先（2026-11-21 人确认） |
| 6 计划表态 | ok | unit=needed / systest=not_needed（零工作负载）/ e2e=not_needed（环境层无对象），2026-11-21 人确认 |
| 7 镜像同步 | ok | local_copy_sync mirrored=19（skills/ → .dsh/skills） |
| 8 机器取值自查 | ok | machine_pinning 空集；machines/active=101 快照本报告留痕 |

## 验证闭环步骤

| # | 步骤 | 结局 | 结果 / 证据 |
|---|---|---|---|
| 1 | 固化 | 执行 | 批次提交 af2eec39..2bbc44f2 + 准出产物 |
| 2 | 同步主干 | 执行 | merge master（3dcb3bea→656bc6c9）冲突 1 处版本行机械解 + 台账 7 事件补录（dea46a6e） |
| 3 | 冲突解决 | 执行 | backlog 版本行 e147 投影语义；无业务冲突 |
| 4 | 一致性核对 | 执行 | `openspec validate --changes`：3 passed 0 failed（报告本文件即核对记录载体） |
| 5 | 推送 | 执行 | feature/ledger-systemization → origin（多轮 push 成功） |
| 6 | 目标机检出 | 执行 | base clone + worktree add @ 2acb01ab（101 机） |
| 7 | unit | 执行 | 入口 `test --layer unit`：andops pass 563/563 + cli pass（指纹 aefd85f） |
| 8 | build/up | 不适用 | 本仓零工作负载（deploy/ 空镜像清单），无构建对象 |
| 9 | systest/e2e | 不适用 | 表态 not_needed；环境层 `not_executed`（零工作负载，无运行时对象） |
| 10 | 证据 | 执行 | unit 证据 + runs 闭集 6 件回传（①集合相等 ②逐件哈希相等 ③目标机 status=0 净空）+ 本报告 |
| 11 | 提交推送 | 执行 | 验证产物随分支提交推送 |

### 收证回传清单

- 回传文件数：unit 4 件（latest/unit/andops + cli 各 summary.json + report.md）+ runs 闭集 6 件（junit.xml / rc.txt / summary.json × 2 载体，无 *.log 符合闭集）。
- 验收：① 集合相等 ✓；② 逐件 sha256 相等 ✓（四对 + runs 六件双端对拍）；③ 目标机 `git status --porcelain -uall` = 0 行（回传后 `git clean` 清副本）✓。

## 阶段耗时与目标

- unit 双 Job 同步执行 < 2 分钟（101 机）；合并与补录 < 5 分钟；无长动作阻塞。

## 偏差记账

- F-91 位序缺陷现场重演：`check --env test --json` 零输出，改 `check --json --env test` 工作——拟立 fix-change 承接（F-91 在册）。
- 门 5 引擎误扩面 + 门 3 外部依赖余项：见门禁判定表（均人判留痕）。
- `git checkout --ours` 误弃 master 侧台账行：已事件化补录修正（D-28 register + 6 dispatch），无内容损失。

## 三件套语义对齐结论（AI 判定）

- requirements 11 项 / design 10 决策 / test-plan 三层表态与 change 工件一一对应；R 编号唯一、互引一致；分层表态 = 人确认原文。

## 内容面审计

| 面 | 范围 | 结论 |
|---|---|---|
| norm | norms/AGENTS-priority.md（D2 指针）、norms/AGENTS-deploy.md（§八红线）、norms/agents-defaults.yaml（volume 段） | `check_norms.py .` rc=0 |
| skill | ledger 引擎 + 6 台账/收口 skill + verify-standards / governance-standards / 模板 | `check_skill_contracts.py` 0 命中；checker/守卫全绿 |

## 实施发现 + 去向 / 待登记清单

1. 引擎多迭代判定把考古/已合并迭代纳入三件套判定（本批 raw 外置正当触碰触发）——去向：F-108（在册 P1 待修，本例为其实现面实证，登记时附本报告指针）。
2. `backlog.md` 仍存一处断表空行（F-120 承接，本批不动）——去向：F-120。
3. `check --json` 位序缺陷再现实测——去向：F-91。
4. 台账承接进展：九行承接本批（D-27/D-26/D-12/D-15/F-68/F-73/F-76/F-119 + 关联 F-117 组）；ledger-event-store / ledger-query-dispatch 全任务完成、repo-volume-budget 余 4.4/5.2 外部触发项；关闭归 admit 归档复核。
5. 待登记：无新编号需求（第 1 条并入 F-108 既有行）。

## 版本记录

- 2026-11-21：初版（qualify delivery 档，三 change 批次准出）。
- 2026-11-21（二轮，准入反馈补齐）：① 同步主干二轮（master 领先 38 提交：skill-input-hardening 批已 admit 合并归档 + F-131 等 11 行新登记 + 十行台账 close 直编）——defaults 冲突机械合（volume+hosts 双段并存）、台账取事件流投影基线 + **事件化补录二轮净 19 事件**（11 register + 8 F close + 2 D close；60b02187 一次误录 37 条冗余 close 由 checker「编号重复」当场抓出并移除——投影对拍守卫再次生效）；② test-plan 补 R-1..R-11 互引（AGENTS-test §3.1）；③ static 层补收（shell-syntax rc=0，runs 20261121-115714-7ebe298）；④ unit 重跑收证（新指纹 7ebe298：andops 637/637 + cli pass）；⑤ 三项验收复跑全绿（目标机 status=0）。⑥ F-108 裁决口径（人判）：存量/考古迭代不追溯三件套（判据 AGENTS-docs.md §1.8 优先），引擎历史层过滤留 F-108 承接 change；⑦ repo-volume-budget 4.4/5.2 裁决按 archive 结转（外部触发点如实保留未勾，结转依据本报告）。实施发现新增：unit Job 构建副作用回写 tracked `cli/dist`（目标机实测，恢复 tracked 态处理；去向 = 待 master 侧登记，建议并入 F-131 或新 F 行）。
- 2026-11-21（三轮，豁免 change 落地）：**引擎历史层过滤实施**（change `exempt-legacy-iterations-from-triad-gate`，提交 8c03eeb1）——`touched_iterations` 按 merge 日期格式排除考古目录（excluded_iterations 留痕），**终判 allowed=True / reasons=0**（docs_triad 全 ok 含 cross_refs、per_layer unit=pass @ 0fac170 639/639、excluded 两考古目录）；S3 失真修正：二轮声称的 test-plan R 互引因提交遗漏 + `checkout -- .` 误伤而丢失，本轮已重做并落库（444ec1b3，fix-on-commit 纪律固化）；考古层自身契约（README「[禁止] 回改 / 无当期三件套」）使补薄方案废弃，引擎豁免为唯一自洽路径；两分支（本支 + reclaim-and-fingerprint-scope）合入本 change 提交即解锁。


