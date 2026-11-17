# Tasks

## 1. 文档地图与根入口

- [x] 1.1 重写 `docs/README.md`：3.x 标题、6 类文档模型、决策层/参考层/操作层阅读路径、目标目录树（含 `architecture/compatibility.md`、`reference/loops.md`、`reference/objects.md`、`architecture/contracts/loop.md`、`lifecycle-object.md`），不再列 `loops/`、`lines/` 顶层目录；验证：`check_docs.py` 6 类文档行齐全，`docs/README.md` 不含 `2.x` 与 `loops/`、`lines/` 目录链接。
- [x] 1.2 重写 `docs/architecture/README.md`：阅读顺序改为 system-model → compatibility → reference/loops → reference/objects → contracts；删除树中不存在的 `contracts/safety.md`、`verification.md`；验证：文件内每条相对链接可达，树与实际文件一致。
- [x] 1.3 更新根 `README.md`：标题与定位改为“产研活动闭环系统”，补五环一句话；把 `docs/user-guide/ops-skills-manual.md` 链接改为 `docs/user-guide/operator.md`；验证：`grep -n "ops-skills-manual" README.md` 零命中，链接目标存在。

## 2. 顶层模型

- [x] 2.1 重写 `docs/charter.md`：产品身份、五环表、权限表、按环现状、范围、闭环八字段；删除“AI 原生 / AI 驱动 / L2-L4 / 自动驾驶 / 全链路 / 骨架不变 / 收口不在 7 环节”表述；验证：`grep -nE "AI 原生|AI 驱动|L[234]|自动驾驶|全链路|骨架不变" docs/charter.md` 零命中，五环名与八字段齐全。
- [x] 2.2 重写 `docs/architecture/system-model.md`：X=五环、Y=对象登记、6 权限、环间接口、扩展缝；环境环拆“基础设施 / 项目环境”两个子层；补“与 2.x 关系”但不复制 2.x 模型；验证：五环表 5 行、对象登记 5 行、权限 6 行、`基础设施（infra）` 出现，且 `grep -n "idy|elease"` 零命中。
- [x] 2.3 新建 `docs/architecture/compatibility.md`：Port/Adapter 定义、三个当前端口（deploy / host / infra）、观察项（scm / test / artifact / os / project-type / model-tool）、兼容矩阵、能力协商、一致性测试、版本策略；验证：三个端口各有契约要素（动词/输入/输出/证据/失败态），矩阵覆盖至少 8 个维度，且文内链接可达。

## 3. 参考层：五环与对象

- [x] 3.1 新建 `docs/reference/loops.md`：五节（定义/实现/环境/发布/运营），每节含目的、触发、对象、负责、门、处置、证据、终态、接口、现状；验证：五个二级标题齐全，每节九项齐全，环间接口与 system-model 一致。
- [x] 3.2 新建 `docs/reference/objects.md`：对象登记总表 + 五节（知识/交付/环境/治理/分发），每节含对象、状态链、owner、门、证据；环境对象的“基础设施 vs 项目环境”分栏；验证：五节齐全，总表与分节对象名一致，`and-machine-manage` 标注为历史名。
- [x] 3.3 迁移 `docs/architecture/lines/` 五篇内容到 `docs/reference/objects.md` 后删除旧文件；验证：`docs/architecture/lines/` 不存在，`grep -rn "architecture/lines" docs` 零命中，`objects.md` 保留五篇中的对象/owner/门/证据信息。
- [x] 3.4 清理全 docs 的旧 `lines/` 链接与“一线一文件”表述；验证：`grep -rn "lines/" docs` 零命中，`check_docs.py` 链接检查通过。

## 4. 契约投影

- [x] 4.1 更新 `docs/architecture/contracts/README.md`：契约族扩为 8 页（loop / lifecycle-object / report / evidence / declaration / ledger / reclaim / norm-ownership）；说明“模型契约权威在 system-model，行为契约权威在 skills references”；验证：8 行齐全，链接可达，无 `2.x`。
- [x] 4.2 新建 `docs/architecture/contracts/loop.md`：环契约投影，含八字段、准入判据、环间接口、状态；权威指向 `system-model.md` §3；验证：八字段齐全，`docs/architecture/contracts/loop.md` 链接可达，未复制 `reference/loops.md` 全文。
- [x] 4.3 新建 `docs/architecture/contracts/lifecycle-object.md`：A/B/C 三表指针、lifetime/owner、终态处置（reclaim / keep / promote / archive / release）；验证：A/B/C 均有指针，五种处置齐全，权威仍指向 `skills/_shared/references/lifecycle-object-contract.md`。
- [x] 4.4 适配 `docs/architecture/contracts/report.md` 与 `evidence.md`：报告类型加环维度，新增定义/发布/运营或通用 loop 报告；证据页加“环 → 证据”表（测试=实现环，评测=定义环传感器）；验证：两页均出现五环映射，报告页 8 类以外的新增项有状态标注。
- [x] 4.5 适配 `docs/architecture/contracts/ledger.md` 与 `reclaim.md`：台账加环锚与 F-73 指针；回收页加终态处置与“实现环主链 / 发布环 release”关系；验证：环锚字段存在，回收页五种处置与主链/旁路表述一致。
- [x] 4.6 适配 `docs/architecture/contracts/declaration.md` 与 `norm-ownership.md`：声明页写 mode 的 `环` 字段；规范归属页写“定义环产出 → 分发环”的自举缝；验证：两页各有一个 3.x 新增小节，且链接可达。

