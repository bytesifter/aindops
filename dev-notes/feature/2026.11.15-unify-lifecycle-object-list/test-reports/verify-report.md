# 验证报告：unify-lifecycle-object-list（T1）

- 分支：`feature/unify-lifecycle-object-list` @ `6007abc6` + 本报告提交
- profile：`delivery`；计划表态：unit needed / systest not_needed / e2e not_needed（理由见 test-plan.md）
- 执行场地：目标机 101（`~/.andops/worktrees/andops/feature/unify-lifecycle-object-list`，入口本地执行）

## 分层结果

| 层 / 单位 | 表态 | 结果 | 证据 |
|---|---|---|---|
| unit / andops | needed | **pass**（452/452，0 failed（末次提交后按新指纹重跑）） | `test-reports/latest/unit/andops/summary.json`（指纹 `5cc620a`） |
| unit / cli | needed | **pass**（115 pass / 2 skip / 0 failed（指纹 5cc620a 重跑）） | `test-reports/latest/unit/cli/summary.json`（指纹 `5cc620a`） |
| static / shell-syntax | 声明于 project.yaml | **pass**（rc=0） | `test-reports/latest/checks/shell-syntax.json` |
| systest | not_needed | 豁免（计划表态） | — |
| e2e | not_needed | 豁免（计划表态） | — |
| build / up | — | not_applicable（本轮无 systest/e2e 前置闭包需要；零工作负载项目） | — |

## 门禁自查留痕

- **iteration_binding**：ok（carried = declared = `unify-lifecycle-object-list`；无孤儿 / 未声明）
- **docs_triad**：requirements / design / test-plan / cross_refs 全 ok
- **completeness**：`complete`
- **judge（取证后复跑）**：`allowed=True`，reasons=[]
- **and-feature-assess**：`recommended_disposition=allow`，findings=[]
- **machine_pinning**：judge 输出无命中条目（本轮无 dated=false 硬编码）；advisory 通过
- **环境快照**：`machines/active` = 101（`192.168.56.101`，K8S v1.37.0）；入口 `check --json` → `{"overall":"pass"}`

## 内容面审计

- 迭代页脚 `**内容面**：code`（缺省）→ 无审计 skill 调用义务。

## change↔代码一致性核对

- `test-reports/consistency-report.md`：无 CRITICAL / WARNING；1 SUGGESTION（examples 目录先例，记账继续）。

## 生命周期 C 表（本轮对象，A/B/C 口径）

| object_id | object_type | state | last_action | next_action | evidence |
|---|---|---|---|---|---|
| it-20261115 | iteration-docs | active | report | push | 本目录三件套 |
| ev-unit-andops | test-evidence | created | collect | push | latest/unit/andops/summary.json |
| ev-unit-cli | test-evidence | created | collect | push | latest/unit/cli/summary.json |
| ev-shell | test-evidence | created | report | push | latest/checks/shell-syntax.json |
| ev-consistency | report | created | report | push | consistency-report.md |

（目标机侧 target-worktree / k8s-ns / pod 等 ephemeral 对象由 admit 阶段收口；本轮 qualify 无回收动作。）

## 结论

allowed=True；继续 admit。
