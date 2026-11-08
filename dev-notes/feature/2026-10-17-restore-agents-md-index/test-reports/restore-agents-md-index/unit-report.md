# 单元测试报告 restore-agents-md-index

- 时间：2026-10-17 11:23:46
- 应用：andops
- 分支：feature/restore-agents-md-index
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：47
- 通过：47
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 47 passed in 19.81s（变更前为 `1 failed, 46 passed`） |
| `python skills/_shared/tests/check_norms.py .` | pass | errors 0 / warnings 0（变更前 28 errors） |
| `python skills/_shared/tests/check_skill_copy_sync.py` | pass | 副本同步 0 处不一致 |
| `python skills/_shared/tests/check_no_action_verbs.py` | pass | 共享契约动作动词 0 处命中 |
| `python skills/_shared/tests/check_declaration_keys.py` | pass | 声明面键 0 处缺失 |
| `python skills/_shared/tests/check_no_loose_defaults.py` | pass | 默认常量散落 0 处命中（扫 34 文件） |
| `python skills/_shared/tests/check_base_definition.py` | pass | 基础定义不变量 0 处违规 |
| `openspec validate --all` | pass | 18 passed / 0 failed（18 items） |

## 关键风险

- 变更对象是**规范正文（根 `AGENTS.md`）**。按 `./norms/AGENTS-test.md` §一，规范正文的**内容**不属测试断言对象（归外部审计 / 归档一致性检查），故本层确定性证据落在**声明一致性**与**工具链回归**两侧：`check_norms.py` 判层归属 / 引用目标 / 章节锚 / 元数据；`_shared` 回归套件判工具链无回归。
- 「恢复到 8 天前全文」的理论风险（`norms/` 其后仍有演进，可能引入新的锚失联）已在规划期以临时树预验证排除（`git archive ca18e43^ AGENTS.md norms skills docs` → 检查器 errors=0），本期由实现后的 28 → 0 复验再次确认。
- 覆盖率未测量。

## 前置门禁判定（留痕）

- 入口门禁：`worktree_ops_gate.py --dir <worktree>` → `allowed=true`（落分支前为游离态 detached HEAD，非 master；落分支后为 `feature/restore-agents-md-index`）。
- change 完整性前置门禁：`worktree_merge_check.py --completeness-only` → `total 10 / done 10 / incomplete 0` → **complete** → 放行，无需人判。
  - 注：固化前 `worktree_branch_changes.py` 返回 `[]`（change 目录尚为 untracked，`diff master...HEAD` 不可见）；固化提交后复跑命中 `restore-agents-md-index`，status `complete`。
- 合并门禁档位：`worktree_merge_check.py --dir <worktree> --change restore-agents-md-index` → **`tier=1`**（`tasks.md` 无「实现」关键词任务）→ G3 测试完整性判定跳过，`allowed=true`、`reasons=[]`。
- 档位（profile）：默认 `delivery`；`layers` 按 `./norms/AGENTS-test.md` §一（unit 必跑；环境层按 `.opencode/andops.yaml` 的 `env: skip` 跳过）。
