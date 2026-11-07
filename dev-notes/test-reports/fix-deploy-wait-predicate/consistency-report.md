# 一致性核对报告：fix-deploy-wait-predicate（qualify 步骤 4）

- 时间：2026-11-07 21:50:00
- 核对方式：openspec-verify-change skill（openspec status / instructions apply + 只读代码取证），advisory 性质，不实施、不归档
- change：fix-deploy-wait-predicate（schema=spec-driven；specs artifact status=skipped，`skip_specs: true` 为 proposal.md 明文声明）

## Summary Scorecard

| 维度 | 状态 |
|------|------|
| Completeness | 5/5 tasks（双源一致：openspec progress 5/5 + `worktree_merge_check.py --completeness-only` complete）；spec 覆盖 Not applicable（specs skipped） |
| Correctness | Not applicable（specs 显式 skipped，无 delta spec 可读——无 ADDED/MODIFIED/REMOVED 需求可核对） |
| Coherence | Design Adherence 全遵循（D1-D5 逐项对齐，零偏差）；Code Pattern Consistency 一致 |

## 逐检查结论

| 检查 | 判定 | 证据 |
|------|------|------|
| Task Completion | PASS | 5/5、remaining=0、state=all_done；tasks.md 全部勾选 |
| Spec Coverage | Not applicable | status `specs: skipped`（skip_specs: true；本仓不设能力 spec，AGENTS.md §六.9） |
| Requirement Implementation Mapping | Not applicable | 同上（无 delta 需求） |
| Scenario Coverage | Not applicable | 同上（无 delta 场景；场景覆盖由迭代三方案 test-plans 场景矩阵承载，其执行属分层测试证据链，非本检查对象） |
| Design Adherence | PASS（全遵循） | 见下方逐决策证据 |
| Code Pattern Consistency | PASS | `job_wait_terminal`（deploy/deploy.sh:517）snake_case 与既有函数（job_run/ns_ensure/verb_test）一致；`log`/`die` 用法一致；(7) 组注释块风格与既有 (1)-(6) 组一致；桩纪律（调用留痕 + 桩数据形态出处注释 entry-contract.test.sh:84）沿用 |

## Design Adherence 逐决策证据

| 决策 | 对齐证据 |
|------|---------|
| D1 轮询 jsonpath 读 conditions | deploy/deploy.sh:528（`get job -o jsonpath='{range .status.conditions[*]}{.type}{"="}{.reason}…'`，最小表达式面无 jq）；:525-526（interval=3 + `date +%s` 算术截止预算）；:532-537（只认显式 `Complete=`/`Failed=`，空 conditions 与 GET 失败 `conds=""` 继续等待）；辅助函数 job_wait_terminal（:517，design 明示不强制、实际抽出） |
| D2 失败输出形态 | deploy/deploy.sh:535（`Job <名> Failed (reason=${reason:-unknown})`——缺 reason 输出 unknown 仍 rc=1）；:591（`kubectl logs --tail=50` 转储保留且仅失败路径执行，(7-b) 断言成功路径 logs 未被调用） |
| D3 预算与可测缝 | deploy/deploy.sh:513-515（默认 3600 对齐 `activeDeadlineSeconds`；`ANDOPS_JOB_WAIT_BUDGET` 注释标明「仅测试注入、不入 deploy/README.md 契约面」）；README grep 零命中 ✓；:541-542 超时兜底 log + rc=1 为最后出口 |
| D4 契约场景组 | deploy/tests/entry-contract.test.sh:271-293（(7-a) 4 断言 / (7-b) 4 断言 / (7-c) 4 断言 = 12 断言）；桩模式假 kubectl + 调用留痕代理判定（:257-269）；场景 c 经 `env` 中转注入短预算（:265-266 注释记录勘误） |
| D5 承接划账只追加 | 提交 25179ec diff：`dev-notes/requirements/add-deploy-wait-semantics/README.md` 仅 +2 行（划账注记 + 空行），原表行零改动；注记附实现提交指向 f6504fd |

## 元数据核对（change 任务 3.2 复核）

- deploy/deploy.sh 头部组件注释无旧「等待语义」矛盾表述（grep `wait --for=condition=complete` 零命中——旧等待段已整体替换为新谓词）✓
- deploy/README.md 无 `ANDOPS_JOB_WAIT_BUDGET` 残留（生产契约面不记载该测试缝变量）✓

## Issues

- CRITICAL：0
- WARNING：0
- SUGGESTION：0

## 最终评估

All checks ran clean; spec-dependent checks are Not applicable (specs skipped by explicit `skip_specs: true`, per skill 规则不计入 skipped-check 数与 archive-readiness 评估). **可复核 CRITICAL 数：0**——无带 `<file>:<lines>` 证据的阻断项，核对放行，继续准出闭环。
