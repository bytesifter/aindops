# 架构族导航

## 1. 定位与读者

- **本文**：`docs/architecture/` 的**架构族导航**——说明架构文档回答什么问题、先读哪篇、各文档的边界。
- **读者**：AINDops 维护者、架构评审者、需要理解系统结构的决策者。
- **不覆盖**：具体规则见 `../../norms/`；skill 行为见 `../../skills/`；文档类型模型见 `../README.md`。

## 2. 阅读顺序

| 顺序 | 文档 | 回答的问题 | 状态 |
|---|---|---|---|
| 1 | [system-model.md](system-model.md) | 五环 + 对象登记 + 6 权限 + 环间接口 + 扩展缝是什么 | 1.3 单一权威 |
| 2 | [data-model.md](data-model.md) | 台账 / 证据 / 声明的数据模型、存储与流转是什么 | 1.3 已建 |
| 3 | [compatibility.md](compatibility.md) | 部署 / 宿主 / 基础设施如何替换；兼容矩阵与版本 | 1.3 已建 |
| 4 | [../reference/loops.md](../reference/loops.md) | 每个环的目的、触发、对象、门、处置、证据、终态 | 1.3 已建 |
| 5 | [../reference/objects.md](../reference/objects.md) | 每类对象的生命周期、owner、门、证据 | 1.3 已建 |
| 6 | [../reference/contracts/README.md](../reference/contracts/README.md) | 环 / 对象 / skill 之间交接什么、证据是什么（参考层，不属架构类型） | 1.3 已建 8 页 |
| 7 | [deployment.md](deployment.md) | 物理拓扑与参考 adapter | 1.3 已对齐 |
| 8 | [technology.md](technology.md) | 技术栈与检查器 | 1.3 已对齐 |

## 3. 架构文档边界

- **system-model** 只定义坐标系与边界：五环、对象登记、权限、环间接口、扩展缝；不写每环操作步骤。
- **data-model** 只定义数据面：台账 / 证据 / 声明的数据模型、存储与流转；不写对象生命周期（归 `../reference/objects.md`）。
- **compatibility** 只定义扩展与兼容：Port / Adapter、兼容矩阵、能力协商、一致性测试、版本；不写具体 adapter 实现。
- **reference/loops** 是五环的详细契约；**reference/objects** 是对象登记与生命周期的详细契约。
- **contracts/** 属参考层，落在 `../reference/contracts/`；写声明 / 证据 / 校验，不写 skill 编排，不属架构文档类型。
- **deployment / technology** 是支撑视图，分别回答物理分布与技术栈；不重复模型。
- **不复制旧代模型**：架构正文只保留 system-model 一套坐标；旧代由 git 历史保留，不在工作区并存。

## 4. 架构文档清单

```text
architecture/
├─ README.md              # 本文
├─ system-model.md        # 单一权威：五环 + 环三部分 + 对象登记 + 6 权限 + 环间接口 + 扩展缝
├─ data-model.md                # 数据面：台账 / 证据 / 声明
├─ compatibility.md       # 扩展与兼容：Port / Adapter / 矩阵 / 版本
├─ deployment.md          # 物理拓扑与参考 adapter
└─ technology.md          # 技术栈与检查器
```

契约族已迁 `../reference/contracts/`（参考层，不属架构类型）。

**最后更新**：2026-11-30
**版本**：1.3.0
**相关文件**：[../README.md](../README.md)（文档地图）、[system-model.md](system-model.md)（系统模型）、[compatibility.md](compatibility.md)（扩展与兼容）
