# 迭代需求：unify-lifecycle-object-list

```markdown
# 迭代需求：unify-lifecycle-object-list

- 分支：feature/unify-lifecycle-object-list
- 批次：2026.11.15

## 需求清单

- R-1 生命周期对象契约（A/B/C 三表）成为 closeout 链唯一权威：对象类型 / 寿命 / 归属 / 动作 / 阶段 owner 单源可查
- R-2 动作表覆盖完整生命周期（commit / compile / build / test / deploy / push / merge / archive / promote / reclaim / handoff / audit / delete / release），并声明依赖 DAG 与跳过语义
- R-3 四个 closeout skill 与 release 占位接入 A/B/C：qualify 创建 C，admit 端到端收口（含 session），tidy 只审计，discard 只删授权孤儿
- R-4 报告统一渲染一张 C 表（lifecycle.json），替代分表
- R-5 checker 机械校验 A/B/C 引用闭包与 required/skip/blocked 合法性
- R-6 W1 会话交接三 owner 设计被取代（superseded），session 机制移植进 A/B/C

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 契约单一权威是其余各条的前提；无它则继续三处漂移 |
| R-2 | P0 | 生产 / 发布动作缺失即清单不完整，R-3 无从接线 |
| R-3 | P1 | 行为接线；依赖 R-1 / R-2 落地 |
| R-4 | P1 | 报告一致性；依赖 C schema |
| R-5 | P1 | 机械守卫；无 checker 则契约可漂移 |
| R-6 | P2 | 决策记录 + 机制移植；由 R-1 覆盖表达 |

## 判据摘要

- R-1：`skills/_shared/references/lifecycle-object-contract.md` 存在，`check_contracts.py` rc=0，含 26 个 object_type（≥20）
- R-2：B 表含 22+ 动作且每行有 `requires` / `requirement` / `skip_policy`；DAG 无环（checker 断言）
- R-3：五个 SKILL.md 各含「生命周期契约」指针与各自 phase 动作；admit 含 `archive-session` / `blocked-host`
- R-4：integration / governance 模板各含 `## 生命周期对象清单`（13 列 C 表）；`test_integration_report_template.py` 通过
- R-5：`check_lifecycle_object_list.py` rc=0；负样例（未声明 type / action、required skipped、blocked 无因）被拒
- R-6：审计报告记录 W1 superseded；A/B/C 含 session 行与 `archive-session` 动作

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| W3 refactor-closeout-standards | 标准收敛改为引用 A/B/C，不复制对象矩阵 | 否 | refactor-closeout-standards |
| W2 add-duplicate-implementation-audit | duplicate / content_face 作为 A/B 行接入 | 否 | add-duplicate-implementation-audit |
| W1 add-session-archive-handoff | 标 superseded；分支保留为 pilot 证据 | 否 | 无（归档处置走治理轮） |
| and-version-release | 占位已声明 release 旁路；实现仍属未来 D-03 | 否 | 无 |
```

## 页脚说明

- 迭代与 worktree / 分支不绑定：本迭代的 change 由 README 页脚 `**change 清单**` 声明。
- 证据寻址落本目录 `test-reports/`。

**最后更新**：2026-11-15
**版本**：0.1
