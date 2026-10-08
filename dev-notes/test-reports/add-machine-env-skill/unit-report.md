# 单元层测试报告 —— add-machine-env-skill

> 对象：`skills/and-machine/`（SKILL.md / references / scripts 共 27 文件）；以及 CLI 改动（`cli/src/opencode.ts`）。
> 说明：本 change 的交付物为 **bash 脚本 + 规范/skill 文本 + CLI**，无传统"单元测试套件"；
> 本层报告记录**可确定性执行的静态校验**（等价于单元层：本地、便宜、零基础设施）。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 脚本语法 | `bash -n`（Git Bash）逐文件 | 26 | 26 | 0 |
| payload 合成 | `am_pipe_payload` 桩（`am_ssh_pipe`→`cat`）验证「基线清单+netprep+teardown+payload」合成 | 2 | 2 | 0 |
| 引导层 | 仓库根定位 / `active` 解析 / 机器配置加载 / 默认值 / 结果 JSON 格式 | 5 | 5 | 0 |
| 基线判据 | `am_baseline_repos` / `am_baseline_images` / `am_dl` 变体兜底派生 | 4 | 4 | 0 |
| 共享契约检查器 | `check_no_action_verbs` / `check_no_loose_defaults` / `check_declaration_keys` / `check_skill_copy_sync` | 4 | 4（0 命中） | 0 |
| 规范一致性套件 | `python -m pytest skills/_shared/tests` | 42 | 42 | 0 |
| 契约校验 | `openspec validate add-machine-env-skill` | 1 | 1 | 0 |

**合计：用例 84，通过 84，失败：0。**

## 覆盖率

- **脚本语法覆盖**：26/26 脚本（100%）。
- **行为覆盖**：**0%** —— 脚本的运行时行为不在单元层覆盖（无 mock 目标机）。

## 关键风险

1. **[高] 脚本无自动化测试**：`scripts/` 26 个文件仅有语法/合成级校验；行为正确性依赖集成层（`integration-report.md`）与端到端层。
2. **[中] 静态校验无法覆盖远端语义**：`ssh` 前缀、`nerdctl`/`kubectl` 子命令、镜像命名变体等只能靠真机暴露（首验共暴露并修复 6 处，见集成层）。
3. **[低] 类 Unix 依赖**：本层校验在 Windows Git Bash 完成，目标机为 Ubuntu 26.04（bash 5.x）；空数组+`set -u` 等已按 bash≥4.4 规避。

**最后更新**：2026-10-08 ｜ **版本**：1.0
