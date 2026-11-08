# 单元测试报告 add-exec-env-declaration

- 时间：2026-10-10 21:06:11
- 应用：338194
- 分支：feature/add-exec-env-declaration
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：43
- 通过：43
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 43 passed in 0.65s |
| `python skills/_shared/tests/check_norms.py .` | pass | errors 0 / warnings 0（本变更触及规范正文 `norms/AGENTS-deploy.md`） |
| `python skills/_shared/tests/check_skill_copy_sync.py` | pass | 副本同步 0 处不一致（本变更经 `and update` 同步 `.opencode` 副本） |
| `python skills/_shared/tests/check_declaration_keys.py` | pass | 声明面键 0 处缺失 |
| `python skills/_shared/tests/check_base_definition.py` | pass | 基础定义不变量 0 处违规 |
| `python skills/_shared/tests/check_no_action_verbs.py` | pass | 共享契约动作动词 0 处命中 |
| `python skills/_shared/tests/check_no_loose_defaults.py` | pass | 默认常量散落 0 处命中（扫 33 文件） |
| `bash skills/and-doctor/scripts/checks/check.sh --json` | pass | L0–L4 全 PASS（含新增 L4 执行环境面），退出码 0 |

## 关键风险

- 本变更以 **skill 行为正文 / 项目声明约定 / 规范正文** 为主（另含 `check.sh` 少量只读检测逻辑）；单元证据以 `_shared` 回归套件 + 规范一致性检查器 + `and-doctor` 就绪判定为主；覆盖率未测量。
- 新增 L4 检测依赖 `git check-ignore`：非 git 仓场景按「跳过忽略校验」放行（已实现），避免下游非仓环境误判红。

## 前置门禁判定（留痕）

- 入口门禁：`worktree_ops_gate.py --dir <worktree>` → `allowed=true`（游离态入口，非 master）。
- 分支携带 changes：`add-exec-env-declaration`（`worktree_branch_changes.py`）→ **`complete`（12/12）** → 放行，无需人判。
- 合并门禁档位：`worktree_merge_check.py --change add-exec-env-declaration` → **`tier=1`、`allowed=true`**（`tasks.md` 无「实现」关键词任务）→ G3 不适用。
- **顺带修正（留痕）**：`and update` 同步修复了 `.opencode/commands/and-tidy.md` 的**既存陈旧漂移**（其 description 落后于 `skills/and-tidy/SKILL.md`）——该漂移在本轮 HEAD 即已存在，属工具面副本同步的副产物，非本 change 描述内容。
