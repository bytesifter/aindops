# 迭代技术方案：add-capability-unit-selection

> 决策全文唯一权威：`../../openspec/changes/archive/2026-11-06-add-capability-unit-selection/design.md`（D1-D6、被否方案、Risks / Trade-offs；change 已于 master 收口归档）；需求见 `../requirements/add-capability-unit-selection/README.md`（R-1…R-5）
> 本页为迭代层方案总览（决策摘要），体例依据 `norms/AGENTS-docs.md` §1.8
> 最后更新：2026-11-06

## 决策摘要

| 决策 | 内容 | 需求锚 |
|------|------|--------|
| D1 | 选择集 = 指名单元 + `pre` 传递闭包；拓扑序 = 全集序上的过滤结果（不对新集合重排，杜绝第二排序权威漂移） | R-1 |
| D2 | 闸门输入 `ENV_UNITS` 取值域由整集收窄到选择集；闭包保证环境级单元无法被规避；[禁止] `--no-gate` / `OWNER_GATE=off` 类后门 | R-2 |
| D3 | 选择失败一律 fail-closed：未建单元、`--only` 空值、清单解析不出 → 直接 `die`，[禁止] 静默回落整集 | R-1 |
| D4 | 就绪判定口径不收窄：`check` 仍判整机就绪，报告标注执行范围（本次动的 vs 整机现状） | R-5 |
| D5 | 唯一入口 `machine.sh` 转发 `--plan` / `--only`（纯派发缺口，与 `--only` 同属选择型供给表达面，记入本 change） | R-4 |
| D6 | 缺省语义零变更（`AM_ONLY` 为空走现行整集路径，一行不改）——回归红线 | R-3 |

## 被否方案（摘要）

- 自由挑单元（无闭包）→ 会排出缺 `ensure-runtime` 的 `ensure-k8s`，把「缺前置」误报成单元失败。
- `--no-gate` / 调用级关闸 → 等于给闸门开后门；`OWNER_GATE` 语义是机主在自己的机器上关闸，不是某次调用想快一点。

## 风险与缓解（摘要）

窗台效应（`--only` 被当日常绕过工具）、报告口径混淆（窄供给 + 整机 check 双态并存）、`--plan` 转发后暴露面变大（仅只读打印，风险可忽略）。缓解与全文见 design.md。
