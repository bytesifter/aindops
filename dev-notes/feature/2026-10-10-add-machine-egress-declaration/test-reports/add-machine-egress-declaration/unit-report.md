# 单元层测试报告 —— add-machine-egress-declaration

> 对象：`skills/and-machine/`（本分支改动的 lib / checks / provision 共 12 个脚本 · 清单）+ 两 change 制品 + 运行期副本。
> 说明：交付物为 **bash 脚本 + 规范/skill 文本**，无传统"单元测试套件"；本层记录**本地、零基础设施**的确定性校验（等价单元层）。
> 分支：`feature/add-machine-egress-declaration`（含耦合 change `fix-and-machine-provision-cache-contract`）｜ 2026-10-10。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 脚本语法 | `bash -n`（Git Bash）逐文件 | 12 | 12 | 0 |
| 规范一致性 / 协作套件 | `python -m pytest skills/_shared/tests` | 42 | 42 | 0 |
| 副本同步 | `check_skill_copy_sync.py` | 1 | 1（0 不一致） | 0 |
| 共享契约·动作动词 | `check_no_action_verbs.py` | 1 | 1（0 命中） | 0 |
| 共享契约·默认常量 | `check_no_loose_defaults.py` | 1 | 1（0 命中，扫 31 文件） | 0 |
| 契约校验 | `openspec validate add-machine-egress-declaration` | 1 | 1 | 0 |
| 契约校验 | `openspec validate fix-and-machine-provision-cache-contract` | 1 | 1 | 0 |

**合计：用例 59，通过 59，失败：0。**

## 覆盖率

- **脚本语法覆盖**：本分支改动脚本 12/12（100%）。
- **行为覆盖**：**0%** —— 运行时行为（真机 `repair` / DNS 自愈）不在单元层覆盖。

## 关键风险

1. **[高] 脚本无自动化行为测试**：`and-machine` 脚本仅有语法 / 静态校验；行为正确性依赖真机（见旁证 / tasks 证据）。
2. **[中] Windows CRLF 环境**：本机 `core.autocrlf=true` 会把仓库 LF 脚本检出为 CRLF，直接管道目标机 bash 会触发 `$'\r'`；副本同步闸门（`check_skill_copy_sync`）守 0 不一致，真机验证经 LF 归一化副本完成（未改仓库）。
3. **[低] 目标机 bash 版本**：校验在 Windows Git Bash 完成，目标机为 Ubuntu 26.04（bash 5.x）。

## 旁证（非本层结论）

本分支改动后在共享测试机 101 上实跑 `repair` 多次全 PASS（configure 全段 + 就绪判定），并完成 egress DNS 自愈闭环——作为行为正确性的**真机旁证**，详见对应 change 的 tasks 证据与 e2e 报告附记。

**最后更新**：2026-10-10 ｜ **版本**：1.0
