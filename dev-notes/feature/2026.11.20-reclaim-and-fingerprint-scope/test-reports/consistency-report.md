# 一致性核对报告（change ↔ 代码）

- 迭代：2026.11.20-reclaim-and-fingerprint-scope
- 分支：feature/reclaim-and-fingerprint-scope
- 核对时间：2026-11-20 23:35（apply / qualify 轮）
- 档位：delivery
- 可复核 CRITICAL 数：0
- 核对对象（本步重取，未复用前置门禁快照）：`converge-fingerprint-exclude-face`、`upgrade-session-delete-channel`、`converge-unclean-target-worktree-reclaim`

## 结论

三个 change 的声明项均可在代码 / 规范面找到落地位置，**无带 `<file>:<lines>` 证据的 CRITICAL**，按 standards §三 判定继续闭环。

## findings

### CRITICAL

- 无（无带位置证据的 CRITICAL）。

### WARNING

- 无位置证据 · `machine_pinning` advisory 命中 1 条：`openspec/changes/converge-unclean-target-worktree-reclaim/proposal.md:9` 引用了真实机器上的历史路径（`dev-notes/governance/...` 报告与本地 / 目标机对象）。形态为**历史事实引用**而非取值指令，判据 `norms/AGENTS-deploy.md` §九 三态里属 `dated` 邻近情形；advisory 非阻断，合规判定交 `and-feature-assess`。

### SUGGESTION

- 无位置证据 · 三处 apply 阶段的溢出已在本轮任务面显式留痕（change 2 的 5.1 / 5.2 改写为「口径落标准 + 实跑交 master 治理轮」；change 3 的演练记录落迭代目录而非 `dev-notes/governance/`；会话契约变更同步改写 2 个既有单测）。建议由 admit 收敛时一并复核其表述是否需要回写规范。

## 声明项 ↔ 落地位置对照

| change | 声明行为 | 落地位置 |
|---|---|---|
| converge-fingerprint-exclude-face | 排除面增 `changes` / `lifecycle.json` | `skills/_shared/worktree_merge_check.py`（`FINGERPRINT_EXCLUDES`） |
| converge-fingerprint-exclude-face | 规范与实现口径统一（docs/articles 不计入、三件套计入） | `norms/AGENTS-test.md` §3.2「代码指纹」段 |
| upgrade-session-delete-channel | `delete-session` phase 扩 `discard / tidy`、前置增「代码工作已入 git」 | `skills/_shared/references/lifecycle-object-contract.md`（B 表 `delete-session` 行 / DAG / 阶段 owner 表） |
| upgrade-session-delete-channel | tidy 可删已归档会话、授权批量化 | `skills/and-env-tidy/SKILL.md`、`governance-standards.md`、`skills/and-feature-discard/references/discard-standards.md`、`reclaim-contract.md` §一、`safety-redlines.md` §二 |
| converge-unclean-target-worktree-reclaim | 演练记录与关闭依据 | `dev-notes/feature/2026.11.20-reclaim-and-fingerprint-scope/drill-reclaim.md`；台账关闭归 admit |

**最后更新**：2026-11-20
**版本**：0.1
