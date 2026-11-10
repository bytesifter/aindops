# 系统内测试报告 restore-norm-consistency-gate

- 时间：2026-10-07 15:23:52
- 应用：andops
- 分支：feature/restore-norm-consistency-gate
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：未执行

## 说明

- 本变更为**规范体系自身变更**（新增确定性检查器 + 根 `AGENTS.md` §六 声明 + `and-norm-audit` Step1 协议），**无运行时产物、无目标环境** → 部署与环境相关层测试**不适用**，记「未执行」（不阻断闭环）。
- 项目未提供标准入口 `deploy/deploy.sh`，`.opencode/andops.yaml` 的 `active` 仍为占位 → 部署按 deploy-contract §五 ① 记「未执行」。

## 关键风险

- 无环境层对象；风险集中在规范一致性判定逻辑，已由单元层 `check_norms.py` + 注入样本反向验证覆盖。
