# 迭代：G3 判定器输出附「重验指引」字段

本迭代为 G3 合并门禁引擎（`skills/_shared/worktree_merge_check.py`）的判定输出新增 `reverify` 重验指引块：阻断时透出重验事实基座（期望指纹 / 义务层 / 机器指针 / 主干落后数），放行时为 `null`；不参与判定、不是豁免通道，修复诊断唯一权威仍是 `reasons`。

## 关联与产物

| 项 | 值 |
|----|----|
| 关联 change | `add-g3-reverify-guidance` |
| 分支 | `feature/add-g3-reverify-guidance`（基点 origin/master@abb1b0e） |
| 改动面 | 引擎 + 单测 + 双 skill 声明与版本 + 装配副本镜像 |
| 三件套 | `requirements.md` / `design.md` / `test-plan.md` |
| 测试证据 | `test-reports/`（qualify 轮回传） |

身份与批次以页脚为权威（`norms/AGENTS-docs.md` §1.8：目录名只是投影，页脚才是权威）。

---

**分支**：feature/add-g3-reverify-guidance
**批次**：2026.11.10
