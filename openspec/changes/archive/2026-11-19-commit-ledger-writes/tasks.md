# Tasks

## 1. SKILL 与标准

- [x] 1.1 `SKILL.md` 义务段：增 `[义务] 落库`（写完 → checker → 独立提交 → 领先即 push；红则回退；committer = skill）
- [x] 1.2 `references/ledger-standards.md`：提交义务正文（D2 粒度 / D3 三道防线 / D4 push 判据 / D5 红树回退）、与收口提交的边界句（[禁止] 混装）
- [x] 1.3 `SKILL.md` 安全红线：并发写「写前同步、提交前复核、冲突即停」（F-68 判据指针）

## 2. 脚本与测试

- [x] 2.1 `scripts/ledger.py`：提交前置校验辅助（台账文件相对 HEAD 无意外漂移 / checker 封装调用）
- [x] 2.2 `test_workitem_ledger.py`：前置校验单测（漂移检出 / checker 红回退路径）

## 3. 契约与文档

- [x] 3.1 `ledger-contract.md` §四交接缝：补「台账写动作 [必须] 以落库结束」指针（义务正文在 skill 侧，契约只指名）
- [x] 3.2 `norms/AGENTS-docs.md`：台账写者句补「并负责提交推送」（与 add-workitem-dispatch 的 4.3 同一处，后合者合并）

## 4. 镜像与验证

- [x] 4.1 `python skills/_shared/local_copy_sync.py` 同步镜像
- [x] 4.2 跑 `test_workitem_ledger.py` / `check_issue_ledger.py` / `check_demand_backlog.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_norms.py <仓库根>`，全绿
- [x] 4.3 行为验收（手测一轮 `register`）：`git status --porcelain dev-notes` 为空、`git log -1` 形如 `docs(ledger): register …`、origin 无落后

## 5. 迭代材料

- [x] 5.1（迭代 README 昨轮已声明两 change） 迭代 README 页脚 change 清单含本 change（与 add-workitem-dispatch 共用迭代目录 `2026.11.18-workitem-ledger-closure`，页脚声明制一处声明两 change）
- [x] 5.2（三件套 R-4 即落库义务，昨轮已覆盖两 change） 三件套（requirements / design / test-plan）覆盖两个 change（同一迭代一份三件套，分层表态覆盖两者交付面）
