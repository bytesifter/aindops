# Proposal

## Why

设计审计 F-3 的三件余项（F-41，28/P2）现场已收窄为一件：

1. `docs/` 下已无 `windows-nginx-frontdoor.md`（grep 0 命中），文件已迁 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`——**已消解**；
2. `docs/technical/` 已有五个 topic 子层（`mode-system/` / `assessment/` / `report-renderer/` / `shared-engine/` / `norm-ownership/`，`docs/README.md:97-101` 按子层引用）——**已消解**；
3. `docs/architecture/` 仍缺 `norms/core/AGENTS-docs.md` §1.2 要求的**数据**类文档（该枚举把「数据」列为必备），且 `docs/reference/objects.md` 五类对象无「数据」类，枚举归属未裁决——**未闭合**。

不闭合的后果：架构文档类型枚举不完整，设计审计每轮记「缺数据类」；「数据」到底是文档视图还是第六类对象无口径，后续对象模型与文档模型都可能各自解释。

## What Changes

- **新增 `docs/architecture/data-model.md`**（数据类架构文档）：回答数据模型 / 存储 / 数据流转——git-native 数据面（台账事件流 = 真相、两本投影 = 只读投影、证据与声明 = 文件制品；无数据库、无消息中间件、无运行时服务），写入者 / 读取者 / 生命周期 / 失效面。
- **`docs/architecture/README.md`** 阅读顺序与目录树纳入 `data-model.md`；**`docs/README.md`** 文档清单增一行。
- **裁决「数据」= 架构文档视图，不是第六类对象**：`docs/reference/objects.md` 加一条枚举归属注记——数据载体（事件流 / 投影 / 证据 / 声明 / manifest）归知识 / 交付 / 治理 / 分发四类对象；五类对象表与 `norms/core/lifecycle-object-contract.md` 不动。
- **①/② 只记录消解证据**（grep / 目录清单），不再改文；避免按已消解项做空。

## Capabilities

无——文档体系补齐，不改变产品行为；`.openspec.yaml` 已设 `skip_specs: true`。

## Impact

- **新增**：`docs/architecture/data-model.md`。
- **修改**：`docs/architecture/README.md`（阅读顺序 + 目录树）、`docs/README.md`（文档清单）、`docs/reference/objects.md`（枚举归属注记 + 页脚版本）。
- **checker**：`check_docs.py`（6 类文档行 / 元数据 / 相对链接）与 `check_norms.py` 回归。
