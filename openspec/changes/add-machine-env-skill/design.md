# Design

## Context

见 `proposal.md - Why`。现状约束（均已核实）：

- 机器域实现两处：`myagent/deploy/env-prep + env-config`（项目私有；`prepare/configure/init/decommission/purge/relocate`）与 `ops-tools/k8s`（`01-04` + `install-monitor`）；前者是后者 fork 出的修订版（版本常量逐条相同）。
- `AGENTS-deploy.md` 只定义**分支域**动词（`provision`/`recycle`/`check --json`/清单 `--json`）；机器域无契约位置。
- skill 行为契约 spec 为指针式（自带"行为标准变更不同步 spec"）；`andops-cli` 契约以 `skills/` 目录为唯一权威、对**全部** `and-*` 生成 command 并拷贝副本。
- `#1 render-seed-to-branch` 已把把手统一为"分支"。

## Goals / Non-Goals

**Goals:**

- 把机器域提为**公共层专属**能力（一个 skill），回收**显式、用户输入驱动**。
- 明确机器域 / 分支域 / 本地域的**边界与协调顺序**。
- 让"机器清单与供给参数"有唯一声明落点（项目无关）。
- 支持 CLI 的"仅本仓 skill"。

**Non-Goals:**

- 不改 `myagent/deploy`（外仓，另 change）。
- 不设计生产部署、多机编排。
- 不在本 change 迁移 `ops-tools/k8s`（其去重记 Open Questions）。
- 不实现自动化回收。

## Decisions

### D1 承载 = 公共层专属 skill（实现体）

机器域能力落一个 `and-*` skill，**脚本随 skill 目录**（`SKILL.md` 薄 ≤500 行；脚本为 L3 文件）。该 skill **仅 andops 安装/使用**，其他项目不可用（见 proposal）。这使机器域有唯一物理家，同时避免"skill 直接操作目标机"与现有红线冲突——本 skill **就是**机器域入口。

### D2 能力面（供给 / 修复 / 回收）

- 供给：runtime + registry → k8s 集群 → 集群验证 → 监控 → buildkit → age → 基础镜像 seed。
- 修复：制品归位补齐 → 集群重建 → 自启保证（`kubelet enable`）→ 就绪判定。
- 回收（显式）：集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收。

### D3 域划分与协调顺序

```
本地域（三件套）    worktree/分支/会话
分支域（项目入口）  provision / recycle / check / 清单 —— 供给"分支派生三对象"
机器域（本 skill）  机器供给/修复/回收 —— 供给"机器基线"
```

协调：**先机器就绪（本 skill）→ 再分支供给（项目入口）**。项目侧遇机器未就绪**只报告、不自愈**（D6'）。

### D4 项目侧收敛：去机器写、留机器检测（只读）

项目入口保留只读机器检测（对应 `check --json` 的机器层判定），去掉机器**写**动词（`prepare/configure/init/decommission/purge/relocate`）。红线据此重述：**只读访问自由；机器域写归本 skill；分支域写归项目入口**。

### D5 机器清单与供给参数落 andops 声明面

机器参数**项目无关**（`configure-runtime/k8s/monitor` 入参只有 `NODE_IP/REGISTRY/PROXY/网段/版本`，不含项目名）。故：

- 机器清单/参数落 andops 声明面（`.opencode/andops.yaml` 引 `machines/` 或等价），密钥走 age。
- 原 `myagent/deploy/envs/<env>.env` 拆：**机器半 → andops**；**应用半（PG/内容源/seed 演示集）→ 留项目**；`REPO_DIR_ON_TARGET` 由 `~/.andops/worktrees/<project>/<分支>` 纯函数取代（外仓承接）。

### D6 master 的派生对象常驻保留；回收用户输入驱动

`master` 无"并入主干"事件，其分支域对象默认**常驻保留**；本 skill 可回收（显式）。分支域 feature 对象仍在合并时自动回收（归 `and-admit`）。二者不冲突。

### D7 孤儿回收口径 = 「无主」

`and-tidy` 收**有主**（分支仍在）的 feature 对象；本 skill 的孤儿回收收**无主**残留（无主 ns / PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。这直接覆盖 `101` 的历史遗漏。

### D8 机器域标准的落点

按 `AGENTS-skill.md §六`：skill 策略标准 → `skills/and-machine/references/machine-standards.md`。`AGENTS-deploy.md` 只加指向机器域 skill 的**指针一节**，不复述正文。

### D9 红线补充（对所有 skill）

- 只读资源脚本自由；**操作资源**（目标域/集群/远端）的脚本须经标准入口且**先确认**。
- 临时物只放 **worktree 下 `temp/`**（`andops/.gitignore` 已忽略 `temp/`），随 worktree 清理。
- 优先复用已有 deploy 能力而非重写。

### D10 回收四档 + 孤儿

`集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收` —— 正式命名在 apply 时对齐 `myagent` 既有动词语义（`decommission`/`purge` 等）。

## Risks / Trade-offs

- **[跨仓协同]** 规范 + skill + CLI 在 andops，实现瘦身在 `myagent` 外仓 → 依赖 `#1` 已落地；外仓承接项在本 change 登记。
- **[红线是共享块]** 改 `safety-redlines.md` 波及三件套 → 必须三件套回归。
- **[skill 体量]** 携带 ~2500 行机器脚本 → 保持 `SKILL.md` 薄、脚本为独立文件（L3）；机械层交脚本、推理层留 LLM 指令。
- **[101 存量]** 现处 `decommission` 软拆态 + 残留 → 首验前需一次修复，验收含清理。
- **[术语前置]** 本 change 假定 `#1` 已把 `seed` → 分支；未落地则标准措辞会打架。

## Migration Plan

1. 前置：`#1 render-seed-to-branch` 合并。
2. 本 change：规范指针 + 新 skill（脚本/标准）+ CLI 不分发 + 声明面。
3. 外仓 `myagent`：去机器写 / 留检测 / envs 拆分 / 路径迁移（另 change，消费本 change）。
4. 验收：对 `101` 执行修复 + 清理，产出证据。
5. 回滚：skill 与 CLI 变更可 revert；`101` 侧回收不可逆，回滚以"再供给"实现。

## Open Questions

- **skill 最终名**：本 change 用 `and-machine` 为暂定（决定 spec 路径与 CLI）；确认后可改名。
- **机器清单 schema 与 age 密钥落点**、`andops/.gitignore` 补丁。
- **"仅本仓"标记机制**（记在 `SKILL.md` frontmatter 还是独立标记文件）。
- **`ops-tools/k8s` 去向**（去重：收编 or 保留）。
- **`check` 拆分的具体形态**（只读判定留项目 or 两侧共享读面）。
- **master 常驻部署的 `ns` 形态**。
