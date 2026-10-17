# 分层测试报告模板（and-feature-qualify）

本模板是 **and-feature-qualify 分层测试报告结构的唯一权威**。报告落 `dev-notes/test-reports/<feature>/`：`unit-report.md` / `integration-report.md` / `e2e-report.md`（每层一份，未执行也落一份并记「未执行」）。

**与门禁的接口**：`失败：<数字>` 字段被 `and-feature-admit` 的合并门禁（`worktree_merge_check.py`）解析，用于判定该层 `pass/fail`；「未执行」标记判为承诺未兑现。字段格式 [禁止] 变更。

**人读＋契约**：报告是人读证据（摘要 / 明细 / 关键风险），结构与三份报告模板同风格；上面两个机器字段为**契约**，[禁止] 随排布调整而改动。

```markdown
# <层>测试报告 <feature>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 应用：<projectID>
- 分支：<feature/<change>>
- 档位（profile）：delivery / smoke
- 标准版本：<references/verify-standards.md 版本>

## 摘要

- 用例数：<N>
- 通过：<N>
- 失败：<数字>              <!-- 门禁解析字段，格式固定 -->
- 覆盖率：<x%>
- 结论：pass / fail / 未执行

## 明细（smoke 档可省略）

| 用例 | 结果 | 备注 |
|------|------|------|
| <name> | pass / fail | <...> |

## 关键风险

- <...>
```

## 填写规则

- **摘要**：必填；`失败：<数字>` 格式固定（门禁依赖）；无失败写 `失败：0`。
- **未执行**：该层未跑 → 结论写「未执行」，并说明原因（如无环境 / e2e 按需未跑）。
- **档位**：`delivery` 出「摘要 + 明细」；`smoke` 只出「摘要」（明细可省）。
- 报告 [必须] 随分支提交入库（证据留存 + 远端可消费）。

**最后更新**：2026-10-09
**版本**：1.1
