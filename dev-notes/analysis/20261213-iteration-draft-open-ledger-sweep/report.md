# 迭代三件套增补草案报告：open-ledger-sweep

- **迭代标识（身份自证）**：`feat_dir = open-ledger-sweep`；页脚指针 = `dev-notes/feature/2026.12.13-open-ledger-sweep/README.md`（**批次**：2026.12.13；**change 清单**：9 项；**内容面**：mixed）
- **起草来源**：9 个 change 的 proposal / design / tasks + `git diff master...HEAD`（提交 f313dad8 propose + 3709cea6 实施）+ 实施代理验证记录（迭代 test-reports/ 14 份）
- **既有三件套状态**：存在（pin-doc-footer-semantics 实施 task 4.1 补建）——按不覆盖纪律，本报告只出增补 / 冲突清单，写入待人确认

## 一、冲突与建议增补

| 文件 | 现状 | 冲突 / 增补 |
|------|------|-------------|
| requirements.md | 仅 R-1（pin-footer 单 change） | **增补 R-2..R-9**（其余 8 个 change 各一条）+ 优先级表 9 行 + 判据摘要 9 行 |
| design.md | 背景与决策仅件2 上下文 | **增补**：批次背景与约束（mixed 批 / 9 change 结构 / F-210 关闭 / F-208 并入）、批级决策摘要（10 项人裁 + 3 项实施期裁决修正）、批级关键取舍、下游承接项更新 |
| test-plan.md | 覆盖取舍与表态按单 change 写 | **冲突（结构性过期）**：现有 stance 三行按「纯规范文本无代码」裁决，与本迭代事实矛盾（unit 层实际新增 CLI 19 + ledger 引擎 8 + tag_closeout 16 用例且全绿）——须重写为批级；**增补**批级覆盖取舍与通过标准 |

## 二、R-2..R-9 草案（requirements 增补）

- **R-2** 刷新 docs 页脚时效：27 篇「最后更新」改最后实质修订日（7 篇核实免改），版本行同刷复核（对应 `refresh-doc-footer-freshness`）
- **R-3** §3.9 跨篇引用记法正交矩阵（`§N` ≡ 第 N 节，与篇号 / 篇名自由组合）+ 简称派生规则（冒号前部分、派生为主登记为辅）（对应 `clarify-article-ref-notation`）
- **R-4** 项目层暂落点条款：未建 norms/project/ 时带「待迁入」标注暂落，机械语义三处贯通（契约 §三/§四、根 AGENTS.md §2.2/§四、norm-face N1 降级判定）（对应 `declare-project-tier-fallback`）
- **R-5** 台账决策反转可追溯：契约双通道（close「关联台账」显式键 + 终态注记 update 通道）+ 引擎三处 + D-06/D-20 存量注记入库（对应 `ledger-reversal-linkage`）
- **R-6** C6 免核判据拓扑化：合并第二父 ∈ HEAD 主干一阶父链，词面降级兜底；46 条候选复核（41 条：闭环 34 / 人工核 7）（对应 `audit-tag-closeout-candidates`）
- **R-7** `audit.tree_view.whitelist` 段补种 + exclude 补项：孤立候选 29→0，审计 C4/C7 解锁（对应 `seed-tree-view-whitelist`）
- **R-8** 变更-文档映射表增「skill 新增/退役/重命名」行 + 三条配套说明句（对应 `add-skill-lifecycle-doc-mapping`）
- **R-9** `aind update` 固化组合档：升级前/后双 commit（`chore(aindops):`）、全吞未提交内容、非 master 只警告、默认不 push 显式 `--push`、检查面扩齐（对应 `add-update-solidify-option`）

优先级依据（台账评分）：R-5（53 P1）/ R-3（44，F-207+F-208）/ R-2 与 R-9（44 / 59，P1 件）/ R-4（47）/ R-6（46）/ R-7（47）/ R-8（35）；R-1（44 件2 先合并锚）。

