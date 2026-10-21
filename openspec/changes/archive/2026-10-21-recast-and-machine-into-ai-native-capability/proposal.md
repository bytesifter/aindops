# Proposal

## Why

`and-machine` 的形态是**枚举工具 + 工作流**，把本该交 AI 裁量的「手段」写死了（违反 `./norms/AGENTS-skill.md` §四；也与 `skills/_shared/references/base-definition.md` §三「可逆且可记账 → AI 依『目标 + 本定义』自主决定手段」相悖）：

1. **回收按对象类型枚举**：锚点、类型（基线/中间物/缓存/无主/脏）、`类型 → 原语` 映射、7 档脚本，全是「手段」。每来一种新对象就要加规则、加脚本——规则增生。
2. **同一判定写了三份且已漂移**：`analyze/analyze.sh` 的固定探针、`reclaim/orphans.sh` 的 discovery、`reclaim/hygiene.sh` 的前言各写一遍域判定；`analyze.sh` 与 `references/machine-standards.md` §七 已不一致（git 域缺失、未归类被静默归为「app」而非「停下报告」）。
3. **供给是两个同形编排器且已漂移**：`provision/provision.sh` 与 `provision/repair.sh` 的 prepare/configure 段几乎逐行相同，但 prepare 段已不同步（repair 多 `prepare-base-images`）。
4. **`101` 实测暴露覆盖空洞**：`/var/log`（792M，journald 641M，且 `journald.conf` 无上限）不在任何档位与锚点内；`/root` 下历史机器供给套件（`01/02/03-*.sh`）因命名约定漂移永久失联于白名单。

## What Changes

把 skill 从「枚举工具 / 工作流」重定为 **「能力单元 + 观测 + 不变量，判断交 AI」**：

- **观测面 `observe`（只读）**：以**关系图**（服务↔数据、镜像↔pod、路径↔持有者、来源线索）为产出，取代固定探针与固定类型枚举；起始根为「配方提示」而非闭集。
- **执行面 `act`（写）**：**机制闭集**（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）＋**六道护栏**（单一归属 / 可逆性 / 组件数据路由 / 确认 / 入口 / 留痕），取代 7 档各自硬编码的原语。机制是平台稳定面，对象类型才开放，故「机制写死、对象交 AI」。
- **不变量地板（确定性、写死 + 可校验）**：owner 单一归属、不可逆动作交人失败即停、组件独占数据禁直删、执行入口、决定留痕；其中**保护集合由机器自证推导**（`systemctl show … StateDirectory/DataDirectory` + 声明面），不靠人工枚举。
- **判断交 AI**：依 `base-definition.md`（价值序 + 不变量 + 委托边界）＋ `safety-redlines.md` ＋ 用户意图，逐对象判定 `owner / 可逆性 / 机制` 并留痕。
- **能力单元化，去 workflow**：供给与回收都表达为**能力单元**（`ensure-X` / `reclaim-X`），各带**前置条件**；**偏序 DAG 取代全序 workflow**（顺序从「脚本行号」提为「可校验的前置条件」）。
- **合并 `provision` / `repair`**（同形已漂移）；`configure-k8s-verify` 并入 `check`（它是谓词，非写）。
- **分析层保真**：补 `git` 域、`未归类 → 停下报告`、锚点含服务自证根（`systemd → /var/log/journal`）。
- **策略/兜底对称**：`journald` 容量策略（供给期写入）＋ 日志回收（显式兜底），对标既有 **buildkit GC 策略 + buildcache 档** 的对称设计。
- **BREAKING**：命令面语义改变——`reclaim --tier <档>` 的档位从「过程/枚举」降为**意图词汇**；`provision` / `repair` 两个子命令合并。行为标准正文（`references/`）大改。

## Capabilities

### New Capabilities

无（本 change 重定既有机器域能力的形态，不引入新的对外能力）。

### Modified Capabilities

- `and-machine`: 采用声明从「供给序列（runtime+registry→k8s→验证→监控→buildkit→age）/ 修复序列 / 回收**档位枚举** / 分析」改为「**能力单元 + 观测 + 执行 + 不变量地板**，判断交 AI」；回收枚举项改为**机制闭集 + 护栏**；分析层补 `git` 域 / `未归类停下` / 服务自证根锚点；新增「无界增长对象（缓存 / 日志）容量策略自管理」的对称声明。

## Impact

- **skill 源**：`skills/and-machine/SKILL.md`、`skills/and-machine/references/machine-standards.md`、`skills/and-machine/scripts/**`（`analyze/` → `observe/`；`reclaim/**` → `act` + 地板；`provision/{provision,repair}.sh` 合并；新增地板库与能力单元）。
- **部署副本**：`.opencode/skills/and-machine/**`（由 `and update` 同步）、`.opencode/commands/and-machine.md`（若引用档位）。
- **spec**：`openspec/specs/and-machine/spec.md`（归档时合入 delta）。
- **非目标**：不改项目侧 `deploy/`；不改 `./norms/AGENTS-deploy.md` 契约（只在 design 引用）；不在本 change 对 `101` 执行实际清理（运行期动作）；不实现应用域清理（归入口）。

## 归档裁定（2026-10-21）

- **裁定**：delta 目标 capability 已退役，且内容已被后续**已归档** change 覆盖 → **已被 `align-skill-naming` 取代**，delta **不应用**（`openspec archive --skip-specs` 归档）。
- **依据**：① 本 delta 的目标 capability `and-machine` 已随 skill 改名退役（`and-machine` → `and-machine-manage`），`openspec/specs/and-machine/` 不复存在；② 现行 `openspec/specs/and-machine-manage/spec.md` 由已归档 change `align-skill-naming`（commit `f2b54e3`）重建为指针式采用声明，并经 `align-machine-refs-to-skill-rename` / `extend-machine-observability-and-cpu-cap` 等已归档 change 持续细化；③ 本 change 的行为内容（能力单元 + 观测 + 执行 + 不变量地板、判断交 AI）已落实现行 `skills/and-machine-manage/SKILL.md` §形态，由该 spec 的「行为标准唯一权威为 skill 内部 `references/`」承接。
- **禁止**：不改写本 delta 指向 `and-machine-manage`（会把更旧正文写回现行 spec，造成降级）。
