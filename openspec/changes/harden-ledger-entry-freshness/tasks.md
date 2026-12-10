# Tasks

## 1. 证据锚与审计面（D-51 ①）

- [x] 1.1 编写测试：`test_ledger_entry_freshness.py` 覆盖 `evidence_pointer_ok` / 四态 / 行区间越界 / 切断面编号集
- [x] 1.2 实现：`ledger.py` 增证据锚解析、`evidence_anchor_status`、`evidence_enforcement_ids`、`evidence-audit` 子命令
- [x] 1.3 实现：`check_issue_ledger` / `check_demand_backlog` 对注册日 ≥ 2026-12-10 的行断言证据锚

## 2. 派发新鲜度（D-51 ②）

- [x] 2.1 编写测试：四态与建议映射（`fresh→dispatch` / `partial→redispatch_after_fix` / `broken→close_review` / `unverifiable→manual_review`）
- [x] 2.2 实现：`dispatch-plan` 每个候选带 `freshness` 四态 + 建议；不自动改台账

## 3. 台账写链缺陷（F-189 / F-190）

- [x] 3.1 编写测试：close / reject 通用键映射到 F / D 两套 `closed_header`；reject 默认 `已拒绝`；retype 只改写结构化引用 token
- [x] 3.2 实现：`_closed_cell()` 按目标册列名 + 通用键别名归一；`replay_ledger` 对 M `子项` / T `关联` 做 retype 改写
- [x] 3.3 实现：`update` 变更列扩展 `关联` / `子项` / `证据（短指针）`，补齐引用修复通道

## 4. 标准正文

- [x] 4.1 实现：`ledger-standards.md` §三 增证据列形态 + 合并判据收紧；§八.1 增 freshness 四态；§十 给两套 close / reject payload 模板与 retype 改写说明

## 5. 存量盘活（D-51 盘活面）

- [x] 5.1 实现：`evidence-audit` 审计结果落 `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/ledger-evidence-audit.md`
- [x] 5.2 实现：master 侧用 `update` 事件修正开放 F / D 行的过期证据指针（旧 `and-*` → `aind-*`、`norms/*` 归层路径、已迁文档路径）；无法定位的旧指针降为文字说明

## 6. 回归与文档影响

- [x] 6.1 回归：`ledger.py precommit` 双绿 + `pytest` 台账相关套件全绿（存量盘活后复跑，101 项通过）
- [x] 6.2 文档影响分析：改动在 `skills/_shared/` 与 `skills/aind-workitem-register/references/`，`docs/` 无对应文档；无下游迁移
