# 需求采集样例（只读演练）

> 样例演练，不是正式台账；源文件未改。commit `e03035866ccd077ec6a5ccc4b10942a33c1181f5`。
> 范围：`docs/README.md`、`docs/charter.md`、`skills/and-version-release/SKILL.md`、`dev-notes/backlog.md`。

## 1. 结论

- 采到 **1 个 F**（docs 状态漂移）、**1 个 D**（发布能力为空，但台账已存在 D-03）。
- D-03 已由 `backlog.md` 覆盖；F-1 未登记。
- 不评分、不写台账；交 `and-workitem-ledger`。

## 2. 真实度

| 检查项 | 结果 | 证据 | 处理 |
|---|---|---|---|
| `docs/README` charter 状态 | 写「2.x 重写待做（P6）」 | `docs/README.md:13` | F-1 |
| charter 实际版本 | 2.0 | `docs/charter.md` 末尾 `版本：2.0` | F-1 证据 |
| `check_docs.py` | rc=0（不覆盖状态语义） | 命令输出 | 无 |

## 3. 能力清单（声明层）

| 能力 / 方向 | 声明位置 | 状态 |
|---|---|---|
| 发布能力（版本 / tag / 流水线） | `docs/charter.md` §六「未建」；`dev-notes/backlog.md:18` D-03 | 占位 / 缺失 |
| 需求采集（D/F） | W6 proposal / design | 本轮新建 |

## 4. 现实差距

| 编号 | 类型 | 声明 / 现状 | 证据 | 判断 |
|---|---|---|---|---|
| F-1 | F | README 说 charter 待重写；charter 已是 2.0 | `docs/README.md:13` / `docs/charter.md` 版本 2.0 | 状态漂移 |
| D-1 | D | 发布能力已声明「未建」；`and-version-release` 仍是占位 | `skills/and-version-release/SKILL.md:1-10` | 能力缺失，已存 D-03 |

## 5. 台账候选

| 候选 | 类型 | 证据 | 现状 | 建议去向 | 台账状态 |
|---|---|---|---|---|---|
| F-1 docs/README charter 状态 | F | `docs/README.md:13` | 状态与 charter 2.0 不一致 | `and-workitem-ledger` 登记 | 未登记 |
| D-1 发布能力 | D | `skills/and-version-release/SKILL.md` | 占位 | D-03 | 已存在 |

## 6. 变更覆盖矩阵

| 候选 | 现有 change | 覆盖状态 | 缺口 |
|---|---|---|---|
| F-1 | 无 | 未覆盖 | docs 状态修正 |
| D-1 | 无（W6 只做采集） | 未覆盖 | 发布能力另立 D-03 |

## 7. 附录

- 本轮只读；未写 `issues.md` / `backlog.md`。
- 报告样例落 `dev-notes/feature/2026.11.15-add-requirement-harvest/test-reports/`。
- 真实运行应落 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`；本文件仅作 W6 演练留痕。

**最后更新**：2026-11-15
**版本**：0.1
