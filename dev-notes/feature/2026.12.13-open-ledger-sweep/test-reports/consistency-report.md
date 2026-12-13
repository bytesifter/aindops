# change↔代码一致性核对报告（open-ledger-sweep）

- 判定档位（profile）：**delivery**
- 核对对象（本步重取）：九个 change（分支携带集 = 迭代页脚 change 清单，worktree_branch_changes 判 complete 9/9）
- 核对方法：① diff 触面 × 各 change 声明涉改面机械交叉核对（128 文件全映射，零越面；3 条表面未映射项实为 git 非 ASCII 转义名与 core 快照镜像，归属 R-2 / R-4 / R-5）② 逐 change 工件 ↔ 实施产物语义对读（提案 What / design 裁决 / tasks 验收 vs 实施代理逐任务验证记录 + lead 全量 diff 复核）
- 输入来源：各 change proposal/design/tasks（openspec/changes/<name>/）+ `git diff master...HEAD`（128 文件）+ 实施验证留痕（dev-notes/feature/2026.12.13-open-ledger-sweep/test-reports/ 14 份）

## 结论

**可复核 CRITICAL 数：0**

## CRITICAL（带 `<file>:<lines>` 证据）

无。

## WARNING（记账继续）

1. **D-52 检查面 ≠ 固化面组合语义**（无位置证据——设计内在组合，非实现偏差）：`checkTargetDirty` 扩齐面（AGENTS.md + 宿主装配面）不含根目录散文件，而固化 `git add -A` 吞全部未提交内容——散文件 dirty=false 走「只 post」路径。属 B7 人裁组合的既知形态，cli/README.md 契约已如实记载；归档复核知悉。
2. **footer 机械口径与实质语义残差**（无位置证据）：`footer_freshness.py` 断言「页脚 ≥ 最后提交日」，R-2 刷新后每篇 delta = 补刷提交日 − 页脚日（形态 a）——已在 test-plan 与复核表声明；口径对齐为跟进候选（未覆盖项，去向 = 候选补登记）。

## SUGGESTION（记账继续）

1. tag-closeout 复核报告的 7 条人工核清单处置（闭环 3 / 补承接行 1 / 豁免注记 1 / 复核 2）为 master 侧台账写，归口 admit——本分支不承载。
2. `machine_pinning` advisory 5 条命中均为 norms 小节行号引用（`:240` / `:244` / `:323`）误报形态，非机器标识，无需改写（改写指引不触发）。

## 逐 change 一致性判定

| change | 工件 ↔ 产物一致性 | 依据 |
|--------|--------------------|------|
| pin-doc-footer-semantics | 一致 | tasks 9/9；§六.2/§1.4 判据句逐字对齐 D2/D3；页脚 4.20→4.22（含并行顺延记因） |
| refresh-doc-footer-freshness | 一致 | tasks 41/41；27 篇刷新 + 7 篇免改 + 复核表；D3 版本映射零改动与预期一致 |
| clarify-article-ref-notation | 一致 | tasks 10/10；四格矩阵与 D1 逐格一致；L2 探针 3→0；skill 零改与 D4 一致 |
| declare-project-tier-fallback | 一致 | tasks 11/11；三处机械语义贯通；N1 双判定样例实证；快照同步 rc=0 |
| ledger-reversal-linkage | 一致 | tasks 9/9（含 lead 收口 5.1/5.2）；显式键承载 = D1(b) 修正版；存量投影逐字节不变；注记在位 |
| audit-tag-closeout-candidates | 一致 | tasks 14/14；判据 = design D1 修正版（主干一阶父链）；对拍 46→41 精确命中锚 |
| seed-tree-view-whitelist | 一致 | tasks 5/5；三 pattern + exclude 前缀形态（D3）；孤立 29→0 |
| add-skill-lifecycle-doc-mapping | 一致 | tasks 6/6；映射行 = 裁决 A 原文（反引号形态对齐既有行）；三配套句齐备 |
| add-update-solidify-option | 一致 | tasks 18/18；四件裁决全落地；D5 检查面扩齐 + D8 降级矩阵；150/150 + 零写入冒烟 |

## 留痕

- 一致性核对报告 [禁止] 作为 admit 合并门禁输入（门禁只消费 summary.json）
- machine_pinning advisory 结论 + machines/active 环境快照：active = **115**（HOST=10.126.126.1，SSH_USER=root，env=test）——供 admit 复判
