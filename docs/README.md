# AndOps 1.3 文档地图

## 1. 定位与读者

- **本文**：`docs/` 的**文档地图（组合根）**——定义 1.3 的文档类型、受众、权威与阅读路径。新增 / 移动 / 删除文档时先改本图，再改正文。
- **读者**：AndOps 维护者、项目接入者、操作者、决策者。
- **不覆盖**：规则正文见 `../norms/`；skill 行为见 `../skills/`；change 见 `../openspec/`；本文只做导航与类型约束，不复述内容。

## 2. 文档类型模型（6 类）

| 类型 | 受众 | 回答的问题 | 权威入口 | 状态 |
|---|---|---|---|---|
| **charter** | 决策者 | 为什么做、是什么、做到哪、还差什么 | [charter.md](charter.md) | 1.3 已建 |
| **architecture** | 维护者 / 决策者 | 系统是什么、怎么运转、未来怎么扩展 | [architecture/system-model.md](architecture/system-model.md) / [architecture/compatibility.md](architecture/compatibility.md) | 1.3 已建 |
| **technical** | 维护者 | 具体怎么做（schema / 契约 / 引擎） | [technical/mode-system.md](technical/mode-system.md) / [technical/report-renderer.md](technical/report-renderer.md) | 1.3 部分已建 |
| **guide** | 项目方 / 操作者 | 怎么用、怎么接入、怎么扩展 | [user-guide/operator.md](user-guide/operator.md) | 1.3 已建 |
| **reference** | 所有人 | 查表（环 / 对象 / 矩阵 / schema / skill / 机制承载） | [reference/loops.md](reference/loops.md) / [reference/objects.md](reference/objects.md) / [reference/skill-map.md](reference/skill-map.md) | 1.3 已建 |
| **getting-started** | 新接入者 | 最短路径跑起来 | [getting-started/quick-start.md](getting-started/quick-start.md) | 1.3 已更新 |

类型边界：

- **charter** 只回答 why / what / scope / status，不写机制细节。
- **architecture** 只回答系统模型与扩展边界，不写逐步操作与代码级细节。
- **technical** 只回答 how（schema / 契约 / 引擎），不重复愿景论证。
- **guide** 只回答怎么用 / 怎么接入 / 怎么扩展，不写内部设计论证。
- **reference** 只查表，不叙事。
- **getting-started** 只给最短路径，不展开深层设计。

## 3. 三层阅读路径

| 层 | 读者 | 顺序 | 目标 |
|---|---|---|---|
| **决策层** | 决策者 | [charter.md](charter.md) → [architecture/system-model.md](architecture/system-model.md) → [architecture/compatibility.md](architecture/compatibility.md) | 30 分钟内回答“为什么做、是什么、未来怎么扩展” |
| **参考层** | 维护者 / skill 作者 | [reference/loops.md](reference/loops.md) → [reference/objects.md](reference/objects.md) → [reference/skill-map.md](reference/skill-map.md) → [architecture/contracts/README.md](architecture/contracts/README.md) → technical 页 | 查五环、对象、skill、契约与 mode |
| **操作层** | 项目方 / 操作者 | [user-guide/project-owner.md](user-guide/project-owner.md) → [user-guide/operator.md](user-guide/operator.md) → [getting-started/quick-start.md](getting-started/quick-start.md) | 接入、准出、准入、看管 |

顶层只保留三篇决策文档；五环与对象的逐条细节在参考层，不在顶层展开。

## 4. 目标目录树

```text
docs/
├─ README.md                         # 本文：文档地图
├─ charter.md                        # 决策层：为什么做、是什么、范围、现状
├─ architecture/
│   ├─ README.md                     # 架构导航
│   ├─ system-model.md               # 决策层：五环 + 对象登记 + 6 权限 + 环间接口 + 扩展缝
│   ├─ compatibility.md              # 决策层：Port / Adapter / 兼容矩阵 / 版本
│   ├─ contracts/                    # 参考层：契约投影
│   │   ├─ README.md
│   │   ├─ loop.md
│   │   ├─ lifecycle-object.md
│   │   ├─ report.md
│   │   ├─ evidence.md
│   │   ├─ declaration.md
│   │   ├─ ledger.md
│   │   ├─ reclaim.md
│   │   └─ norm-ownership.md
│   ├─ deployment.md                 # 参考层：物理拓扑与参考 adapter
│   └─ technology.md                 # 参考层：技术栈与检查器
├─ technical/
│   ├─ mode-system.md                # mode 类型系统
│   ├─ assessment.md                 # 准入准出判定器
│   ├─ report-renderer.md            # 报告渲染 / 校验
│   ├─ shared-engine.md              # 共享引擎
│   └─ norm-ownership.md             # 规范归属
├─ user-guide/
│   ├─ project-owner.md              # 项目接入
│   ├─ operator.md                   # 操作者
│   ├─ maintainer.md                 # 维护者
│   └─ windows-nginx-frontdoor.md    # 本地前门
├─ reference/
│   ├─ loops.md                      # 五环详情（一文件五节）
│   ├─ objects.md                    # 对象登记 + 生命周期（一文件五节）
│   ├─ mode-matrix.md                # skill × mode × 环
│   ├─ skill-map.md                  # 环资源清单：skill 层 + 机制层
│   └─ report-schemas.md             # 报告 schema 索引
└─ getting-started/
    ├─ installation.md               # 安装
    └─ quick-start.md                # 快速开始
```

