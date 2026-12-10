---
name: aind-machine-observe
version: 0.8.4
description: "测试机机器域只读观测（仅 aindops）：以写地点全集为锚采关系图证据，判定域 / owner / 建议机制 + 可逆性，输出候选清单（机器域候选 + 非机器域只读清单，带 owner 标签）；无写动作。当用户要求观测测试机现状、判定某对象归属与机制、列出可治理候选时使用。反触发：写动作（供给走 aind-machine-provision、修复走 aind-machine-repair、退役走 aind-machine-retire）、项目侧部署（走项目 deploy/deploy.sh）、目标机 git / worktree（走收口 / 看管三件套）。"
metadata:
  requires:
    bins: [bash, ssh, git]
  distribute: false
---

# aind-machine-observe 机器域观测（只读 · 仅本仓）

本 skill 是**机器域只读观测**的唯一入口：以写地点全集为锚采关系图证据，判定域 / owner / 建议机制与可逆性，产出候选清单。它**不写**。

**仅本仓**：`metadata.distribute: false`——仅 aindops 安装 / 使用。
**引擎**：`./skills/aind-machine-provision/scripts/machine.sh`（机器域共用引擎）。
**标准权威源**：`./skills/aind-machine-provision/references/machine-standards.md`。

## 执行入口

仅 **aindops 仓库**内；[禁止] 在非-aindops 项目执行。
**操作对象**：`<声明面根>/machines/` 声明的机器（显式 `--machine`；缺省取 `machines/active`）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `observe` | 能力 | 环境.机器 | observe→assess | — | — | declaration, safety |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `host`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **host 域口径（B 档）**：入口事实 [必须] 可指认（本机执行 / 仅 aindops 仓库），不强制固定 master；执行指纹随报告落 `entry_fingerprint`（裁决见 change `align-skill-entry-anchors` design D4，按 B 档落地）。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `machine` | 可选 | 缺省取 `machines/active` | 文本 | skills/aind-machine-provision/scripts/observe/observe.sh --machine | 取声明默认 |
| `json` | 可选 | 关 | 布尔 | skills/aind-machine-provision/scripts/observe/observe.sh --json | 取声明默认 |

- `machine`：目标机器名
- `json`：机器可读结果


## 安全红线（永久 · 不随档位放宽）

- **只读**：[禁止] 任何写动作（供给 / 修复 / 退役 / 机制执行）；观测不产生机器状态变化。
- **仅 aindops 使用**：[禁止] 在非-aindops 项目执行；[禁止] 分发。
- **本仓闭环**：只读本仓 `machines/`；[禁止] 读其他项目仓。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`（只读条款）；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 义务

- **写地点全集为锚**：枚举写地点 → 采关系图证据 → 判定域 / owner / 建议机制 + 可逆性。
- **候选清单**：机器域候选 + 非机器域只读清单（带 owner 标签）；未归类对象 [必须] 列出并交人，[禁止] 加宽通配符或自行归类。
- **机器可读结果**：按标准产出结构化结果；只读判定不产生写留痕。

## 停止（目标塌）

目标机不可达 / 凭据缺失 → 停；未归类对象 / 标准未覆盖 → 停、报告，不臆断。

## 标准驱动

- 分工边界、观测契约、域 / owner / 机制判据 [必须] 运行时引用 `./skills/aind-machine-provision/references/machine-standards.md`。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/aind-machine-provision/scripts/machine.sh` | 机器域唯一入口（本 skill 用 `observe`） |

## 反触发

- 写动作 → `aind-machine-provision`（供给）/ `aind-machine-repair`（修复）/ `aind-machine-retire`（退役）。
- 项目侧部署 → 项目 `deploy/deploy.sh`；目标机 git / worktree → 收口 / 看管三件套。
- 生产部署 → 不在范围。

## 与共享模块的协作边界

- 观测判断由本 skill 依机器域标准完成；[禁止] 外包给历史报告或建议箱。
- 引擎与标准由 `aind-machine-provision` 承载，本 skill 只引用、不复制。
