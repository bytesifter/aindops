# 迭代需求：wire-session-ops

```markdown
# 迭代需求：wire-session-ops

- 分支：feature/wire-session-ops
- 批次：2026.11.16

## 需求清单

- R-1 DSH 会话归档可由 skill 经宿主工具 `archive_session` 直驱（admit 收本轮、tidy 收闲置），工具不可用时回退宿主 UI 并记原因
- R-2 DSH 会话删除只在 discard、经逐对象授权后经 `delete_session` 执行（前置已归档、默认 dry-run）
- R-3 归档返回的 checkout 清理四态（scheduled / removed / retained / failed / unknown）如实入报告，且不当作工作树已删的证据
- R-4 tidy 对 DSH 会话只归档不删除；当前会话与活跃会话保护不变
- R-5 能力登记、A/B 表、报告取值、文档投影与守卫测试一致，无「DSH 不支持会话删除」的绝对句残留
- R-6 opencode 路径与无插件环境的既有行为不回归（回退路径可走）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 解开 D-07 的两条影响链（清单无人消费、工作树被归档态硬卡）的前提 |
| R-2 | P0 | 删除不可逆；无授权闸门则不能开放该通道 |
| R-3 | P1 | 证据真实性；误把 cleanup 当删除会误报回收完成 |
| R-4 | P1 | tidy 是每轮治理入口；越权删除的代价高于收益 |
| R-5 | P1 | 契约/报告/文档单源；漂移会让 admit 门禁误判 |
| R-6 | P1 | 回退是插件缺失环境的唯一可用路径 |

## 判据摘要

- R-1：`skills/and-feature-admit` 与 `skills/and-env-tidy` 的标准含 `archive_session` / `wait_cleanup_ms` / 回退；A/B 表 `archive-session` executor 含 admit / tidy / 工具
- R-2：B 表含 `delete-session`（phase=discard、requires=archive-session）；discard 标准含 `dry_run:true` 与 `dry_run:false` 两段
- R-3：admit 标准含 cleanup 四态；治理报告模板含「已归档（cleanup=…）」
- R-4：tidy 标准含「只归档」「[禁止] 调用 `delete_session`」；测试断言覆盖
- R-5：`check_contracts.py` / `check_lifecycle_object_list.py` / `check_skill_contracts.py` rc=0；`docs/` 无 handoff 旧路径表述
- R-6：`python -m pytest skills/_shared/tests -q` 全绿；opencode `session delete` 文本保留在 discard 标准

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（插件缺失时回退宿主 UI，目标项目声明面不变） | 否 | 无 |
```
