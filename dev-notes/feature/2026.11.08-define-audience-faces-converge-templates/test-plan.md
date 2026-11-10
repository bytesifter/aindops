# 迭代测试计划：define-audience-faces-converge-templates

- 分支：feature/define-audience-faces-converge-templates
- 批次：2026.11.08

## 覆盖取舍

规范与模板型迭代：验证对象是「条款在位 + 模板结构合规 + 判据零扰动 + 守卫兜底」，全部可由仓内守卫套件（pytest + check_norms + check_skill_contracts）确定性覆盖。不新增针对性测试脚本——既有 `test_dev_notes_templates.py` / `test_integration_report_template.py` 扩断言 + 新 I8 守卫即完整覆盖面。e2e 层对零工作负载仓无部署链可验，弃。

覆盖映射：R-1（词表/台账）→ norms 三命令回归；R-2/R-3（模板重排与判据零扰动）→ `test_dev_notes_templates.py` / `test_integration_report_template.py` 断言；R-4（审计家族）→ I2 旧名清零 + 五指针 grep；R-5（双根）→ I8 模板声明检查；R-6（守卫 I8）→ 契约守卫全量回归。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "模板受众声明 / 骨架冻结 / 判据零扰动由 pytest 守卫套件确定性判定"
  - layer: systest
    stance: needed
    reason: "规范一致性与契约守卫（含新增 I8 模板声明检查）须全量回归"
  - layer: e2e
    stance: not_needed
    reason: "本仓零工作负载，无部署链可端到端验证"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿（含新增 `test_audience_declaration_outside_fence` / `test_skeleton_h2_set_frozen` / `test_audience_declaration` / `test_audience_example_sentence`）
- systest：`python skills/_shared/tests/check_norms.py .` 退出码 0 且 `python skills/_shared/tests/check_skill_contracts.py` 退出码 0（I8 对无声明模板报错已单测验证）
- e2e：不适用（not_needed）
