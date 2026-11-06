# 需求：add-capability-unit-selection

> 本文件是 change `add-capability-unit-selection` 的 per-change 需求视图，
> 提取自迭代需求 `../../requirements/add-runner-go-image/README.md`（R-1）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准，[禁止] 在此引入母本之外的需求。
> 落地层契约：`openspec/changes/add-capability-unit-selection/`（proposal / design / tasks）。

## 需求清单

| 序号 | 需求 | 优先级 | 判据摘要 | 来源 |
|------|------|--------|----------|------|
| R-1 | `and-machine-manage` 支持**能力单元选择**：供给 / 修复可按 `--only <单元>` 窄路径执行，选择集按 `pre` 前置闭包展开，risk 档门禁生效 | P0 | 窄选择集执行的单元集合 = 指名单元 ∪ 其 pre 闭包；risk=env 单元未经确认不执行（`capabilities.tsv` 声明驱动） | 母本 R-1 |

## 判据明细

- 选择集 = 指名单元 ∪ `pre` 传递闭包；拓扑序只在选择集内排布，未指定单元不执行。
- 闭包内 `risk=env` 单元照旧触发确认单 + 回执两段式（HOLD / 退出码 3）；选择只能**缩小**计划，[禁止] 放大、[禁止] 绕过闸门。
- 缺省（不给 `--only`）保持整集供给语义，向后兼容；`--plan` 与 `--only` 经唯一入口转发。

## 背景

修任何一个普通能力单元都须先付一次环境级破坏的价：计划恒含 `ensure-k8s`（risk=env），2026-11-05 在 101 上实测到「为 buildkitd CPU 配额险些抹掉 6 个租户命名空间」的完整链条。缺的是**选择型供给**能力面（详见落地契约 proposal「Why」）。
