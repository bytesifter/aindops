# 迭代测试计划：align-skill-capability-surface

- 分支：feature/align-skill-capability-surface
- 批次：2026.11.22

## 覆盖取舍

- 本轮改动 = 规范文本（`AGENTS-skill.md` / 两份 `docs/reference/`）、skill 契约操作面、一个 `SKILL.md` 复述句 + **两个 checker 脚本**（`check_norms.py` / `check_skill_contracts.py`）。
- 程序面有改动（两个守卫脚本新增断言），因此 `unit` 层有可断言对象：两个 checker 的 rc 与其负例回归（tasks 1.3 / 3.3 已实测）。
- 无部署面变化（`deploy/` 零改动、空镜像清单、`test_units` 未变）→ `systest` / `e2e` 无可被断言的服务或部署行为。
- 覆盖映射：R-1 → `check_norms.py` 计数断言 + 导语实测；R-2 → 契约示例检索 + I6c 复核；R-3 → norms §三 检索 + 契约结构；R-4 → `I6d` 正例 28 份 + 负例；R-5 → `grep` 零命中 + I4–I7；R-6 → checker rc=0。

## 分层表态

> 三层的 `stance` 目前取**保守默认**（fail-closed：未表态即视为 `needed`）。人工复核后如确认可豁免，把对应行的 `stance` 改为 `not_needed` 并保持 `reason` 可复核即可。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本轮修改两个守卫脚本（check_norms.py / check_skill_contracts.py），新增断言与负例回归是本轮唯一程序面可断言对象"
  - layer: systest
    stance: not_needed
    reason: "无服务行为与系统内交互面变化：deploy/ 零改动、test_units 未变，待人工确认"
  - layer: e2e
    stance: not_needed
    reason: "无部署面与运行时产物变化（空镜像清单、零工作负载），待人工确认"
```

## 通过标准

- `unit`：`test --layer unit` 对本轮两个 checker 的断言及其负例全部通过（或按最终 stance 落定）。
- `systest` / `e2e`：以最终 `stance` 为通过口径；`not_needed` 层以「显式豁免、无证据义务」为准。
- 纪律面：三个守卫 rc=0（`check_skill_contracts` / `check_norms` / `check_docs`）、副本一致性 rc=0。

**最后更新**：2026-11-22
**版本**：0.1
