# 迭代测试计划：2026.11.17-redefine-product-theme

- 分支：feature/redefine-product-theme
- 批次：2026.11.17

## 覆盖取舍

- R-1 / R-2 / R-3 均为文档结构与用词变更，无运行期行为；不用 unit / systest / e2e，改用静态检查与人工复核。
- 静态检查：`check_docs.py` 覆盖 6 类文档行、元数据、链接、旧 taxonomy 残留；`openspec validate --strict` 覆盖 change 工件；`grep` 覆盖旧词与旧目录残留。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本轮只改 docs 与根 README，无代码 / 引擎 / 脚本行为；静态检查已覆盖结构、链接与元数据。"
  - layer: systest
    stance: not_needed
    reason: "无部署、无运行时、无接口调用；文档变更不产生系统内测试对象。"
  - layer: e2e
    stance: not_needed
    reason: "无端到端用户路径、无环境部署；文档变更以静态检查与人工复核验收。"
```

## 通过标准

- R-1：`python skills/_shared/tests/check_docs.py .` 退出码 0，输出 `[docs] OK`。
- R-2：`docs/architecture/lines/` 不存在；`grep -rn "lines/" docs` 零命中；`reference/loops.md` 与 `reference/objects.md` 五节齐全。
- R-3：旧词 grep 零命中（`system-model.md` §10 历史关系除外）；`openspec validate redefine-product-theme --strict` 退出码 0。
