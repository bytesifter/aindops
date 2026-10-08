# Tasks

> 本 change 改两个规范文件，无代码。按本 change 自身确立的规则：tasks 只装迭代任务，**不含任何收口/归档任务行**。

## 1. `AGENTS-test` §四.1 增 [禁止] 规则

- [x] 1.1 在 `norms/AGENTS-test.md` §四.1 增补 `[禁止]` 条：tasks.md 只写本迭代任务（功能点 TDD 对 + 三类任务）；`[禁止]` 写「准出 / 收口 / 归档 / 推送分支 / 合并主干」等**收口指派**任务——**无论是否点名具体 skill**；验证：§四.1 含该 `[禁止]` 条
- [x] 1.2 在同节给出正反例：合法 = 「实现…」「编写…测试」「更新…文档」；非法 = 「经 <skill> 固化」「归档本 change」「推送分支」；验证：§四.1 含正反例各至少一条
- [x] 1.3 在同节写明闭环触发改为**上层状态驱动**（`openspec list` 的 `complete` → 上层准出 / 归档；不再经 tasks 任务行承载）；验证：§四.1 含「状态驱动」触发说明

## 2. `AGENTS-openspec` §三 propose 钩子加检查

- [x] 2.1 在 `norms/AGENTS-openspec.md` §三 propose 阶段钩子表增一行「tasks.md 无收口/归档指派任务」，依据指向 `./norms/AGENTS-test.md` §四.1；验证：§三 propose 表含该检查行且依据路径可解析

## 3. 校验

- [x] 3.1 规范一致性检查器通过：`python skills/_shared/tests/check_norms.py .` 退出码 0（无 error）
- [x] 3.2 `openspec validate --change tasks-iteration-only` 通过（`skip_specs` 不建 spec）
- [x] 3.3 口径一致自检：`norms/AGENTS-test.md` §四.1 与 `norms/AGENTS-openspec.md` §三 就同一判据（「指派」）表述一致，无强度不一的重复规则（`AGENTS.md` §六.7）
