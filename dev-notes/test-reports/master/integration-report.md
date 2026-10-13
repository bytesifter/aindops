# 系统内测试报告 master

- 时间：2026-10-13 08:51:14
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 分支：master
- 档位（profile）：delivery
- 标准版本：1.8（skill 内部 `references/integration-standards.md`）

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：不适用
- 结论：未执行（不适用）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| （无） | 未执行（不适用） | 见下原因 |

## 关键风险

- 无（本项目无环境层，非缺陷）。

**未执行原因**：`.opencode/andops.yaml` 声明 `env: skip`，且项目未提供标准入口 `deploy/deploy.sh` → 无环境层、无运行时服务、无系统内测试资产。按 `integration-standards.md` §九 记「不适用（已声明 skip）」，不部署、不跑环境层测试。
