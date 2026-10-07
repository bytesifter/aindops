# 系统内测试报告（master 集成验证）

- 时间：2026-10-07 16:01:59
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：D:/code/andops（master）
- 层级：系统内测试（integration）
- 执行状态：未执行（不适用）
- 档位（profile）：smoke

## 原因

1. 档位：`smoke` 下 master 集成验证口径为「仅 unit」，环境层不跑。
2. 项目侧：本仓库为规范体系 / skill 定义仓库，未提供标准入口 `deploy/deploy.sh`，`.opencode/andops.yaml` 的 `active` 未声明，无运行时服务可做系统内集成测试，仓库内亦无 integration 测试资产。

按 `norms/AGENTS-deploy.md` §七 ①（未声明）记「不适用」。

## 结论

系统内层未执行（不适用），非失败。
