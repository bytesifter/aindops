# 迭代技术方案：converge-ledger-delivery-chain

- 分支：feature/converge-ledger-delivery-chain
- 批次：2026.12.05

## 背景与约束

- 本迭代是三件套覆盖的第一轮：批次 C 共 7 项，只有 `deembed-ledger-doc-header-names` 已立（tasks 16/16），其余 6 项待 propose；本文件与 requirements / test-plan 只覆盖已立 change，后续 change 落地时增补。
- 台账四册 md 是 `ledger.py render` 的只读投影，checker 逐字节对拍「投影 ≡ render(events)」（`skills/_shared/tests/check_issue_ledger.py`）。
- 投影属 master 单写者产物：feature 分支出现 `dev-notes/{issues,backlog,milestones}.md` 即被 `worktree_merge_check.closeout_eligibility` 判 `ledger_conflict`。
- `skills/` 在 `norms/core/retired-names.yaml` 的旧名扫描面内（排除 `dev-notes/**`）；`.dsh/skills/` 是逐文件等值镜像。
- 本仓零工作负载（`deploy/` 空镜像清单），`test_units` 声明 4 份义务（`aindops` unit + systest、`cli` unit、项目 e2e）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|---|---|---|---|
| D1 | 文档头去名改角色泛称 | 改名类 change 不再需要动 `ledger.py`，也不再产生 `dev-notes/**` diff | 按 `skills/` 目录派生：派生面仍随改名变化，问题原样存在；把文档头移出投影：churn 更大且出现第二处权威 |
| D2 | 迁移落 master 侧单笔提交 | 投影重渲染只能在 master 侧发生；代码与投影同笔才能保证 master 每一步 checker 绿 | 分支携带 `ledger.py`、合并后再补渲染：中间态 master 必红；放宽 `_ELIGIBILITY_BOOKKEEPING`：路径级判据无法区分「改措辞」与「改台账事实」 |
| D3 | 防回退守卫放测试层、独立文件 | 语义是「新名也不得进文档头」，与旧名守卫不同源；失败原因可分辨 | 扩 `check_skill_contracts.py`：混源后旧名守卫失败原因不可分辨；运行期断言：台账读取会被硬阻断 |
| D4 | 镜像以 `skills/` 为正本同步 | `check_skill_copy_sync` 要求逐文件等值，单源避免漂移 | 手工双向拷贝：易漂移且无守卫 |
| D5 | 不改 schema / 列定义 / 状态闭集 / 准入资格判据 | 本 change 只解耦文档头文本；放宽准入即开缺口 | 顺带放宽台账写产物面：把「改措辞」与「改台账事实」混为一谈 |
| D6 | 页脚 `**change 清单**` 只声明已立 change | 门禁 `iteration_binding` A2 要求清单成员 ∈ 分支携带集 | 一次声明 7 条：与派发计划字面一致，但当前分支只携带 1 条，门禁即判「声明了没做」fail-closed |
| D7 | 分层表态三层 needed | 程序面（`gate.paths` 含 `skills/`）+ 先例 `relocate-workbench-norm` / `norm-gate-hygiene` 同档；用户 2026-12-06 确认 | 仅 unit needed：与先例不一致，且 e2e 义务被单方面收窄 |

## 关键取舍

- 守卫只在测试层：绕过命令改常量不会立刻红，要到测试轮才暴露；可接受——改名类 change 必经准出测试轮。
- 迁移把历史报告里引用的「台账头句子」换成泛称：已 grep `norms/` / `docs/` / `skills/` / `dev-notes/README.md`，无外部引用，行号不变，仅两行措辞。
- 三层 `needed` 需要目标机部署与三层证据；若目标机未就绪，准出记 `not_executed` 并交准入复判。
- 本轮三件套只覆盖 1 个 change：批次其余 6 项落地时回补需求与判据（增补，不重写既定条目）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `aind update` 的下游项目 | 无契约变更；skill 副本刷新文档头文案并新增守卫测试文件 | 否 | 无 |

**最后更新**：2026-12-06
**版本**：0.1
