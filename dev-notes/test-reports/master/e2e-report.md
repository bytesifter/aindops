# 端到端测试报告（master 集成验证）

- 时间：2026-10-07 16:01:59
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：D:/code/andops（master）
- 层级：端到端测试（e2e）
- 执行状态：未执行（不适用）
- 档位（profile）：smoke

## 原因

1. 档位：`smoke` 下 master 集成验证口径为「仅 unit」，e2e 不跑。
2. 项目侧：未提供标准入口 `deploy/deploy.sh`，无 `active` 活跃环境可部署，无可部署运行时，亦无 e2e 测试资产。

按 `norms/AGENTS-deploy.md` §七 ①（未声明）记「不适用」。

## 结论

端到端层未执行（不适用），非失败。
