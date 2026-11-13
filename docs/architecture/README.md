# 架构族导航

## 1. 定位与读者

- **本文**：`docs/architecture/` 的**架构族导航**——说明架构文档回答什么问题、先读哪篇、各文档的边界。
- **读者**：AndOps 维护者、架构评审者、需要理解系统结构的决策者。
- **不覆盖**：具体规则见 `../../norms/`；skill 行为见 `../../skills/`；文档类型模型见 `../README.md`。

## 2. 阅读顺序

| 顺序 | 文档 | 回答的问题 | 状态 |
|---|---|---|---|
| 1 | [system-model.md](system-model.md) | 5 线 / 8 缝 / 6 权限 / mode / contract / carrier 是什么 | **2.x 单一权威** |
| 2 | `lines/`（5 篇） | 每条线的对象、状态、owner、门、证据 | 待建（P3-P6） |
| 3 | [contracts/README.md](contracts/README.md) | 报告 / 证据 / 声明 / 台账 / 回收 / 规范归属的契约 | P1 已建 6 页；P6 全量 |
| 4 | [deployment.md](deployment.md) | 物理拓扑与 A/B/C 子阶段 | 1.x，P6 对齐 |
| 5 | [technology.md](technology.md) | 技术栈与检查器 | 1.x，P6 对齐 |

## 3. 架构文档边界

- **system-model** 只定义坐标系与边界，不写每条线的操作步骤。
- **lines/** 是 system-model 的线投影，一线一文件；写对象 / 状态 / owner / 门 / 证据。
- **contracts/** 是缝与横切契约，一契约一文件；写声明 / 证据 / 校验，不写 skill 编排。
- **deployment / technology** 是支撑视图，分别回答物理分布与技术栈；不重复线契约。
- **不复制旧 taxonomy**：架构正文只保留 system-model 一套坐标；1.x 由 tag `v1.1` 保留，不在工作区并存。

## 4. 2.x 架构文档清单

```text
architecture/
├─ README.md          # 本文
├─ system-model.md    # P0 已建
├─ lines/             # P3-P6
│   ├─ delivery.md
│   ├─ environment.md
│   ├─ knowledge.md
│   ├─ governance.md
│   └─ distribution.md
├─ contracts/         # P1 / P6
│   ├─ README.md
│   ├─ report.md
│   ├─ evidence.md
│   ├─ declaration.md
│   ├─ ledger.md
│   ├─ reclaim.md
│   ├─ safety.md
│   ├─ verification.md
│   └─ norm-ownership.md
├─ deployment.md      # 保留，P6 对齐
└─ technology.md      # 保留，P6 对齐
```

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../README.md](../README.md)（文档地图）、[system-model.md](system-model.md)（系统模型）、[../../openspec/changes/archive/2026-11-13-define-andops-2x/design.md](../../openspec/changes/archive/2026-11-13-define-andops-2x/design.md)（决策源）
