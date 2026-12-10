# Tasks

## 1. `.local/` 默认值条目（D-49）

- [x] 1.1 实现：`agents-defaults.yaml` `layout` 增 `local_private` 条目——`.local/learning-plan.md` 唯一源 + `notes/` / `cards/` / `cache/` 实测树形；缺省生效、可声明覆盖或「无此面」
- [x] 1.2 裁决：Q2 注入方式取低代价档（只加条目，不配套「入库路径独立计划文件」检测项），理由记 design D3

## 2. 回归与文档影响

- [x] 2.1 回归：YAML 解析通过（`layout` 键集含 `local_private`）；`check_norms.py .` 0 error / 12 warning（未新增）
- [x] 2.2 文档影响分析：改动在 `norms/agents-defaults.yaml`；不改 `openspec/config.yaml` context、不动根 `AGENTS.md` 路由表；无代码 / skill 改动
