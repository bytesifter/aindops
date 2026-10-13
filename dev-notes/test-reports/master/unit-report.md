# 单元测试报告 master

- 时间：2026-10-13 08:51:14
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 分支：master
- 档位（profile）：delivery
- 标准版本：1.8（skill 内部 `references/integration-standards.md`）

## 摘要

- 用例数：73
- 通过：73
- 失败：0
- 覆盖率：未统计（项目未接入覆盖率工具，不计失败）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests skills/and-validate-article/tests -q` | pass | 73 passed（退出码 0；含本轮并入 `test_readiness_m0.py` 4 例） |
| `check_base_definition.py .` | pass | [4.5] 基础定义不变量：0 处违规 |
| `check_declaration_keys.py .` | pass | [4.3] 声明面键校验：0 处缺失 |
| `check_norms.py .` | pass | errors 0 / warnings 0 |
| `check_no_action_verbs.py .` | pass | [4.1] 共享契约动作动词：0 处命中 |
| `check_no_loose_defaults.py .` | pass | [4.2] 默认常量散落：0 处命中（扫 33 文件） |
| `check_skill_copy_sync.py .` | pass | [4.4] 副本同步：0 处不一致（`skills/` ↔ `.opencode/skills/`） |
| `openspec validate --all` | pass | 13 passed / 0 failed |
| `cli: tsc --noEmit -p cli/tsconfig.json` | pass | 退出码 0（local typescript） |
| `bash -n`（`skills/` + `.opencode/skills/` 全部 shell 脚本，58 个） | pass | 全部退出码 0（Git Bash，含本轮改动脚本） |

## 关键风险

- 无。本 master 含本轮合并的 `align-readiness-with-entry-local-model`（`and-readiness` 就绪面判据归正为环境就绪 + 落实 §七③ 位置态；同步 `norms/AGENTS-deploy.md` §七）；单元层与契约校验全绿。

**说明**：master 集成验证的单元层（`.opencode/andops.yaml` 声明 `env: skip` 仅跳过环境层，unit 仍跑）证据。
