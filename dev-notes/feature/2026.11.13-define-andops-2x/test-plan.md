# 迭代测试计划：2026.11.13-define-andops-2x

- 分支：feature/define-andops-2x
- 批次：2026.11.13

## 覆盖取舍

- 覆盖 R-1..R-6；本轮是体系 / 文档 / 规范 / skill 契约 / CLI 重构，核心可判定面是 **单元测试 + 静态检查**：pytest 覆盖契约、mode、判定器、台账、文档检查；CLI 由 `tsc` + node --test 覆盖。
- 系统内 / 端到端：零工作负载入口与目标机部署路径未改，不激活；避免为文档重构重跑环境链。
- 静态：`shell-syntax` 由 `deploy/project.yaml` 声明，必须出证据。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "契约 / mode / 判定器 / 台账 / 文档检查 + CLI 均有单元测试"
  - layer: systest
    stance: not_needed
    reason: "零工作负载入口与运行时部署路径未改；systest 契约矩阵不因文档/skill 契约重构而变化"
  - layer: e2e
    stance: not_needed
    reason: "e2e smoke → recycle → entry-contract 链未改；本轮无目标环境路径变更"
```

## 通过标准

- unit：`pytest skills/_shared/tests` 全绿（390 passed）；CLI `npm run build` + `npm test` 全绿（114 pass）。
- static：`bash -n` 检查 rc=0，`summary.json` 指纹与待判树一致。
- systest / e2e：按表态豁免，不产证据义务。
