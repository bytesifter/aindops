# 单元测试报告 recast-and-doctor-into-and-readiness

- 时间：2026-10-11 21:35:57
- 应用：338194
- 分支：feature/recast-and-doctor-into-and-readiness
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：69
- 通过：69
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests skills/and-validate-article/tests -q` | pass | 69 passed in 0.68s |
| `python skills/_shared/tests/check_norms.py .` | pass | errors 0 / warnings 0（本变更触及规范正文 `norms/AGENTS-deploy.md`、`norms/AGENTS-code.md`） |
| `python skills/_shared/tests/check_skill_copy_sync.py` | pass | 副本同步 0 处不一致（本变更经 `and update` 同步 `.opencode/skills` 与 `.opencode/commands`） |
| `python skills/_shared/tests/check_declaration_keys.py` | pass | 声明面键 0 处缺失 |
| `python skills/_shared/tests/check_base_definition.py` | pass | 基础定义不变量 0 处违规 |
| `python skills/_shared/tests/check_no_action_verbs.py` | pass | 共享契约动作动词 0 处命中 |
| `python skills/_shared/tests/check_no_loose_defaults.py` | pass | 默认常量散落 0 处命中（扫 33 文件） |
| `bash -n`（本次改动的全部现存 shell 脚本，40 个） | pass | 语法检查全部通过（另有 2 个脚本属删除文件，不在检查范围） |
| `bash skills/and-readiness/scripts/checks/check.sh --json` | pass | andops（`env=skip`）→ `overall=ready`；五面诊断输出正确、`env` 被读取 |
| `openspec validate align-image-supply-and-config-declaration --strict` | pass | 退出码 0 |
| `openspec validate recast-and-doctor-into-and-readiness --strict` | pass | 退出码 0 |

## 关键风险

- 本分支同时携带两个 change：A `align-image-supply-and-config-declaration`（镜像与出网规范 + `and-machine` 镜像本地化 + CLI 声明面去 `active`）与 B `recast-and-doctor-into-and-readiness`（`and-doctor` → `and-readiness` 重画）。二者改动在同一工作区、不可干净拆分，故同分支交付。
- 变更以 **skill 行为正文 / 规范正文 / 项目声明约定 / shell 脚本** 为主；单元证据以 `_shared` 回归套件 + 规范一致性检查器 + `and-readiness` 就绪判定为主；覆盖率未测量。
- `and-readiness` 的 `check.sh` 与 `derive-namespace.sh` 为只读诊断 / 派生脚本，无环境依赖，本地即可验证。

## 前置门禁判定（留痕）

- 入口门禁：`worktree_ops_gate.py --dir <worktree>` → `allowed=true`（`feature/recast-and-doctor-into-and-readiness`，非 master）。
- 分支携带 changes：`worktree_branch_changes.py --base master` → `align-image-supply-and-config-declaration`（complete 19/19）∪ `recast-and-doctor-into-and-readiness`（complete 20/20）→ **全部 complete** → 放行，无需人判。
- 合并门禁档位：`worktree_merge_check.py --change recast-and-doctor-into-and-readiness` → **`tier=2`**（`tasks.md` 含「实现」关键词任务）。
- 档位（profile）取默认 `delivery`；`layers` 按 `./norms/AGENTS-test.md` §一（unit 必跑，环境层按声明 skip 跳过）。
