# AndOps 2.x 文档地图

## 1. 定位与读者

- **本文**：`docs/` 的**文档地图（组合根）**——定义 2.x 的文档类型、受众、权威与入口。新增 / 移动 / 删除文档时先改本图，再改正文。
- **读者**：AndOps 维护者、项目接入者、操作者、决策者。
- **不覆盖**：规则正文见 `../norms/`；skill 行为见 `../skills/`；change 见 `../openspec/`；本文只做导航与类型约束，不复述内容。

## 2. 文档类型模型（6 类）

| 类型 | 受众 | 回答的问题 | 权威入口 | 状态 |
|---|---|---|---|---|
| **charter** | 决策者 | 为什么做、做到哪、还差什么 | [charter.md](charter.md) | 2.x 重写待做（P6） |
| **architecture** | 维护者 / 决策者 | 系统是什么、为什么这样切 | [architecture/system-model.md](architecture/system-model.md) / [architecture/contracts/README.md](architecture/contracts/README.md) | P0/P1 已建 |
| **technical** | 维护者 | 具体怎么做（schema / 契约 / 引擎） | [technical/mode-system.md](technical/mode-system.md) / [technical/report-renderer.md](technical/report-renderer.md) | P2/P6 已建 |
| **guide** | 项目方 / 操作者 | 怎么用、怎么接入、怎么扩展 | [user-guide/operator.md](user-guide/operator.md) | P6 已建 |
| **reference** | 所有人 | 查表（矩阵 / schema / 词条） | [reference/mode-matrix.md](reference/mode-matrix.md) / [reference/report-schemas.md](reference/report-schemas.md) | P6 已建 |
| **getting-started** | 新接入者 | 最短路径跑起来 | [getting-started/quick-start.md](getting-started/quick-start.md) | 1.x，P6 更新 |

类型边界：

- **charter** 只回答 why / scope / maturity，不写规则与步骤。
- **architecture** 只回答 what / why，不写逐步操作与代码级细节。
- **technical** 只回答 how（schema / 契约 / 引擎），不重复愿景论证。
- **guide** 只回答怎么用 / 怎么接入 / 怎么扩展，不写内部设计论证。
- **reference** 只查表，不叙事。
- **getting-started** 只给最短路径，不展开深层设计。

## 3. 2.x 目标目录树

```text
docs/
├─ README.md                     # 本文档地图
├─ charter.md                    # 2.x 立项材料（P6 重写）
├─ architecture/
│   ├─ README.md                 # 架构族导航（P0）
│   ├─ system-model.md           # 5 线 / 8 缝 / 6 权限 / mode / contract / carrier（P0）
│   ├─ lines/                    # 5 条线契约（P3/P4/P5/P6）
│   ├─ contracts/                # 契约族（P1/P6）
│   ├─ deployment.md             # 物理拓扑（保留，P6 对齐）
│   └─ technology.md             # 技术栈 / 检查器（保留，P6 对齐）
├─ technical/
│   ├─ mode-system.md            # P2
│   ├─ report-renderer.md        # P1/P6
│   ├─ shared-engine.md          # P6
│   └─ norm-ownership.md         # P6
├─ user-guide/
│   ├─ project-owner.md          # P6
│   ├─ operator.md               # P6
│   ├─ maintainer.md             # P6
│   └─ windows-nginx-frontdoor.md
├─ reference/
│   ├─ mode-matrix.md            # P6
│   └─ report-schemas.md         # P6
└─ getting-started/
    ├─ installation.md
    └─ quick-start.md
```

## 4. 当前文档清单与去留

| 文档 | 内容 | 状态 |
|---|---|---|
| [charter.md](charter.md) | 2.x 立项材料（愿景 / 范围 / 成熟度） | P6 |
| [architecture/system-model.md](architecture/system-model.md) | 5 线 / 8 缝 / 6 权限 / mode / contract / carrier | P0 已建 |
| [architecture/README.md](architecture/README.md) | 架构族导航 | P0 已建 |
| [architecture/lines/](architecture/lines/) | 5 条线契约 | P3-P6 已建 |
| [architecture/contracts/README.md](architecture/contracts/README.md) + 6 页 | 契约族导航 + 6 个契约投影 | P1 已建 |
| [architecture/deployment.md](architecture/deployment.md) | 物理拓扑 | P6 更新 |
| [architecture/technology.md](architecture/technology.md) | 技术栈 / 检查器 | P6 更新 |
| [technical/mode-system.md](technical/mode-system.md) | mode 级类型 | P2 已建 |
| [technical/report-renderer.md](technical/report-renderer.md) | 报告渲染 / 校验 | P6 已建 |
| [technical/shared-engine.md](technical/shared-engine.md) | 共享引擎 | P6 已建 |
| [technical/norm-ownership.md](technical/norm-ownership.md) | 规范归属 | P6 已建 |
| [user-guide/project-owner.md](user-guide/project-owner.md) | 项目接入 | P6 已建 |
| [user-guide/operator.md](user-guide/operator.md) | 操作者 | P6 已建 |
| [user-guide/maintainer.md](user-guide/maintainer.md) | 维护者 | P6 已建 |
| [user-guide/windows-nginx-frontdoor.md](user-guide/windows-nginx-frontdoor.md) | 本地前门 | 保留 |
| [reference/mode-matrix.md](reference/mode-matrix.md) | skill × mode | P6 已建 |
| [reference/report-schemas.md](reference/report-schemas.md) | 8 类报告 | P6 已建 |
| [getting-started/quick-start.md](getting-started/quick-start.md) | 2.x 快速开始 | P6 更新 |

## 5. 文档纪律

- **一文件一主题**：同一主题只在一处维护；其他文档只指针引用。
- **单一模型**：5 线 / 8 缝 / 6 权限 / mode / contract / carrier 只在 `architecture/system-model.md` 维护；其余文档做投影。
- **不复制规则**：docs 只解释与导航，规则正文在 `../norms/`，skill 行为在 `../skills/`。
- **不并存 1.x**：2.x 文档原地替换；1.x 由 tag `v1.1` 保留。
- **元数据**：每份文档 [必须] 含 `定位 / 读者 / 不覆盖`；[推荐] 含 `类型 / 权威 / 版本`；结尾 [必须] 含 `最后更新` 与 `版本`。
- **链接可达**：`docs/README.md` 的链接 [必须] 指向存在文件；待建文档标「待建」且不加链接。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：architecture/system-model.md（系统模型）、architecture/README.md（架构导航）、../openspec/changes/define-andops-2x/design.md（决策源）
