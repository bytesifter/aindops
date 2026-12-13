# AINDops 1.3 文档地图

## 1. 定位与读者

- **本文**：`docs/` 的**文档地图（组合根）**——给文档分组、受众、权威入口与阅读路径；文档类型 / 落点 / 结构的规则权威在 `../norms/core/AGENTS-docs.md`（§1.2 / §1.3 / §1.8），本文只做投影。新增 / 移动 / 删除文档时先改本图，再改正文。
- **读者**：AINDops 维护者、项目接入者、操作者、决策者。
- **不覆盖**：规则正文见 `../norms/`；skill 行为见 `../skills/`；change 见 `../openspec/`；本文只做导航与类型投影，不复述内容。

## 2. 文档类型模型（6 类地图分组 + concepts 概念层）

| 类型 | 受众 | 回答的问题 | 规范类型（`AGENTS-docs` §1.3） | 权威入口 |
|---|---|---|---|---|
| **charter** | 决策者 | 为什么做、是什么、做到哪、还差什么 | 产品层（§1.3 未列，待裁决） | [charter.md](charter.md) |
| **architecture** | 维护者 / 决策者 | 系统是什么、怎么运转、未来怎么扩展 | 架构文档（业务 / 应用 / 部署 / 数据 / 技术 / 集成） | [architecture/system-model.md](architecture/system-model.md) / [architecture/compatibility.md](architecture/compatibility.md) |
| **technical** | 维护者 | 具体怎么做（schema / 契约 / 引擎） | 参考 / 教程 | [technical/mode-system/README.md](technical/mode-system/README.md) / [technical/report-renderer/README.md](technical/report-renderer/README.md) |
| **guide** | 项目方 / 操作者 | 怎么用、怎么接入、怎么扩展 | 教程文档 | [user-guide/operator.md](user-guide/operator.md) |
| **reference** | 所有人 | 查表（环 / 对象 / 矩阵 / schema / skill / 契约） | 参考文档 | [reference/loops.md](reference/loops.md) / [reference/objects.md](reference/objects.md) / [reference/skill-map.md](reference/skill-map.md) / [reference/norm-map.md](reference/norm-map.md) |
| **getting-started** | 新接入者 | 最短路径跑起来 | 入门文档 | [getting-started/quick-start.md](getting-started/quick-start.md) |
| **concepts** | 学习者 | 为什么这样设计（机制论证） | 概念文档 | [concepts/product-philosophy/README.md](concepts/product-philosophy/README.md) |

类型边界：

- **charter** 只回答 why / what / scope / status，不写机制细节。
- **architecture** 只回答系统模型与扩展边界，不写逐步操作与代码级细节；接口契约类文档不属架构，落 `reference/contracts/`。
- **technical** 只回答 how（schema / 契约 / 引擎），不重复愿景论证。
- **guide** 只回答怎么用 / 怎么接入 / 怎么扩展，不写内部设计论证。
- **reference** 只查表，不叙事。
- **getting-started** 只给最短路径，不展开深层设计。

## 3. 阅读路径（与 §1.8 四层产物分层正交）

| 路径 | 读者 | 顺序 | 目标 |
|---|---|---|---|
| **决策路径** | 决策者 | [charter.md](charter.md) → [architecture/system-model.md](architecture/system-model.md) → [architecture/compatibility.md](architecture/compatibility.md) | 30 分钟内回答“为什么做、是什么、未来怎么扩展” |
| **参考路径** | 维护者 / skill 作者 | [reference/loops.md](reference/loops.md) → [reference/objects.md](reference/objects.md) → [reference/skill-map.md](reference/skill-map.md) → [reference/norm-map.md](reference/norm-map.md) → [reference/contracts/README.md](reference/contracts/README.md) → technical 页 | 查五环、对象、skill、契约与 mode |
| **操作路径** | 项目方 / 操作者 | [user-guide/project-owner.md](user-guide/project-owner.md) → [user-guide/operator.md](user-guide/operator.md) → [getting-started/quick-start.md](getting-started/quick-start.md) | 接入、准出、准入、看管 |

