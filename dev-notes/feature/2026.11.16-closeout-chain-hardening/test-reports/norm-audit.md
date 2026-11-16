# 内容面审计报告（norm 面）

- 迭代：2026.11.16-closeout-chain-hardening
- 审计对象：本迭代实际改动的规范文件（`norms/AGENTS-test.md`、`docs/**`、`skills/_shared/references/**`、四份 skill 的 SKILL 与 references）
- 审计能力：`and-norm-audit` 八维度判据（只读，不自动修）
- 审计时刻：2026-11-16
- 判定档位（`profile`）：delivery

## 可复核 CRITICAL 数：0

## 一、确定性项（五检查器 rc）

| 检查器 | rc | 备注 |
|--------|----|------|
| `check_norms.py .` | 0 | 参数 = 仓库根（**不是** `norms` 目录；后者会产生 20 项「文件缺失」假红） |
| `check_contracts.py` | 0 | OK |
| `check_skill_contracts.py` | 0 | 四面 / 旧名 / 模态 / 章结构 / frontmatter / 模板声明 / 模式 / 收口链全部 0 命中 |
| `check_docs.py` | 0 | OK |
| `check_no_action_verbs.py` | 0 | L3 契约无危险动作字面 |

## 二、八维度结论

| # | 维度 | 结论 |
|---|------|------|
| 1 | 归属与加载 | 通过。新契约 `closeout-orchestration.md` 落 L3 层（`_shared/references/`）；四份 SKILL 共引用 20 处（qualify 7 / admit 7 / tidy 3 / discard 3） |
| 2 | 交叉引用 | 1 处断链（W1）+ 1 处锚写法不一（W2），其余指针可达 |
| 3 | 边界与重复 | **通过（重点 a/b 均过）**：(a) 无第二份安全地板（orchestration 明写「唯一正文仍是 safety-redlines」，未搬红线条款）；(b) 四份 SKILL 的 8 个标志句 0 命中，判据正文已清 |
| 4 | 内部一致性 | **通道与终态核查自洽（重点 c 通过）**：四项核查对三通道统一适用；两处轻度不一致（W4 / S6） |
| 5 | 可执行性 | 通过。§三 取证命令经两次演练修正到可用形态（`--ignored=matching -uall` + `!! 目录/` 二次展开） |
| 6 | 元数据 | 2 处未更新（W3）+ 2 处既有缺失（S8） |
| 7 | 语言政策 | 通过。模态闭集一致、技术术语保留英文 |
| 8 | 时效性 | 通过（除 W3 的两处） |

## 三、findings（准出前处置）

| 编号 | 级别 | 位置 | 内容 | 处置 |
|------|------|------|------|------|
| W1 | WARNING | `closeout-orchestration.md:74` | 表格写 `../reference/*-contract.md`，实际契约在**同目录** `./*-contract.md`（读者照抄会断链） | **未修（转入下轮）**：修它需改 `skills/_shared/references/` → 提交后代码指纹变更 → 三层证据全部失效并须重跑。记入待修清单 |
| W2 | WARNING | `norms/AGENTS-test.md:128` | 锚写法不一：同段 `§五` 与 `§7` 混用，按既有惯例应为 `§七` | 同上（`norms/` 不在指纹排除面） |
| W3 | WARNING | `gate-rubric.md` / `evidence-contract.md` 尾部 | 本迭代改了内容但「最后更新 / 版本」未更新（仍 2026-11-13 / 2.0） | 同上 |
| W4 | WARNING | `gate-rubric.md:48,52` vs `closeout-orchestration.md:37` | `code` 内容面口径两处语义不一 | 同上 |
| S5 | SUGGESTION | `safety-redlines.md:35` vs `:40` | 三通道声明动作字面归消费 skill，但 upstream 误拒处置序列仍留完整动作 | 同上 |
| S6 | SUGGESTION | `safety-redlines.md:33` | 判据③ 枚举漏「已修改件」 | 同上 |
| S7 | SUGGESTION | `closeout-orchestration.md:5` | 引用基准风格与相邻契约不一致 | 同上 |
| S8 | SUGGESTION | `reclaim-contract.md` / `inventory-contract.md` | 缺「最后更新 / 版本」字段（**既有缺失**，非本迭代引入） | 同上 |

- **统一处置理由（重要）**：以上 8 项全部落在 `skills/_shared/references/` 或 `norms/`，两者**都不在** `code_fingerprint` 的排除面（排除面 = `test-reports / governance / archive / docs / articles`）。在这些文件上提交任何修改都会改变代码指纹，使本轮已通过的 unit / e2e / static 证据**全部失效**并须重跑取证。
- **去向**：转入下一轮（触碰这两处契约时顺带修正），或由 `and-feature-admit` 收口时按台账登记。本轮**不为 0 CRITICAL 的 WARNING / SUGGESTION 触发整套重跑**。

## 四、结论

- 八维度**无 CRITICAL**；三项重点（无第二份安全地板 / SKILL 无跨 skill 重复正文 / 三通道与四项核查自洽）全部通过。
- 4 WARNING + 4 SUGGESTION 已逐条带位置记录并有统一去向，不阻断准出。

**最后更新**：2026-11-16
**版本**：0.1
