# 单元测试报告 master

- 时间：2026-10-17 23:10:03
- 应用：andops
- 分支：master
- 档位（profile）：delivery
- 标准版本：1.8（skill 内部 `references/integration-standards.md`）

## 摘要

- 用例数：108（pytest 101 + 确定性检查 7）
- 通过：108
- 失败：0
- 覆盖率：未统计（项目未接入覆盖率工具，不计失败）
- 结论：pass（另有 1 项检查因本机无 bash 记「未执行」，见「关键风险」）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 75 passed（退出码 0） |
| `python -m pytest skills/and-article-validate/tests -q` | pass | 26 passed（退出码 0） |
| `check_base_definition.py` | pass | [4.5] 基础定义不变量：0 处违规 |
| `check_declaration_keys.py` | pass | [4.3] 声明面键校验：0 处缺失 |
| `check_no_action_verbs.py` | pass | [4.1] 共享契约动作动词：0 处命中 |
| `check_no_loose_defaults.py` | pass | [4.2] 默认常量散落：0 处命中（扫 34 文件） |
| `check_skill_copy_sync.py` | pass | [4.4] 副本同步：0 处不一致（上一轮 6 处漂移已由并入分支收敛） |
| `check_skill_residue.py` | pass | [skill-residue] 残留探测：0 处命中 |
| `check_norms.py .` | pass | errors 0 / warnings 0 |
| `openspec validate --all` | pass | 16 passed / 0 failed（另含 INFO：2 个待归档 change 的 spec delta 预告归档拒绝，见集成收口报告「异常」） |
| `cli: node node_modules/typescript/bin/tsc --noEmit -p tsconfig.json` | pass | 退出码 0 |
| `bash -n`（`skills/` + `.opencode/skills/` shell 脚本） | 未执行 | 本机无可用 bash（Git Bash 未安装；WSL 未启用），静态语法检查无法执行 |

## 关键风险

- **[低] shell 静态语法检查缺口**：本机当前无可用 bash，`bash -n` 未执行。本轮并入的 shell 脚本变更（`skills/and-machine-manage/**` 未在本轮合并；本轮合并仅 Python / TS / Markdown 变更）未被该项覆盖；建议在具备 bash 的机器上补跑。
- **[中] 两个 complete change 归档被 openspec 拒绝**：`fix-qualify-completeness-gate-determinacy`（delta 目标 `and-qualify`）与 `recast-and-machine-into-ai-native-capability`（delta 目标 `and-machine`）的 spec delta 指向已被改名退役的旧能力 ID，`openspec archive` 拒绝（`target spec does not exist`）。非本轮合并引入（改名联动副产物），需新迭代修正 delta 能力 ID 后再归档。

**说明**：master 集成验证的单元层证据（`.opencode/andops.yaml` 声明 `env: skip` 仅跳过环境层，unit 仍跑）。