判据摘要（每条均可机械复核，详见各 change tasks）：R-1 九守卫 rc=0；R-2 check_docs rc=0 + 复核表 34 篇差值归零；R-3 check_norms rc=0 + L2 探针目标 finding 3→0；R-4 check_norms/check_docs rc=0 + N1 双判定样例；R-5 pytest 969 绿 + 存量投影逐字节不变 + 注记在位 + 双 checker 绿；R-6 pytest 37 绿 + 对拍 46→41 差集恰为词面漏检 5 条 +0；R-7 tree_view 孤立 29→0 + whitelisted 25 三类吻合；R-8 check_norms rc=0 + 3 列结构一致；R-9 CLI 回归 150/150 + dry-run 零写入冒烟。

## 三、design.md 增补草案（批级）

- **背景与约束**：批次 = 2026-12-13 dispatch 全量派发 F+D 两册 10 条（不含 M/T），F-210 派发后核实已被 master b90b1f0e 修复（人裁关闭），F-208 并入 R-3 对应 change，终承载 9 change；mixed 批不声明纯文档豁免；openspec skip_specs（根 §六.9）
- **决策摘要（批级）**：10 项人裁定案（详 dev-notes/analysis/20261213-dispatch-open-ledger-sweep/report.md §六）+ 实施期裁决修正三项——① ledger-reversal 读侧保全改显式键承载（115 行噪音实证）② tag-closeout 免核判据改主干一阶父链（--is-ancestor 恒祖性证伪，46→41 精确命中）③ 快照与 master 侧注记由 lead 统一收口（单写者纪律 + pre-merge 自举）
- **关键取舍**：D-52 ②B×③A 组合语义（master 检出固化含用户在途改动，已人裁接受）；检查面 ≠ add -A 固化面（散文件 dirty=false 走只 post 路径，归档复核知悉）；footer_freshness.py 机械口径未实现实质语义（结构性残差形态 a 已声明，跟进候选待登记）
- **下游承接项**：7 条人工核清单 + 9 change 关闭注记 → admit 归口；footer 机械口径对齐 → 候选补登记

## 四、test-plan.md 增补草案（批级）

- **覆盖取舍**：本批验证面 = norms/defaults/契约（七守卫机械回归承载）+ 引擎与脚本（pytest 定向 + 全量）+ CLI（node --test 全量 + 真实登记表 dry-run 冒烟）+ 实跑对拍（树候选 29→0、页脚复核表、tag 对拍 46→41）；逐 change 判据见 requirements 判据摘要
- **通过标准**：九守卫全 rc=0；pytest（_shared 969 + audit 37）绿；CLI node --test 150/150；check_issue_ledger / check_demand_backlog rc=0；各 change 判据摘要逐条成立

## 五、待确认三行（分层表态；建议 stance 仅供参考，[禁止] 预填）

| 层 | 建议 stance | 建议理由（供参考） |
|----|-------------|--------------------|
| unit | needed（建议） | 本批新增并全绿：CLI 19 用例（固化档六场景 + 参数面）、ledger 引擎 8 用例、tag_closeout 16 用例、audit 面回归；证据 = 迭代 test-reports + pytest/node 输出，qualify 收证即可兑现 |
| systest | not_needed（建议） | 本批零部署面变更（deploy/ 未触碰、aindops 零工作负载）；规范一致性由守卫与台账 checker 承载 |
| e2e | not_needed（建议） | 无端到端场景（无部署链路动作）；脚本机械面已在实施中实跑（tree_view 29→0、tag_closeout 46→41、footer_freshness 对拍） |

**确认记录（2026-12-13）**：人确认①按草案增补写入三件套（requirements R-2..R-9 + design 批级扩充 + test-plan 批级改写，既有 R-1 / D1-D5 内容保留）；②分层表态人指令「需要完整测试验证」→ 三层全部 `needed`（unit 收证兑现 / systest 全量套件 / e2e 部署域演练），确认人 = 会话用户 2026-12-13，正式 stance 与 reason 已写入 test-plan.md（建议中的 systest / e2e not_needed 被人指令否决）。

## 六、未覆盖项与原因

- 分层表态正式 stance 与 reason：待人口确认（本报告仅建议）
- 7 条人工核清单的台账闭环：归口 admit，本 skill 不写台账
- qualify 侧证据收证与 T2 执行：归 aind-feature-qualify

**最后更新**：2026-12-13
**版本**：1.3.0
