# 迭代测试计划：2026.11.18-retire-skill-type-doctrine

- 分支：feature/retire-skill-type-doctrine
- 批次：2026.11.18

## 覆盖取舍

- 本轮只改文档措辞、规范禁则与 skill 文本（含模板与测试夹具），无运行期行为变化；验证成本集中在静态守卫与全文检索，故 unit 覆盖守卫，systest / e2e 判 `not_needed`。
- 代价：入口契约与部署链未被本轮触发，若未来改 `mode-schema` 字段语义，仍需补相应集成验证。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "改动含 skills/_shared/tests/test_check_skill_contracts.py 夹具与 SKILL.md 抬头，必须由 unit 层的 check_skill_contracts / check_docs / check_skill_copy_sync / check_norms 断言覆盖"
  - layer: systest
    stance: not_needed
    reason: "未触碰 deploy/ 入口、ns、Job 与任何运行期依赖；本轮无系统内行为可测"
  - layer: e2e
    stance: not_needed
    reason: "无端到端行为变化；产物是文档与规范措辞，端到端演练无对象"
```

## 通过标准

- R-1：`git grep -n "不属于 skill"`（排除 `openspec/changes` / `dev-notes` / `articles`）输出为空；`docs/technical/mode-system.md` §2 标题为「skill 与 mode（包与格子）」。
- R-2：`norms/AGENTS-skill.md` 含「给 skill 赋**单一**类型标签」且不含「把 skill 当作类型」；`python skills/_shared/tests/check_skill_contracts.py` 报 0 处命中。
- R-3：17 份 `skills/*/SKILL.md` 抬头均为「**模式**（`profile` / `action` 选择）：」；`python skills/_shared/tests/check_skill_copy_sync.py` 报「0 处不一致」。
- R-4：`git grep -n "类型属于"`（同排除面）输出为空；`check_docs.py` / `check_norms.py <仓库根>` 全绿。
