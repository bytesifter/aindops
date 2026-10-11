---
name: and-machine
version: 0.2.1
description: "公共层机器域治理（仅 andops · 用户输入驱动）：对测试机执行【机器供给 / 修复 / 回收】——装机器（runtime+registry → k8s 集群 → 集群验证 → 监控 → buildkit）、把被拆/半装/制品缺失的机器恢复到就绪（含重启自恢复）、以及显式回收（集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收 / 机器自建中间物 / 构建缓存）。另提供机器域只读分析（写地点锚 → 候选清单；无写动作）。回收须用户输入驱动、不自动触发。应用制品（构建镜像预热 / 应用镜像）的生产与清理归入口（应用 runtime），不在本 skill。反触发：项目侧部署（走项目 deploy/deploy.sh）、目标机 git/worktree（走收口 / 看管三件套）、生产部署（不在范围）。"
metadata:
  requires:
    bins: [bash, ssh, git]
  distribute: false
---

# and-machine 公共层机器域治理（仅本仓 · 用户输入驱动）

本 skill 是**机器域**（测试机的**机器供给 / 修复 / 回收**）的唯一入口。它 **仅 andops 安装 / 使用**（`metadata.distribute: false`，不分发）；机器供给与回收一律经本 skill、且**须用户输入驱动**。

**执行入口**：仅 **andops 仓库**内（`.opencode/skills/and-machine/`）。
**操作对象**：`.opencode/machines/` 声明的机器（由显式 `--machine` 指定；缺省列出 `machines/*.env` 供选）。
**标准权威源**：`references/machine-standards.md`（skill 内部唯一权威，随 skill 分发）。

## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `machine` | 目标机器名 | 无（须显式；缺省列出 `machines/*.env` 供选） |
| `action` | `provision` / `repair` / `analyze` / `reclaim` | 无（须显式） |
| `tier` | 回收档位（`reclaim` 时）：`reset-cluster` / `decommission` / `purge` / `cleanup-legacy` / `orphans` / `hygiene` / `buildcache` | 无（须显式） |

- 机器参数取自 `.opencode/machines/<machine>.env`；密钥取自 `<machine>.secrets.env.age`（在目标机解密）。
- 目标机可达性：本机需 `ssh`；目标机需 `~/.ssh` 密钥就位。

## 安全红线

- **仅 andops 使用**：本 skill [禁止] 在非-andops 项目执行；[禁止] 分发（`distribute: false`）。
- **显式驱动**：机器供给 / 回收 [必须] 用户输入驱动；[禁止] 自动触发（无隐式巡检 / 无定时）。
- **本仓闭环**：只读本仓 `.opencode/machines/`；[禁止] 读其他项目仓。
- **破坏性动作** [必须] 显式确认（如 `--yes`）。

## 义务

- **机器供给 `provision`**：制品齐备 → runtime + registry → k8s 集群 → 集群验证 → 监控 → buildkit → 就绪判定。
- **修复 `repair`**：制品归位 / 补齐 → 集群重建 → 自启保证（`kubelet enable`）→ 就绪判定。
- **分析 `analyze`（只读）**：以机器**写地点全集**为锚 → 域 / 类型 / 建议原语 → 候选清单（机器域候选 + 应用域只读清单）；[禁止] 发写动作。
- **回收 `reclaim`（显式）**：集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收 / **机器自建中间物**（白名单）/ **构建缓存**（组件 GC）。
- 每个动作 [必须] 产出**机器可读结果**。

## 停止纪律

- 目标机不可达 / 凭据缺失 → 停下报告（不臆断）。
- 破坏性动作未确认 → 停。
- 标准未覆盖某对象 → 停下报告，[禁止] 自行臆断。

## 标准驱动

- 分工边界、能力面、显式驱动、孤儿="无主" 口径、机器配置（`.opencode/machines/`）、协调顺序 [必须] 运行时引用 `references/machine-standards.md`（skill 内部唯一权威）。

## 脚本（实现体）

脚本随 skill 目录（`SKILL.md` 薄，实现体为 L3 文件）：

| 位置 | 作用 |
|------|------|
| `scripts/machine.sh` | 唯一入口：`provision` / `repair` / `analyze` / `reclaim --tier <档>` |
| `scripts/lib/` | 公共层：`common.sh`（仓库根 / 机器配置 / 确认门禁 / 机器可读结果）、`ssh.sh`（目标机 ssh 原语，脚本经 stdin 执行）、`teardown.lib.sh`（回收原语 `mt_*`）、`baseline.env`（**机器基线清单**——供给要下载/seed 什么、回收要保留什么） |
| `scripts/checks/check.sh` | **只读**就绪判定（机器层 / 运行时层 / 监控层）——与写动作**物理分离** |
| `scripts/analyze/` | **只读**分析（写地点锚 → 域 / 类型 / 建议原语 → 候选清单）——与写动作**物理分离** |
| `scripts/reclaim/` | 七档回收（显式、须 `--yes`）：`reset-cluster` / `decommission` / `purge` / `cleanup-legacy` / `orphans` / `hygiene` / `buildcache` |
| `scripts/provision/` | 机器供给 / 修复**编排**（`provision.sh` / `repair.sh`）+ payload：`prepare-*`（5 段：制品下载）+ `configure-*`（6 段：运行时 / 集群 / 集群验证 / helm / buildkit / 监控） |

用法：`bash scripts/machine.sh <provision|repair|analyze|reclaim> [--tier <档>] [--machine <名>] [--yes] [--json]`

> 边界：机器面只装**机器作用域**参数（`Q2` 判据见 design D14）；机器域**不生产、不选择性删除应用制品**（构建镜像预热 / 应用镜像归入口）；制品销毁只清机器自证制品缓存。

## 反触发

- **项目侧部署**（供 seed / build / up / migrate / check）→ 项目 `deploy/deploy.sh`，不在本 skill。
- **目标机 git / worktree 的建删**→ 收口 / 看管三件套（`and-qualify` / `and-admit` / `and-tidy`），不在本 skill。
- **生产部署**（发布 / 审批 / 回滚 / 生产密钥 / 高可用）→ 不在本 skill 范围。

## 与共享模块协作边界

- 机器域的一切写 **只在本 skill**；项目侧只保留**只读机器检测**（`deploy/deploy.sh check` 的机器层判定）。
- 机器未就绪时，项目侧**只报告、不自愈**（人工前置，由本 skill 显式供给）。
