# open-ledger-sweep 派发与裁决报告（2026-12-13）

## 一、执行入口

entry_fingerprint：branch=`master`｜worktree=`D:\code\andops`（master 主检出）｜host=Windows 本机｜session=lead（DSH Web GUI）。全程先锁定后建树，锁定成功判据 = 提交已推送（达成）。

## 二、取数（ledger.py dispatch-plan）

全量取数（issues + backlog + milestones；T 册不参与）：候选 12 条、弃选 3 条（M-03 / M-04 / M-05，理由「暂缓未触发复议点」）、在途集空（in_flight_source=ledger）、stale_in_flight / legacy_in_flight / anomalies 均空、parallel=`undeclared`（D-52、F-211 无声明触碰路径，零冲突）、recommended_batch=3。

## 三、人门（用户三轮输入）

1. 选条目：「全部派发吧，一次修所有问题与需求（不考虑里程表与任务）」→ F+D 两册全部 10 条（8 问题 + 2 需求）。
2. 语义澄清（裁决点归属立项阶段、探讨不前置派发）后确认「直接派发 10 条」。
3. feat_dir 由代理按选中条目拟 `open-ledger-sweep`，回显确认（批次 2026.12.13）。

## 四、锁定（逐条 append，每条独立提交 + 推送；checker 双绿 + precommit 绿）

| 提交 | 编号 | change |
|------|------|--------|
| `aa3bc335` | F-205 | refresh-doc-footer-freshness |
| `f473240c` | F-206 | ledger-reversal-linkage |
| `de2db936` | F-207 | clarify-article-ref-notation |
| `d2dd340f` | F-208 | add-article-short-title-rule |
| `84dff2e3` | F-209 | declare-project-tier-fallback |
| `b46d769c` | F-210 | fix-docs-self-section-anchor |
| `fab29cfd` | F-211 | audit-tag-closeout-candidates |
| `3d0030bf` | F-212 | seed-tree-view-whitelist |
| `799d1899` | D-52 | add-update-solidify-option（已立项） |
| `e3a33256` | D-53 | add-skill-lifecycle-doc-mapping（已立项） |

去向三段同值：`承接: 2026.12.13-open-ledger-sweep/open-ledger-sweep/feature/open-ledger-sweep`（落地计划原文保留在去向列）。

## 五、派发后治理修正（批次 change 数 10 → 9）

- **F-210 关闭不立项**：`0b5a19a9`。死锚已被 master `b90b1f0e`（2026-12-12 harden-audit-capability，「F-210 文本修复」）修复，属重复登记；人裁关闭，附证据。取数 freshness 只验锚存在未验内容真值，重复未拦截——机制缺口候选补登记。
- **F-208 并入 clarify-article-ref-notation**：`f5151bd7`（打包甲：与 F-207 同文件 `AGENTS-article.md` §3.9、裁决联动，同 change 承载）。

## 六、裁决纪要（10 项全部人裁定案，2026-12-13）

| 条目 | 定案 |
|------|------|
| D-52 | ①C 组合档（升级前固化现场 + 升级后固化产物，`--no-solidify` 关，无现场只提交后件）②B 全部未提交内容（与③组合下 master 检出固化含用户在途改动，已人裁接受）③A 非 master 只警告不提交 ④A 默认不 push + 显式 `--push`（受③闸门） |
| F-207 | 案1-iii 正交矩阵：§3.9 声明「`§N` 与『第 N 节』等价节号记法，与篇号 / 篇名寻址自由组合」，四格全合法 |
| F-208 | 子选 b：简称派生规则为主（标题冒号前部分、全篇统一、视为可寻址），索引可选登记简称列 |
| F-209 | 案A 暂落点条款（项目根 AGENTS.md 或规划文档 + 「待迁入 norms/project/」标注），连带修机械语义三处 |
| F-206 | A 案：三件一 change，契约增「决策反转可追溯」条款，不扩状态闭集；引擎三处 |
| F-211 | C 案：免核拓扑主判据（合并第二父属右端基准主干历史）+ 词面降级兜底；46 条复核义务保留 |
| F-212 | 案1：补种 `agents-defaults.yaml` `audit.tree_view.whitelist` 段收编 Q-4 四类（node_modules 落 exclude） |
| F-210 | 关闭不立项（已执行，见 §五） |
| F-205 | 两件分开同批：件2 语义钉死先立先合并（根 AGENTS.md §六.2）；件1 刷 29 篇 |
| D-53 | 一行合并（映射表 skill 行）+ 配套说明句（mode 投影唯一权威 / 纯内部豁免 / retired-names 硬义务） |

裁决过程经四组只读取证代理（articles 三件 / 台账审计三件 / 文档三件 / D-52 四件）产出决策简报后分批人裁。

## 七、建树与迁入

- 建一棵 worktree：`.agents/worktrees/open-ledger-sweep` ＠ `feature/open-ledger-sweep`（e3a33256）；终态 `dispatch-verify --require-worktree` ok（entry=master）。
- 会话迁入该树（PWD 与 toplevel 一致确认）。

## 八、change 创建（propose，分支侧）

9 个 change 由 9 个起草代理并行完成 propose 全流程；机械复核 planning=True ×9、`openspec validate` valid ×9。分支提交：propose 工件 + 迭代身份锚 `dev-notes/feature/2026.12.13-open-ledger-sweep/README.md`（页脚九项，ASCII 逗号分隔）。

起草代理裁量点留痕（均已写入各 design，供复审）：

- audit-tag-closeout-candidates D2：末段 `t_last..HEAD` 无右端 tag，拓扑基准取区间左端 tag（取 HEAD 会使末段全免核）；已设首跑对拍验证锚。
- seed-tree-view-whitelist D3：exclude 段走路径前缀匹配非 glob，补项落 `cli/node_modules/` 形态。
- declare-project-tier-fallback D4：`aind-norm-audit` 已退役，归属判定面 = `skills/aind-project-audit/references/norm-face.md` N1（规则面）；core 契约改后跑 sync_core_snapshot.py。
- ledger-reversal-linkage D2：D-06 / D-20 为迁移期存量索引行（无 register 开放行），读侧保全对存量不生效——存量修复走终态注记通道，master 侧收口写两笔 update 事件。
- add-update-solidify-option：src 行号修正（:611-614 / :970-973）；D5 检查面扩齐；D3 主干名闭集 master / main。

已知跟进候选：审计 C1 机械面 `footer_freshness.py` 口径为「页脚 ≥ 最后提交日」，未实现「实质修订」语义——刷页脚后刷新提交本身构成结构性残差，机械口径与裁决语义需要对齐（候选补登记台账）。

## 九、下一步

用户指令「先完成所有 change 创建，然后全部跑」：创建已完成并呈现；实施（openspec-apply-change 逐个）待用户确认启动后执行，收口 / 准出走 aind-feature-qualify → aind-feature-admit。

---

**最后更新**：2026-12-13
**版本**：1.3.0
