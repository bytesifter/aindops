# 迭代测试计划：add-skill-invocation-discipline

- 分支：feature/add-skill-invocation-discipline
- 批次：2026.11.30

## 覆盖取舍

- 本轮改动面 = `norms/` 1 件（§七 立法）、`articles/` 2 件（新篇 + 索引）、`openspec/changes/` 工件 4 件；零代码、零引擎改动、零部署面变更（`git diff master...HEAD`：7 文件 / +303 −4）。
- 验证成本集中在静态面：规范一致性检查器、文档检查器、文章机械规则；本仓零工作负载，无运行时对象可测。
- 覆盖对应：R-1 / R-3 / R-4 → 静态检查器；R-2 → 文章机械规则 + 人工语义复核（标题内容化、事实三类归属、无写作过程叙述）。
- 分层表态已确认：三层均 `not_needed`（人判，确认人=用户，2026-12-01）；理由见表态段。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "人判（确认人=用户，2026-12-01）：本轮零代码、零引擎改动（diff 仅 norms/、articles/、openspec/），无单元测试面"
  - layer: systest
    stance: not_needed
    reason: "人判（确认人=用户，2026-12-01）：本仓零工作负载（openspec/config.yaml context 记 deploy/ 空镜像清单、无应用入口），无部署载体与被测单位"
  - layer: e2e
    stance: not_needed
    reason: "人判（确认人=用户，2026-12-01）：同上，本轮不改部署入口与运行链路，整项目无 e2e 义务"
```

## 通过标准

- **静态面（本轮实际验收面）**：`python skills/_shared/tests/check_norms.py .` rc=0（warnings 仅既存 11 条）；`python skills/_shared/tests/check_docs.py .` rc=0；文章机械规则 0 错误；`articles/README.md` §1 含新篇行。
- **unit / systest / e2e**：本轮均 `not_needed`（理由见表态段），无证据义务；复议触发 = 改动面出现代码、引擎或部署变更时重评这三层。

**最后更新**：2026-12-01
**版本**：0.2
