# 迭代需求：converge-ledger-delivery-chain

- 分支：feature/converge-ledger-delivery-chain
- 批次：2026.12.05

## 需求清单

- R-1 台账四册文档头去 skill 名：F 册（问题册）`doc_header` 的收口四个 skill 与 T 册（任务册）的 `aind-workitem-grade` 改为角色泛称（「收口 skill」「准入 / 看护 / 废弃 skill」「定级能力不适用」），状态闭集 / 单写者 / 投影纪律等实质规则正文保留（change `deembed-ledger-doc-header-names`）。
- R-2 迁移一次性落在 master 侧：`ledger.py`（含 `.dsh` 镜像）改写与 `render` 重渲染四册投影同笔提交；feature 分支不再承载 `ledger.py` 与 `dev-notes/*.md` 差异。
- R-3 防回退守卫：新增测试断言 `LEDGER_TEMPLATES` 全部 `doc_header` 不含任何 skill 名（名单 = `skills/` 下含 `SKILL.md` 的目录名 ∪ `norms/core/retired-names.yaml` 的 `old` 值，按完整 token 边界匹配），并同步 `.dsh` 镜像。
- R-4 禁写条款注记：`LEDGER_TEMPLATES` 常量注释写明「`doc_header` [禁止] 写 skill 名」与理由，并指向本 change。
- R-5 既有守卫不回退：台账投影对拍、旧名守卫、镜像同步、全量 pytest 全绿。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 改名类 change 的合法路径被投影耦合卡死：近三月三例，最近一例 `rename-aindops-surface` 实测 `allowed=false` |
| R-2 | P1 | 迁移一旦落 feature 分支即判 `ledger_conflict`；代码与投影同笔才能保证 master 每一步 checker 绿 |
| R-3 | P1 | 无守卫则后来者按旧习惯加名，耦合会再长回来，本 change 的收益一次即失效 |
| R-4 | P2 | 注释是低成本防回退提示，不改变运行行为 |
| R-5 | P1 | 检查器绿是本轮可验收面；「投影 ≡ render」与「旧名零命中」是既有硬约束 |

## 判据摘要

- R-1：`grep -n "aind-feature-qualify\|aind-feature-admit\|aind-env-tidy\|aind-feature-discard\|aind-workitem-grade" skills/_shared/scripts/ledger/ledger.py` 0 命中；四册投影文档头措辞与会话记录一致，行数不变（哈希见 `openspec/changes/deembed-ledger-doc-header-names/tasks.md` 执行记录）。
- R-2：master 提交 `b46b8ec9` 一笔含 4 文件（`ledger.py` 源 + `.dsh` 镜像 + `dev-notes/issues.md` + `dev-notes/tasks.md`）；master `git rev-list --count @{upstream}..HEAD` = 0；`git diff master...HEAD --stat` 不含 `dev-notes/*.md` 与 `ledger.py`。
- R-3：`pytest skills/_shared/tests/test_ledger_doc_header.py -q` 通过；把 `aind-env-tidy` 塞回 F 册 `doc_header` 时该测试必红（反向验证），回退后必绿。
- R-4：`grep -n "doc_header.*禁止.*skill" skills/_shared/scripts/ledger/ledger.py` 命中常量注释行。
- R-5：`python skills/_shared/scripts/ledger/ledger.py precommit` rc=0；`python skills/_shared/tests/check_skill_contracts.py` 0 命中；`python skills/_shared/tests/check_skill_copy_sync.py` 0 处不一致；`python -m pytest skills/_shared/tests -q` 无新增失败。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `aind update` 的下游项目 | 无契约变更；skill 副本刷新 `ledger.py` 文档头文案，并新增守卫测试文件 | 否 | 无 |

**最后更新**：2026-12-06
**版本**：0.1
