# 迭代需求：align-norm-four-layers

- 分支：feature/align-norm-four-layers
- 批次：2026.11.26

## 需求清单

- R-1 四层模型成文：根 `AGENTS.md` §二 合并为层归属唯一权威表（core / flow / team / project + 偏离权），契约 §一 降为指针，两条覆盖公式退役
- R-2 规范归位与命名统一：`AGENTS-code` / `article` / `notebook` / `feishu` 与 business 3 份、语言默认 6 份迁入 `norms/team/`；`code-*.md` 统一命名 `AGENTS-code-<lang>.md`；`agents-defaults.yaml` 移至 `norms/` 根取值面
- R-3 team 单源指针送达：项目根模板增 team / project 双指针，CLI 退役规范复制链（`deployDefaultNorms` / `.andops-norms.json`），`--force-norms` 转空操作
- R-4 存量副本迁移：`and update` 一次性迁移旧 `norms/business/` / `norms/defaults/`（已改副本移入 `norms/project/`，未改删除，判不了保留记因），幂等且支持 `--dry-run`
- R-5 project 层脚手架：`and init` 建 `<项目>/norms/project/`（说明性 README），`and update` 不写其中内容
- R-6 机械面收敛：`check_norms` 选区改类型元数据 + 按基址归属检查；新增 `check_norm_map` 三方对拍；17 处断链、16 处旧层名、2 份缺元数据、1 个幽灵脚本归零
- R-7 文档与规范地图：norm-ownership 两份重写、project-owner 增「项目特例」章、objects 分发边界改写、4 处微调、新增 `docs/reference/norm-map.md` 并登记文档地图
- R-8 兼容性声明：`compatibility.md` 记 3.x BREAKING（层名 / 目录 / 参数 / 副本机制）与迁移口径

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 判据唯一权威是后续一切归位的裁决基础；两份清单对撞 6 份文件，不合并则机械面无法收敛 |
| R-2 | P0 | 归位是偏离权模型的物理落点；不同步命名统一则 checker 选区无法切换 |
| R-3 | P0 | 副本无指针可达（副本没人读）是本次探索实证的结构缺陷；指针送达是 team 层成立的前提 |
| R-4 | P0 | 破坏性变更不加迁移会断存量项目升级路径；「验证成本 × 风险」最高的一项 |
| R-5 | P1 | project 层落点必需，但脚手架实现小、风险低 |
| R-6 | P1 | 机械面是防回潮的保证，随 R-1/R-2 落地即可；五项归零是收口断言 |
| R-7 | P1 | 文档投影与地图服务于人读面，不阻断机械收口 |
| R-8 | P1 | 兼容性口径是准入证据，随 R-3/R-4 写定 |

## 判据摘要

- R-1：`AGENTS.md` §二 恰 4 层六列；`norms/` 每个成员在表内出现且仅出现一次（`check_norm_map` 0 差）；契约内无三类表、无 `>` 公式
- R-2：`norms/business/` 与 `norms/defaults/` 不存在；`norms/team/` 含 13 份规范；旧名 `code-*.md` 引用 0 命中
- R-3：模板渲染样例含两段指针；`cli` 单测全绿；`--force-norms` 零写入（空操作告警）
- R-4：夹具项目迁移后落点正确、二次计划 actionable=0（幂等）；`--dry-run` 输出「规范副本」清单
- R-5：新项目 init 后 `norms/project/README.md` 存在；`and update` 对该目录 0 写入
- R-6：六检查器（norms / norm_map / core_snapshot / skill_contracts / docs / copy_sync）exit 0；五项计数（归属冲突 / 断链 / 旧层名 / 缺元数据 / 幽灵脚本）均为 0
- R-7：文档内 `business 约定` / `默认值层` / 副本哈希 / 旧公式 0 命中；`check_docs` exit 0；19 份契约在 norm-map 逐份有行
- R-8：`compatibility.md` 含「规范层模型 3.x 迁移（BREAKING）」条目与迁移口径指针

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 接入 AndOps 的目标项目 | 升级后 `and update` 自动迁移旧副本（未改删除、已改移入 `norms/project/`）；模板刷新增两段指针 | 是 | 无（迁移内置于 `and update`，无独立下游 change） |

