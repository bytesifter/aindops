# Tasks

## 1. 契约条款（先行——checker / 引擎消费语义锚）

- [ ] 1.1 `norms/core/ledger-contract.md` §三 增「决策反转可追溯」条款：已拒绝行被后续交付改判时双方依据列双向注记（拒绝行「改判：<编号> + <change>」、交付行「改判来源：<编号>」）+ close / update 压缩与投影重建 [必须] 保全 + 终态注记写入口仍为 `ledger.py append`（[禁止] 直改投影）；机制细则不复述（指针 ledger.py），元数据 bump（2.4 → 2.5）；验证：check_norms rc=0 + check_bom_free rc=0

## 2. 引擎三处（`ledger.py`，TDD 配对）

- [ ] 2.1 用例先行：`skills/_shared/tests/test_workitem_ledger.py` 增补三组用例（形态跟随该文件 :847-860 validate_event 用例与 `test_ledger_retype.py:34-40` 事件沙箱）：① validate_event close / reject 依据键（经 `_closed_cell` 归一）为空 → finding；② replay 读侧保全——register payload 证据列带 `D-xx` token + close payload 依据无 token → 重放后索引行依据列含「关联台账：D-xx」，存量索引行（无 register）不动作；③ update 作用于已关闭行——仅 依据 / 关闭依据 键通过且落投影、含 状态 / 去向 等开放行键在 append 拒；验证：pytest 收集成功（先红）
- [ ] 2.2 `validate_event`（ledger.py:1563）：close / reject 分支依据空报 finding（append 层校验，存量事件流不受影响）+ update 分支变更列判定扩注记键（EVENT_TYPES :1454 闭集不动）；验证：2.1 ①与③ schema 用例绿
- [ ] 2.3 `replay_ledger`（ledger.py:1989-1996）：close / reject 分支读侧保全——pop 开放行「证据（短指针）/去向」列抽编号 token（正则复用 :1047-1053，去重、排除本行编号与 retype 别名自指）追加索引行依据列「；关联台账：<token 列表>」，pop 为 None 不动作；验证：2.1 ②用例绿
- [ ] 2.4 终态注记通道：`append_event` 增目标行状态校验（开放行维持现规则并拒注记键；已关闭 / 存量索引行变更键闭集 ⊆ {依据, 关闭依据}，越键报 finding）+ `replay_ledger` update 分支对已关闭行按列名前缀经 `_closed_cell` 落单元格（:1997-1998「未登记即 update」对已关闭行放行，grade / dispatch 维持拒）；验证：2.1 ③用例绿 + §2 全组 pytest 绿

## 3. 集成回归与存量流对拍

- [ ] 3.1 两本台账 checker 实跑存量事件流：check_issue_ledger / check_demand_backlog rc=0 且投影对拍零 diff——存量流不含注记键事件、读侧保全对存量索引行不动作，存量投影不变；验证：两 checker rc=0 + 输出落迭代 test-reports
- [ ] 3.2 守卫回归：check_norms / check_skill_contracts / check_skill_copy_sync / check_docs / pytest 全绿；验证：逐条 rc=0

## 4. checker 硬断言（裁量——本期不加）

（本节无 tracked 任务。）「索引行依据含反转引用」硬断言本期不加，记因：两 checker 内嵌投影对拍已机械守卫「投影 ≡ render」，注记保全由重放确定性保证；该谓词对无反转语义的正常关闭行过宽必误报（design.md D4）。若下轮审计 C9 复核仍需机械断言，再立台账项评估。

## 5. 收口与存量注记（master 侧单写者——随本 change 收口执行）

- [ ] 5.1 master 侧以 `ledger.py append` 写两笔 update 事件（feature 分支 [禁止] 直改台账投影，契约 :23）：D-06 依据列注记「改判：D-20 + split-skills-single-mode（……）」（同一单元格保留原拒绝理由句）；D-20 依据列注记「改判来源：D-06（……）」（保留原 close 依据）；验证：两次 append 返回 ok=True + 事件落盘自动提交（契约 :55）
- [ ] 5.2 注记对拍：重放后 `dev-notes/backlog.md:29` D-06 索引行依据列含「改判：D-20」、`dev-notes/backlog.md:33` D-20 索引行依据列含「改判来源：D-06」；验证：两 checker rc=0（投影 ≡ render）+ 对拍输出落迭代 test-reports

## Workflow follow-up

- 归档走 `aind-feature-qualify` → `aind-feature-admit` 主链（5.1 / 5.2 在 master 侧收口段执行，先于或随归档批）。
- F-206 关闭注记交 admit 台账复核（本 change 承载修复，去向列注记）。
- 下轮 `aind-project-audit` 复审审计格 C9（AGENTS-audit.md:107 blocked_by=F-206 解锁；格状态复核归审计轮，本 change [禁止] 直改 AGENTS-audit.md）。
