# Tasks

## 1. 机械核心（ledger.py + 单测）

- [x] 1.1 `ledger.py` 增 `parse_open_rows()`：从两个 checker 的行解析逻辑收敛单实现（编号 / 状态 / 评分 / 去向）
- [x] 1.2 `ledger.py` 增 `plan_dispatch()`：排序（总分降序）、`agents-defaults.yaml` priority 段消费（pick_n / p0_min / floors）、弃选理由字段（P0 非迭代 / 热点冲突 / 暂缓未触发复议 / 在途）
- [x] 1.3 `ledger.py` 增 `verify_dispatch_targets()`：master worktree 自检 + `<worktree>` / `feature/<change>` / `<change>` 三名一致 + worktree 存在性
- [x] 1.4 `test_workitem_ledger.py` 补三函数单测（含 priority 缺省降级、在途 unknown 三态）

## 2. SKILL 与标准

- [x] 2.1 `SKILL.md`：mode 表 + `dispatch` 流程行；执行入口补「dispatch 全程 master」；义务补六步序列与提交标杆（checker → commit → push → 建树 → 迁入）；反触发补「已承接树内的开发不走 dispatch」
- [x] 2.2 `references/ledger-standards.md`：dispatch 六步流程正文、取数判据指针（`AGENTS-priority.md` §五-§六）、D3 失败矩阵、承接格式 `承接: <迭代>/<worktree>/<branch>`

## 3. 契约与守卫

- [x] 3.1 `ledger-contract.md`：§二写者清单 + dispatch；§三「派发」步骤锚到该 mode；§四交接缝补「dispatch 出口 = 已派发行 + 就绪树」
- [x] 3.2 `check_issue_ledger.py`：`已派发` 行「去向」含 `承接:` 断言
- [x] 3.3 `check_demand_backlog.py`：`已立项` 行同款断言
- [x] 3.4 存量迁移：F-08 / F-09 两行「去向」改承接格式（apply 时随本轮提交，报告留痕）

## 4. 文档面

- [x] 4.1 `docs/reference/mode-matrix.md`：and-workitem-ledger 加 `dispatch` 行
- [x] 4.2 `docs/architecture/lines/governance.md`：台账生命周期补「派发」动作（owner = and-workitem-ledger）
- [x] 4.3 `norms/AGENTS-docs.md`：台账直接写者清单加 `and-workitem-ledger` + 一句提交义务指针（义务正文在 skill 侧，规范只指名）

## 5. 镜像与验证

- [x] 5.1 `python skills/_shared/local_copy_sync.py` 同步镜像
- [x] 5.2 跑 `test_workitem_ledger.py` / `check_issue_ledger.py` / `check_demand_backlog.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_norms.py <仓库根>`，全绿

## 6. 迭代材料（准出前置）

- [x] 6.1 迭代目录 `dev-notes/feature/2026.11.18-workitem-ledger-closure/`：README 页脚（批次 + change 清单 = add-workitem-dispatch, commit-ledger-writes + 形态 code）+ 三件套
