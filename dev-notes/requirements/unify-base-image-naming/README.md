# 需求：unify-base-image-naming

> 本文件是 change `unify-base-image-naming` 的 per-change 需求视图，
> 提取自迭代需求 `../../requirements/add-runner-go-image/README.md`（R-4）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准，[禁止] 在此引入母本之外的需求。
> 落地层契约：`openspec/changes/unify-base-image-naming/`（proposal / design / tasks）。

## 需求清单

| 序号 | 需求 | 优先级 | 判据摘要 | 来源 |
|------|------|--------|----------|------|
| R-4 | norms 内「应用构建基座」概念**唯一写法**为「基础镜像」，旧写法 `base 镜像` 入旧名台账防回潮 | P1 | `check_skill_contracts.py` 旧名扫描 0 命中；`check_norms.py` errors=0 | 母本 R-4 |

## 判据明细

- `norms/AGENTS-deploy.md` 五处共七点「base」名词写法改「基础镜像」（§三:90、§三:141 两处、§十:267、§十:273、§十:278）。
- `norms/AGENTS-glossary.md`:50 词条名「应用 base 镜像」改为「应用基础镜像」（词条正文与指针不变）。
- `norms/retired-names.yaml` 登记旧写法（词级台账，`since: 2026-11-05`），由 `check_skill_contracts.py` 旧名扫描机械拦回潮。
- `FROM` / `base` 作为 Dockerfile 关键字的语境不改（代码语汇豁免）；不碰语义，只换词面。