本表是**受众阅读路径**；`./norms/core/AGENTS-docs.md` §1.8 的「对外层 / 顶层规划层 / 迭代层 / 落地层」是**产物分层**，两者坐标不同，不互相替代。

## 4. 目标目录树

```text
docs/
├─ README.md                         # 本文：文档地图
├─ charter.md                        # 决策层：为什么做、是什么、范围、现状
├─ concepts/                         # 概念文档：product-philosophy（产品理念）
├─ architecture/
│   ├─ README.md                     # 架构导航
│   ├─ system-model.md               # 决策层：五环 + 对象登记 + 6 权限 + 环间接口 + 扩展缝
│   ├─ data-model.md                       # 参考层：数据面（台账 / 证据 / 声明）
│   ├─ compatibility.md              # 决策层：Port / Adapter / 兼容矩阵 / 版本
│   ├─ deployment.md                 # 参考层：物理拓扑与参考 adapter
│   └─ technology.md                 # 参考层：技术栈与检查器
├─ technical/
│   ├─ mode-system/README.md         # mode 类型系统
│   ├─ assessment/README.md          # 准入准出判定器
│   ├─ report-renderer/README.md     # 报告渲染 / 校验
│   ├─ shared-engine/README.md       # 共享引擎
│   └─ norm-ownership/README.md      # 规范归属
├─ user-guide/
│   ├─ project-owner.md              # 项目接入
│   ├─ operator.md                   # 操作者
│   └─ maintainer.md                 # 维护者
├─ reference/
│   ├─ loops.md                      # 五环详情（一文件五节）
│   ├─ objects.md                    # 对象登记 + 生命周期（一文件五节）
│   ├─ mode-matrix.md                # skill × mode × 环
│   ├─ skill-map.md                  # 环资源清单：skill 层 + 机制层 + 判据层
│   ├─ norm-map.md                   # 规范地图：主题 × 层 × 加载 × 消费方
│   ├─ report-schemas.md             # 报告 schema 索引
│   └─ contracts/                    # 契约投影（接口 / 证据 / 声明 schema）
│       ├─ README.md
│       └─ 8 页
└─ getting-started/
    ├─ installation.md               # 安装
    └─ quick-start.md                # 快速开始
```

## 5. 文档清单与状态

状态口径：**已建** / **待建** / **待裁决**；产品层现状（半建 / 已建 / 未建）只在 [charter.md](charter.md) §七 维护，本文不复制。

