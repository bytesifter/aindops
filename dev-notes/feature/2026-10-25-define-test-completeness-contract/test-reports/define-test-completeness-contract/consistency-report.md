# change↔代码一致性核对报告 —— define-test-completeness-contract

- 核对时间：2026-10-25（and-feature-qualify 验证闭环步骤 4）
- 核对对象：`feature/define-test-completeness-contract`（提交 `0477217`）
- 档位（profile）：`delivery`

## 结论

**可复核 CRITICAL 数：0**

## 前置门禁留痕（verify-standards §二）

| 门禁 | 判定 | 依据 |
|------|------|------|
| 执行入口 | 放行 | `worktree_ops_gate.py --dir .` → `allowed: true`（游离态 worktree，非 master；固化时落 `feature/define-test-completeness-contract`） |
| change 完整性 | `complete` | `worktree_branch_changes.py`（口径 = 工作树未跟踪 change 目录）取唯一 change `define-test-completeness-contract`（10/10）；`worktree_merge_check.py --completeness-only` 判 `complete` |
| 本地镜像同步 | 已同步 | 本轮改动命中 `skills/`（`skills/and-feature-qualify/references/verify-standards.md`）→ 运行 `local_copy_sync.py`，二次运行 `mirrored: 0` 幂等确认（会话运行期副本 = 本轮改的 skill） |

## 一致性核对（宿主逐 change 喂入，本步重取口径 = 同唯一 change）

change 声明（proposal / design / tasks）与实现逐项对照，全部有 `<file>:<lines>` 级实现证据：

| 声明 | 实现证据 |
|------|---------|
| 任务 1.1 计数口径条款 | `norms/AGENTS-test.md:103` |
| 任务 1.3 接口清单核对条款 | `norms/AGENTS-test.md:109` |
| 任务 1.2 场景覆盖门禁行 | `norms/AGENTS-test.md:150` |
| 任务 1.4 载体语言条款 | `norms/AGENTS-test.md:181` |
| 任务 1.5 元数据 2.3 | `norms/AGENTS-test.md:186`；`check_norms.py` errors=0（apply 阶段与收口前各跑一次） |
| 任务 2.1 verify-standards 指针 | `skills/and-feature-qualify/references/verify-standards.md:121`（纯指针，未复制正文） |
| 任务 2.2 镜像副本同步 | `.opencode/skills/and-feature-qualify/references/verify-standards.md` 与源 diff 为空（`mirrored: 0`） |
| 任务 3.1 接口清单裁决落盘 | `openspec/config.yaml:21-22`；design Open Question 已裁决回填 `openspec/changes/define-test-completeness-contract/design.md:61` |
| 改动边界 | 提交 `0477217` 共 9 文件，全部在 proposal 授权范围内，无越界改动 |

### finding

无（无 CRITICAL / WARNING / SUGGESTION）。

## 记账（不阻断闭环）

- **e2e 首跑 fail（18:58:11）为调用形态假失败，非本轮改动缺陷**：e2e 首跑经 `./deploy.sh test --layer e2e`（相对路径）驱动，入口内 `ENTRY_PATH="${BASH_SOURCE[0]}"` 保持相对路径，而脚本头部 `cd "${REPO_ROOT}"` 后，e2e 内嵌子调用 `bash "${ENTRY_PATH}" build` 在仓库根下找不到文件 → 127 → 判「演练步失败：build」。改用绝对路径驱动后全动词演练 pass（19:00:25，同指纹 `8e5e4e0a`）。首跑留档见 `runs/20261025-185811-8e5e4e0/e2e/`。
- **存量脆弱点登记（另案建议）**：`deploy/deploy.sh` 的 `ENTRY_PATH` 未绝对化，相对路径驱动时 e2e 自闭环必假失败。属 `add-deploy-domain` 实现域，不在本 change 范围，未修改；建议后续 change 将其改为 `ENTRY_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/deploy.sh"`。

## 分层证据（G3 输入，latest/）

| 层 | status | 计数 | 指纹 |
|----|--------|------|------|
| unit | pass | 128/128 | `8e5e4e0a…` |
| systest | pass | 16/16 | `8e5e4e0a…` |
| e2e | pass | 全动词演练（build → up → check → smoke → recycle ×2） | `8e5e4e0a…` |

本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入；G3 只消费 latest/ 三层的 `summary.json`。

**最后更新**：2026-10-25