## 5. 文档清单与状态

| 文档 | 内容 | 状态 |
|---|---|---|
| [charter.md](charter.md) | 产品身份、五环、权限、按环现状、范围 | 1.3 已建 |
| [architecture/system-model.md](architecture/system-model.md) | 五环 + 对象登记 + 6 权限 + 环间接口 + 扩展缝 | 1.3 已建 |
| [architecture/compatibility.md](architecture/compatibility.md) | Port / Adapter、兼容矩阵、版本与一致性测试 | 1.3 已建 |
| [architecture/README.md](architecture/README.md) | 架构族导航 | 1.3 已建 |
| [architecture/contracts/README.md](architecture/contracts/README.md) + 8 页 | 契约族导航 + 8 个投影 | 1.3 已建 |
| [architecture/deployment.md](architecture/deployment.md) | 物理拓扑、参考 adapter | 1.3 已对齐 |
| [architecture/technology.md](architecture/technology.md) | 技术栈 / 检查器 | 1.3 已对齐 |
| [technical/mode-system.md](technical/mode-system.md) | mode 级类型 | 1.3 已适配 |
| [technical/assessment.md](technical/assessment.md) | 判定器 | 1.3 已适配 |
| [technical/report-renderer.md](technical/report-renderer.md) | 报告渲染 / 校验 | 1.3 未改 |
| [technical/shared-engine.md](technical/shared-engine.md) | 共享引擎 | 1.3 未改 |
| [technical/norm-ownership.md](technical/norm-ownership.md) | 规范归属 | 1.3 未改 |
| [user-guide/project-owner.md](user-guide/project-owner.md) | 项目接入 | 1.3 已适配 |
| [user-guide/operator.md](user-guide/operator.md) | 操作者 | 1.3 已适配 |
| [user-guide/maintainer.md](user-guide/maintainer.md) | 维护者 | 1.3 已适配 |
| [user-guide/windows-nginx-frontdoor.md](user-guide/windows-nginx-frontdoor.md) | 本地前门 | 1.3 未改 |
| [reference/loops.md](reference/loops.md) | 五环详情 | 1.3 已建 |
| [reference/objects.md](reference/objects.md) | 对象登记 + 生命周期 | 1.3 已建 |
| [reference/mode-matrix.md](reference/mode-matrix.md) | skill × mode × 环 | 1.3 已适配 |
| [reference/skill-map.md](reference/skill-map.md) | 环资源清单（skill 层 + 机制层）：skill 目标态 28 + 远期占位 + 三已建环机制层清单 | 1.3 已适配 |
| [reference/report-schemas.md](reference/report-schemas.md) | 报告 schema 索引 | 1.3 已适配 |
| [getting-started/installation.md](getting-started/installation.md) | 安装 | 1.3 未改 |
| [getting-started/quick-start.md](getting-started/quick-start.md) | 快速开始 | 1.3 已更新 |

## 6. 文档纪律

- **一文件一主题**：同一主题只在一处维护；其他文档只指针引用。
- **单一模型**：五环 + 对象登记 + 6 权限 + 环间接口 + 扩展缝只在 `architecture/system-model.md` 维护；其余文档做投影。
- **不复制规则**：docs 只解释与导航，规则正文在 `../norms/`，skill 行为在 `../skills/`。
- **不并存旧代**：docs 原地改写；上一代由 git 历史保留，不建并行目录；历史关系只在 `system-model.md` §10 说明。
- **抽象可指认**：每个抽象名词必须能指到一个对象、动作、门、证据或终态；指不到的删掉。
- **身份去标签**：产品身份句只写“是什么 / 做什么”，不用“原生 / 驱动 / 覆盖一切”一类标签；“AI”只在描述执行者或工具时出现。
- **闭环可判定**：闭环必须给出目的、触发、对象、负责、门、处置、证据、终态；不用“闭环”作形容词。
- **事实与判断分离**：已建 / 半建 / 未建是事实；未验证判断标“假设”，不写成熟度档位。
- **一页一主张**：顶层五分钟读完；细节下沉参考层；少用三段式、排比和整句加粗。
- **元数据**：每份文档 [必须] 含 `定位 / 读者 / 不覆盖`；[推荐] 含 `类型 / 权威 / 版本`；结尾 [必须] 含 `最后更新` 与 `版本`。
- **链接可达**：`docs/README.md` 的链接 [必须] 指向存在文件；待建文档标「待建」且不加链接。

**最后更新**：2026-11-21
**版本**：1.3.0
**相关文件**：[architecture/system-model.md](architecture/system-model.md)（系统模型）、[architecture/compatibility.md](architecture/compatibility.md)（扩展与兼容）、[architecture/README.md](architecture/README.md)（架构导航）
