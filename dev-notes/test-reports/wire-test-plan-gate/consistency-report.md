# change↔代码一致性核对报告 —— wire-test-plan-gate

- 时间：2026-11-04（qualify 闭环步骤 4）
- 档位（profile）：delivery
- 核对对象：前置门禁口径重取的 change 列表——`wire-test-plan-gate`（branch）、`add-host-liveness-probe`（diff）
- 结论：**可复核 CRITICAL 数：0**

## 核对方法

逐条对照 `openspec/changes/wire-test-plan-gate/specs/**/spec.md`（delta requirements）与实现面（skill 标准、共享引擎、测试、规范）；按 finding 的证据强度判定（仅带 `<file>:<lines>` 的 CRITICAL 停下）。

## wire-test-plan-gate

### and-feature-qualify delta（4 requirements）

| requirement | 实现证据 | 判定 |
|---|---|---|
| 前置门禁读取计划表态 | `verify-standards.md` §二（计划读面条款：查 `dev-notes/test-plans/<change>/README.md` 内嵌 ` ```test-stances `；[禁止] 关键词推断；段/层缺失视同 needed） | 一致 |
| 计划缺失提示补写并留痕 | 同上条款缺失分支（提示 + 指引 §1.3 + 留痕 + 不阻断；指纹已排除计划目录引用 §3.2） | 一致 |
| 表态驱动验证层装配 | §三优先级链（needed 逐义务单位取证 / not_needed 理由非空豁免 / 空理由视同 needed）+ §六义务覆盖条款 | 一致 |
| 层装配优先级链 | §三（显式输入 > 计划表态 > skill 默认；偏离留痕；计划缺失回落默认并留痕）+ `SKILL.md` 入参表与默认链 | 一致 |

### and-feature-admit delta（2 requirements）

| requirement | 实现证据 | 判定 |
|---|---|---|
| 指纹排除非被测产物目录 | `worktree_merge_check.py` `FINGERPRINT_EXCLUDES` 三目录；`test_code_fingerprint_ignores_plans_and_governance_dirs`（commit 进 HEAD 验证，先红后绿） | 一致 |
| 被测与一致性对象保持计入 | 同测试第三段（`skills/` 变更指纹仍变）；docs-consistency 断言对象未排除 | 一致 |

### 提案边界

非目标（入口 fail-fast / run 目录派生 / 归档补计划 / 空壳根因）均未越界实施；Impact 面与实际 17 文件改动一致。

## add-host-liveness-probe（沿用核对）

- 上轮 qualify 核对结论：可复核 CRITICAL 数 0（报告 `dev-notes/test-reports/add-host-liveness-probe/consistency-report.md`）。
- 本轮延续性证据：`git diff b51b0a3..master -- deploy/` 显示 master 侧 `deploy/deploy.sh` +171 行等为 align/localenv 收口轮**已验证内容**；本轮提交 `a810f6d` 未触碰 deploy / cli（17 文件清单零命中）。实现边界未被本轮改动，上轮结论沿用。

## finding 记账（均不阻断）

- **WARNING**（`skills/and-feature-qualify/references/verify-standards.md` §二计划读面条款）：「change 口径同前置门禁的携带 changes 列表」未明写「逐 change 循环读取」，多 change 场景依赖执行者展开。无行为缺陷（本轮已按逐 change 执行）。无位置证据之外的复核入口：`verify-standards.md:29`。处置：记账，可随下一轮 skill 标准修订一并收紧措辞。
- **SUGGESTION**（specs/and-feature-qualify R2 场景「补写发生在证据产出后」）：依赖 §3.2 排除面为前提，spec 文本已显式引用，无需行动。
- **注**：master 合并带入静态检查功能（AGENTS-test §4.4，merge_check 内 9 个新测试）；合并后引擎 59 测试全绿，排除面语义与新功能共存无冲突，delta 无需修订。