## 5. 技术与查表投影

- [x] 5.1 适配 `docs/technical/mode-system.md`：加 `环` 字段说明；`type` 仍为流程/能力；环是跨线活动组合，不是新 mode 类型；验证：文内出现五环名与 `环` 列示例，不再写“flow = 同线跨格子”作为唯一判据。
- [x] 5.2 适配 `docs/technical/assessment.md`：把判定器定位到实现环内部；判定/放行分离不变；验证：文内出现“实现环”，与 system-model / loops 链接可达。
- [x] 5.3 适配 `docs/reference/mode-matrix.md`：加 `环` 列，17 个 skill/mode 映射到五环；`and-machine-manage` 的线标 `环境.基础设施`，skill id 不改；验证：17 行不缺，`环` 列每行非空，`grep -n "环境.机器"` 零命中（历史说明除外）。
- [x] 5.4 适配 `docs/reference/report-schemas.md`：8 类扩为含定义/发布/运营或通用 loop 报告；表头加“环 / 缝”；验证：类型数与 `contracts/report.md` 一致，环列每行非空。
- [x] 5.5 适配 `docs/architecture/deployment.md`：三条时间线改为环境环的三个子阶段；补发布环物理提升；`机器` 作为基础设施对象，`deploy.sh` 标为参考 adapter；验证：文内出现“环境环 / 发布环 / 基础设施”，`grep -n "三时间线"` 零命中。
- [x] 5.6 适配 `docs/architecture/technology.md`：更新检查器与系统模型引用；补“环 / 契约”检查的后续项；验证：文内引用链接可达，无 `2.x` 单源表述。

## 6. 指南与入门

- [x] 6.1 适配 `docs/user-guide/operator.md`：把“一轮闭环”改为“实现环内部主链”；补定义/发布/运营入口；mode 表加环；验证：五环名出现，`grep -n "一轮闭环"` 零命中，链接可达。
- [x] 6.2 适配 `docs/user-guide/project-owner.md`：把“进入迭代”改为“进入定义环 / 实现环”；写清项目在每个环的入口与出口；验证：两环名与入口/出口字段出现，链接可达。
- [x] 6.3 适配 `docs/user-guide/maintainer.md`：把“加线”改为“加环 / 加对象”；补环文档与契约检查清单；mode 表加环字段；验证：新增清单覆盖 `reference/loops.md`、`reference/objects.md`、`contracts/loop.md`。
- [x] 6.4 适配 `docs/getting-started/quick-start.md`：3.x 最短路径；进入定义环 → 实现环；更新五环引用与版本；验证：文内五环名出现，旧 5 线引用零命中，链接可达。

## 7. 清理与一致性

- [x] 7.1 修正 `docs/README.md` 与 `docs/architecture/README.md` 的过期状态（charter 待做、lines 待建、quick-start 1.x、幻影 contracts）；验证：两页状态与磁盘实际文件一致。
- [x] 7.2 修正已知语义矛盾：`charter.md` 的“骨架不变/收口不在 7 环节”、`delivery.md` 的 release 归属（若该文已迁入 objects 则改 objects 对应节）、`knowledge.md` 的 `qualify/admit` vs `pre-qualify`（迁入 objects 后只保留一个 owner）、`environment.md` 的 `udit`、`system-model.md` 的 `idy/elease`；验证：对应 grep 零命中，owner 表述单一。
- [x] 7.3 全局清理旧词：`grep -rnE "AI 原生|AI 驱动|L[234]|自动驾驶|全链路|ops-skills-manual|architecture/lines|architecture/loops" docs README.md`；验证：除“与 2.x 关系/历史说明”外零命中。
- [x] 7.4 统一 3.x 版本与元数据：被改文档的“最后更新”改为实施日、“版本”改为 3.x；未改的支撑页保留原版本并在 docs/README 标“3.x 未改”；验证：`check_docs.py` 元数据检查通过。

## 8. 集成验证

- [x] 8.1 跑 `python skills/_shared/tests/check_docs.py .`，验证输出 `[docs] OK`、退出码 0。
- [x] 8.2 跑 `openspec validate redefine-product-theme --strict`，验证退出码 0、`skip_specs` 生效。
- [x] 8.3 跑链接与目录核对：`docs/architecture/lines/`、`docs/architecture/loops/` 不存在；`docs/README.md` 的树与实际目录一致；所有 Markdown 相对链接可达。
- [x] 8.4 按“去 AI 味”清单人工复核顶层三篇：身份句无标签、权限表存在、闭环八字段可判定、事实/判断分离、一页一主张；验证：复核记录写入本 change 的完成说明（不新增文档）。

## Workflow follow-up

- 归档前按项目要求完成准出 / 准入；本 change 为 docs-only，测试档位按 `AGENTS-test.md` 记“不适用”或静态检查。
- `norms/AGENTS-glossary.md` 的“环 / 对象 / 基础设施 / 自举”词条同步另开 change，不在本 change 范围。
- 是否给 2.x 打 `v2.0-baseline` tag、是否把 `and-machine-manage` 改名为 `and-infra-manage`，均另案决定。
