# 迭代需求：2026.11.17-redefine-product-theme

- 分支：feature/redefine-product-theme
- 批次：2026.11.17

## 需求清单

- R-1 把 docs 顶层收为三篇：`charter.md`、`architecture/system-model.md`、`architecture/compatibility.md`，分别回答为什么 / 是什么 / 怎么扩展。
- R-2 把五环与对象生命周期的细节下沉到 `reference/loops.md` 与 `reference/objects.md`；删除 `architecture/lines/` 一线一文件结构，旧链接零残留。
- R-3 去掉旧身份标签与借来的成熟度叙事；统一 3.x 文档身份、权限表、闭环八字段、基础设施（infra）用词与根 `README.md`。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 顶层模型是产品与文档的共同根；不先定，后续投影无法对齐。 |
| R-2 | P0 | 旧线文档与新模型冲突；不迁移会留下两套分类。 |
| R-3 | P1 | 身份与用词决定读者理解；放在模型定稿后统一清理。 |

## 判据摘要

- R-1：三份顶层文档存在且 `check_docs.py` 链接可达；`system-model.md` 含五环、对象登记、6 权限、环间接口、扩展缝。
- R-2：`docs/architecture/lines/` 不存在；`grep -rn "lines/" docs` 零命中；`reference/loops.md` 五节、`reference/objects.md` 五节。
- R-3：`grep` 旧词零命中（历史关系除外）；`基础设施（infra）` 出现；根 `README.md` 无旧链接；`openspec validate --strict` 通过。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