| 文档 | 内容 | 状态 |
|---|---|---|
| [charter.md](charter.md) | 产品身份（名字 / 定义句 / 五环主语）、五环、权限、按环现状、范围 | 已建（读者 / 不覆盖已补） |
| [architecture/system-model.md](architecture/system-model.md) | 五环 + 环三部分 + 对象登记 + 6 权限 + 环间接口 + 扩展缝 | 已建 |
| [architecture/data-model.md](architecture/data-model.md) | 数据面：台账 / 证据 / 声明的模型、存储与流转 | 已建 |
| [architecture/compatibility.md](architecture/compatibility.md) | Port / Adapter、兼容矩阵、版本与一致性测试 | 已建 |
| [architecture/README.md](architecture/README.md) | 架构族导航 | 已建 |
| [architecture/deployment.md](architecture/deployment.md) | 物理拓扑、参考 adapter | 已建 |
| [architecture/technology.md](architecture/technology.md) | 技术栈 / 检查器 | 已建 |
| [reference/contracts/README.md](reference/contracts/README.md) + 8 页 | 契约族导航 + 8 个投影（接口 / 证据 / 声明 schema） | 已建 |
| [reference/loops.md](reference/loops.md) | 五环详情 | 已建 |
| [reference/objects.md](reference/objects.md) | 对象登记 + 生命周期 | 已建 |
| [reference/mode-matrix.md](reference/mode-matrix.md) | skill × mode × 环 | 已建 |
| [reference/skill-map.md](reference/skill-map.md) | 环资源清单（skill 层 + 机制层 + 判据层） | 已建 |
| [reference/norm-map.md](reference/norm-map.md) | 规范地图（主题 × 层 × 加载 × 消费方 + 缺口与规划） | 已建 |
| [reference/report-schemas.md](reference/report-schemas.md) | 报告 schema 索引 | 已建 |
| [technical/mode-system/README.md](technical/mode-system/README.md) | mode 级类型 | 已建 |
| [technical/assessment/README.md](technical/assessment/README.md) | 判定器 | 已建 |
| [technical/report-renderer/README.md](technical/report-renderer/README.md) | 报告渲染 / 校验 | 已建 |
| [technical/shared-engine/README.md](technical/shared-engine/README.md) | 共享引擎 | 已建 |
| [technical/norm-ownership/README.md](technical/norm-ownership/README.md) | 规范归属 | 已建 |
| [user-guide/project-owner.md](user-guide/project-owner.md) | 项目接入 | 已建 |
| [user-guide/operator.md](user-guide/operator.md) | 操作者 | 已建 |
| [user-guide/maintainer.md](user-guide/maintainer.md) | 维护者 | 已建 |
| [getting-started/installation.md](getting-started/installation.md) | 安装 | 已建 |
| [getting-started/quick-start.md](getting-started/quick-start.md) | 快速开始 | 已建 |
| [concepts/product-philosophy/README.md](concepts/product-philosophy/README.md) | 产品理念：坐标会换，判据不变（版本线 / 继承 / 代价 / 边界） | 已建 |
| `docs/charter.md` 类型 | charter 是否为 §1.3 独立类型 | 待裁决（B 只投影，不发明） |

## 6. 文档纪律

- **一文件一主题**：同一主题只在一处维护；其他文档只指针引用。
- **单一模型**：五环（含每环三部分）+ 对象登记 + 6 权限 + 环间接口 + 扩展缝只在 `architecture/system-model.md` 维护；其余文档做投影。
- **类型模型不在本文维护**：文档类型、落点与结构的权威在 `../norms/core/AGENTS-docs.md` §1.2 / §1.3 / §1.8，本文只做投影。
- **不复制规则**：docs 只解释与导航，规则正文在 `../norms/`，skill 行为在 `../skills/`。
- **不并存旧代**：docs 原地改写；上一代由 git 历史保留，不建并行目录；历史关系只在 `system-model.md` §10 说明。
- **抽象可指认**：每个抽象名词必须能指到一个对象、动作、门、证据或终态；指不到的删掉。
- **身份去标签**：产品身份句只写“是什么 / 做什么”，不用“原生 / 驱动 / 覆盖一切”一类标签；“AI”只在描述执行者或工具时出现。
- **闭环可判定**：闭环必须给出目的、触发、对象、负责、门、处置、证据、终态；不用“闭环”作形容词。
- **事实与判断分离**：已建 / 半建 / 未建是事实；未验证判断标“假设”，不写成熟度档位。
- **一页一主张**：顶层五分钟读完；细节下沉参考层；少用三段式、排比和整句加粗。
- **元数据**：每份文档 [必须] 含 `定位 / 读者 / 不覆盖`；[推荐] 含 `类型 / 权威 / 版本`；结尾 [必须] 含 `最后更新` 与 `版本`。
- **链接可达**：`docs/README.md` 的链接 [必须] 指向存在文件；待建文档标「待建」且不加链接。

**最后更新**：2026-11-30
**版本**：1.3.0
**相关文件**：[architecture/system-model.md](architecture/system-model.md)（系统模型）、[architecture/data-model.md](architecture/data-model.md)（数据面）、[architecture/compatibility.md](architecture/compatibility.md)（扩展与兼容）、[architecture/README.md](architecture/README.md)（架构导航）
