# Tasks

## 1. 同步路径收证即删 Job（unit / systest / static）

- [x] 1.1 编写测试：`deploy/tests/entry-contract.test.sh` 新增同步删除断言——(7) 组同步 unit 链 kubectl 留痕含 `delete job andops-unit-cli-`、static 同步场景留痕含 `delete job andops-static-`；并增 delete-fail 桩模式（delete rc=1 → 同步动词 rc 不变 + log 含「记账」）；验证：新断言先红（实测 pass=195 / fail=3，红项恰为 (7-e)/(13-i) 的 delete 计数与记账；桩档位走命令域前缀赋值——首版 export 泄漏 RC_JOB_FILE_MAP 致 (9-c) 误红，已修）
- [x] 1.2 实现代码：`deploy/deploy.sh` `verb_test` 同步 unit / systest 段与 static 段——内联 Job 名（`:1259` / `:1375`）提升为 `sync_job` 局部变量、`sync_job_submitted` 标志（仅 shared-runner 置位、逐单位复位），收证（`evidence_emit` / `evidence_emit_check`）后与 collect 同款 `kubectl delete job --ignore-not-found`（失败 log 记账、TTL 兜底不变、local 载体跳过）；验证：1.1 断言全绿（(7-e)/(13-i) 计数=2、rc 不变、记账留痕），既有 (7) 组与 static 场景不变绿（实测 pass=198 / fail=0、`bash -n` rc=0）
- [x] 1.3 编写测试并回归核对：既有 (11) 组 collect 删除语义断言原样跑一遍（collect 行为本 change 未动）——验证：rc=0，collect 删除 / 记账 / 认领行断言全绿（实测 1.2 绿验轮 pass=198 / fail=0，(11-e)/(13-b) collect 断言含「收证后删 Job」原样通过）

## 2. 契约句文档

- [x] 2.1 文档：更新 `deploy/README.md` `test` 动词契约句——同步形态补「收证后即删 Job（与 collect 持有期语义同源），TTL 兜底不变」；验证：README 句与 1.1 断言口径一致（收证即删 / 失败记账 / TTL 兜底 / local 不涉及四点逐句对齐）

## 3. 集成验证

- [x] 3.1 编写测试并全量验证：跑 `bash deploy/tests/entry-contract.test.sh` 离线段全量——验证：全绿零 fail、rc=0、新增场景计数入套件（实测 pass=198 / fail=0 / skip=7、SUITE-RC=0；含 (7-e) 2 断言 + (13-i) 5 断言；注意套件输出过滤禁用 `Select-String -First`——大小写不敏感匹配描述内 "fail" 会提前终止上游 bash，截断轮 SUITE-RC=-1 已识别为管道问题非套件问题）

## Workflow follow-up

- 台账 F-83 状态推进「已派发(cleanup-static-job)」由 master 侧台账单写者在收口链执行（[禁止] feature 侧直改 `dev-notes/issues.md`）。
- 实施完成后按项目流程准出 / 归档（上层治理能力从 `openspec list` 发现 complete 状态驱动）。
