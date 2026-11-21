# Tasks

## 1. 根因核实与缺陷复现

- [x] 1\.1 编写测试：`deploy/tests/entry-contract.test.sh` 新增离线组——假 `kubectl` 桩对同名 Job 返回「已存在 + spec 未变 → 退出 0 / unchanged」，断言现行 `test --async` 输出该旧句柄且退出 0（复现缺陷：静默复用）；验证：跑新用例先红（断言「[禁止] 静默返回旧句柄」不被满足）
- [x] 1\.2 文档：把核实结论记入 design Context / D6——桩实测形态 + 目标机实测结论（若本机无集群，记「离线桩确认代码路径，目标机待实测」）；验证：结论有出处（命令 / 桩输出），未核实的部分标「未验证」（`AGENTS.md` §六.6）

## 2. 同名探测与三分支

- [x] 2\.1 编写测试：契约组增三分支用例——查无同名 → 提交并输出新句柄（现行路径回归）；存在且非终态 → 非零退出 + 文案含句柄与「非终态」；存在且终态 → 非零退出 + 文案含 `collect` 处置指引；`kubectl get` 退出码非零且无 stdout → 非零退出 + 文案含「探测失败（不可判定同名）」；验证：跑新用例先红（三分支实现不存在）
- [x] 2\.2 实现代码：`job_submit()`（`deploy/deploy.sh:731-777`）在 `kubectl apply` 前增只读探测与三分支（判据按 design D2 / D3：`--ignore-not-found` + `.status.conditions` / `.status.active`；失败即 fail-closed）；同步改正 `:735` 的错误注释（`apply` unchanged vs `create` AlreadyExists）；验证：2.1 用例转绿
- [x] 2\.3 编写测试：同步路径回归——`test --layer unit`（同步 `job_run`）在同名存在时同样被拒（证明底座共用而非单路径补丁），且查无时行为与改造前一致（句柄 / 证据路径 / 收证删除不变）；验证：跑新用例先红（同步路径现无探测）
- [x] 2\.4 实现代码：确认探测在底座即生效，不为同步路径另写分支；验证：2.3 用例转绿、`(5)` 组既有异步 / 同步用例全绿

## 3. 失败可见性与处置文案

- [x] 3\.1 编写测试：文案三段断言——`die` 输出含句柄、现状（状态与判定依据）、处置（`wait` / `collect` / `recycle` 之一的具体命令）；[禁止] 出现无处置的笼统文案；验证：跑新用例先红
- [x] 3\.2 实现代码：三分支文案按 design D2 落笔（终态分支 [必须] 指向 `test --collect --job <句柄>`）；验证：3.1 用例转绿，中文表述符合 `norms/AGENTS-writing.md`

## 4. 文档同步与集成验证

- [x] 4\.1 文档：`deploy/README.md` 动词表 `test` 行补「同名句柄存在时拒复用（非终态 / 终态未收证）；[禁止] 重试同一句柄」，并记 `sweep_orphans` 放大源一句（design D5）；验证：与 design D2 / D5 逐条一致，无「自动删除」表述（D4）
- [x] 4\.2 编写测试并全量验证：`bash deploy/tests/entry-contract.test.sh` 全组（含新组与 `(5)` 组回归）+ 既有入口回归；验证：全绿零 fail；查无同名路径的 stdout 句柄格式与改造前一致；`openspec validate refuse-duplicate-job-handle` 通过

## Workflow follow-up

- 台账 F-60 状态推进（已派发 → 已修 / 关闭）由 master 侧台账单写者在收口链执行（[禁止] feature 侧直改 `dev-notes/issues.md`）。
- 实施完成后按项目流程准出 / 归档（上层治理能力从 `openspec list` 发现 complete 状态驱动）。
- `sweep_orphans` 是否连带删 Job（design D5）与「终态旧 Job 自动清理」（D4）是两个独立议题，实施期如被触发须先登记台账，[禁止] 在本 change 内顺手扩面。
