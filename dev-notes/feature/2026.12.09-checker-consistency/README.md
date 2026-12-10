# 迭代：checker-consistency（检查器与守卫一致性）

- **定位**：批次 `2026.12.09-checker-consistency` 的落地迭代。承载 4 个 change，解决「同一事实多处声明、守卫把声明位写死」这一类缺陷。
- **范围**：台账批次⑤ 七条 → 本条迭代实际承载 **6 条** + 4 个 change；`F-106` 经实测已修完（`AGENTS-skill.md:22` 示例已是 `provision`、`mode-matrix.md:5` 已是 29 个 `aind-*`、计数断言已存在），未纳入本迭代，交 master 侧关闭。
- **承接**：台账四行 `已派发` / `已立项` 指向本迭代，承接三段见 `dev-notes/issues.md` / `dev-notes/backlog.md` 对应行。

## change 清单与台账映射

| change | 覆盖台账项 | 主题 |
|---|---|---|
| `guard-norm-fact-claims` | `F-112` / `F-146` / `F-148`（复议触发点已命中）/ `F-169` | 规范声明面与实况对拍 + `norm-path-existence` 守卫 |
| `align-governance-report-shape` | `F-177` | 治理报告 schema 与骨架权威裁决（双源分离 + 补结果节） |
| `define-audit-face-applicability` | `F-42` | 审计面三态适用性判据 + 豁免原则 |
| `extend-machine-pin-scope` | `F-58` | 机器取值口径扩到 specs + 豁免声明化 |

## 待交接（master 侧）

- **`F-106` 关闭**：本迭代不纳入，需经 `aind-workitem-close` 关闭并记「已修未动」。
- **台账去向名对账**：派发时按条目逐个写入拟立名（`clarify-skill-file-version-format` / `generalize-skill-count-assertion` / `align-governance-report-schema-headers` 等），与本迭代实际 4 个 change 名不一致；需 master 侧以 `update` 事件把承接 `change` 字段对齐到上表 4 个名。
- **三件套**：`requirements.md` / `design.md` / `test-plan.md` 尚未起草，交 `aind-iteration-draft` 派生草案后由人确认分层表态。

## 说明

- 迭代与 worktree / 分支不绑定：本迭代的 change 由下方清单声明，分支名只作执行场地。
- 证据寻址默认落在本目录 `test-reports/`。

**批次**：2026.12.09
**change 清单**：guard-norm-fact-claims, align-governance-report-shape, define-audit-face-applicability, extend-machine-pin-scope
**内容面**：mixed
**分支**：feature/checker-consistency
**最后更新**：2026-12-09
**版本**：1.0
