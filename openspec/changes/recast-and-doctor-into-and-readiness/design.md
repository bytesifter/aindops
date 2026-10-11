# Design

## Context

动机见 `proposal.md - Why`；行为契约见 `specs/`。设计所需现状（本轮已核对）：

- `refine-and-doctor` 把 `and-doctor` 收敛到「`.opencode` 配置层」：`SKILL.md` 明确「操作对象 = 配置层落地——工具面 / 指针 / `.opencode` 声明面」，红线含「[禁止] 审 `deploy/*` 实现、[禁止] 判 A 部署运行时 / 环境就绪」。`scripts/checks/check.sh` 为 L0–L4，全 `.opencode`。
- 修复白名单 = `.opencode/andops.yaml`、`.opencode/machines/<machine>.env`、`.opencode/exec-env.local.env`。
- `and-doctor` 无主 spec 的「作用对象」表述为「当前项目的 `.opencode` 配置层」。
- `refine` 的能力矩阵把「环境层**配置**」（`deploy/envs/<env>.env`）留成了缝：ops 三件套明文「无修复能力」，而 doctor 对象不含 `deploy/`。
- 同批 change A（`align-image-supply-and-config-declaration`）定「镜像与出网规范」与 `deploy/project.yaml` 的**规范定义**；本 change 定 readiness 的**诊断/生成**能力。

## Goals / Non-Goals

**Goals:**

- 把 readiness 从「配置层自理」重画为「**项目智能诊断器**」：诊断宽（五面）、修复窄（只配置）、整备（制品预热 + 声明生成）。
- 关掉 `refine` 留的缝（项目层配置无人修）。
- 名与范围一致（`and-readiness`）。

**Non-Goals:**

- 不实施 myagent 侧（Dockerfile / warm / helm）改动。
- 不改 `and-machine` 的机器供给与镜像本地化（归 A）。
- 不引入机器→项目程序化通道。
- 不判部署运行态（仍归 ops 三件套）。

## Decisions

### D1 主轴 = 「诊断宽 / 修复窄」，判据是**性质**（配置 vs 能力）

- **诊断**（只读）= 五面皆可看；**修复**（写）= 仅**配置问题**；**能力问题**（实现 / 运行态缺陷）只报告 + 引导。
- 判据：**配置问题**（缺键 / 错值 / 错位 / 不自洽）可修；**能力问题**（脚本逻辑 / 契约语义 / 运行态）不修。

理由：`refine` 把红线画在「文件位置」（`.opencode` vs `deploy/`），导致项目层配置无人修；正确的线在「**声明 vs 实现/运行态**（性质）」。备选「维持只 `.opencode`」否决：诊断不了项目、留缝。

### D2 五面诊断清单（只读）

| 面 | 只读诊断内容 |
|---|---|
| 配置 | `.opencode`（`andops.yaml` / `exec-env.local.env` / manifest/副本）· 机器层面 `machines/<m>.env` 与 `machines/active` · 项目层面 `deploy/envs/<env>.env` 与 `deploy/project.yaml` |
| skill | 工具面 / 副本一致性 / 版本漂移（≈ 现 L0） |
| 机器 | 目标机就绪（只读）—— 见 D3 |
| 项目实现 | 入口契约的**可观测形态**（入口存在 / 标准动词具备 / 就绪读面形态）—— 见 D4 |
| 制品 | 镜像清单（Dockerfile `FROM` ∪ 部署清单 `image`）齐备性 / 命名合规 |

### D3 机器诊断的【方式】（微决 ① — 记为可选，取保守默认）

- **(i) 经只读面**（入口 `check` / `and-machine` 的只读输出）—— 不自行连机器。**（默认，采纳）**
- (ii) 自行只读探（ssh 只读）—— `and-doctor` 本就有 `ssh`，能力上可行。

理由：`refine` 后红线为「[禁止] 直连集群 / 机器」；(i) 最小改动即可扩大诊断面。若后续确需 readiness「亲自看机器」，切 (ii) 只改 `references/`（spec 层措辞保持「只读诊断 + [禁止] 机器写」不变）。**spec 不写死方式 → 可后置切换。**

### D4 项目实现诊断的【边界】

- 诊断到**可观测形态**（入口存在、标准动词齐、`check --json` 合法），[禁止] 判**实现语义质量**（如「五动词是否真实现」）。

理由：由 D1 推出 —— 不懂实现就无法判语义；语义质量归实现方（报告 + 引导）。这也**回退** `refine` 的「[禁止] 审 `deploy/*` 实现」到「允许只读诊断形态、禁止改实现」。

### D5 整备：经入口 + 生成声明

- 制品红项 [必须] 经**入口**（`warm` / `check`）驱动或引导，[禁止] readiness 直接推镜像 / 动机器。
- 生成**缺失声明**：机器指针 `.opencode/machines/active`、项目级声明 `deploy/project.yaml`（其**规范**在 A）。

理由：readiness 是「诊断 + 整备」入口；写动作最小化 —— 机器只读、registry 只经入口、只写配置声明。

### D6 红线重画

```
旧(refine): [禁止] 审 deploy/* 实现 · [禁止] 判运行态 · [禁止] 直连集群/机器 · [禁止] 机械安装
新:         [禁止] 机器写 · [禁止] 改实现 · [禁止] 机械安装
            [允许] 只读诊断 机器 / 项目实现（形态）
            运行态判定仍归 ops / and-machine（readiness 只报告）
```

### D7 与 change A 的关系（同批 · 拆分为两 change）

- A 保留「镜像与出网规范 + `and-machine`（+ `andops-cli`）」；本 change 取 `and-readiness` + 退役 `and-doctor`。
- **拆分**（已完成）：A 的 `proposal.md` / `specs/` / `tasks.md` 中的 readiness/and-doctor 部分已移除。
- 依赖：本 change 的「生成 `deploy/project.yaml`」依赖 A 的规范定义（A 先定）。

### D8 与 `and-tidy` 的边界（缺口 vs 清理）

- **判定归 readiness**：制品 / 镜像**缺口**（期望清单 ⊉ 实际）的判定在 readiness 的制品面。
- **清理由 `and-tidy` 经入口**：清理由 `and-tidy`（看管）经**入口** `prune` 驱动（人工确认）；readiness **不清理**制品。

理由：readiness 是「诊断 + 整备」（判缺口、驱动预热），cleanup 是「收敛」（tidy 的活）；两者不重叠，避免同一对象在两处动。

## Risks / Trade-offs

- **[部分回调 `refine-and-doctor`]** → 在 spec / SKILL 明写「线画在性质而非文件位置」，不与历史裁定静默冲突。
- **[诊断「机器/实现」的红线]** → 只读 + 经只读面（D3(i)）；写仍归 owner（守 `base-definition` 单一归属）。
- **[check.sh 扩面后变厚]** → 五面诊断按面脚本化，逐面只读、可单独跳过；报告逐面。
- **[与 ops 边界]** → 「就绪整备」（readiness）与「部署运行态」（ops）分开；运行态仍归 ops。
- **[报告持久化]** → 默认读面；需持久证据由消费方（如 `and-qualify`）纳入 `dev-notes/test-reports/`。

## Migration Plan

1. 更名 + 重画：`skills/and-doctor/` → `skills/and-readiness/`（`SKILL.md` / `references/` / `scripts/checks/check.sh`：由 L0–L4 扩为五面）。
2. 修复白名单扩：`.opencode/andops.yaml` · `machines/<m>.env` · `machines/active` · `exec-env.local.env` · `deploy/project.yaml` · `deploy/envs/<env>.env`（配置问题）。
3. 整备：经入口驱动 `warm` / 生成声明。
4. 文档：`docs/ops-skills-manual.md`、`docs/process-vision.md`。
5. `.opencode/` 副本同步（`check_skill_copy_sync.py` 为绿）。
6. **拆分**（已完成）：从 change A 移除 readiness/and-doctor 的 delta 与 tasks 组。
7. 回滚：skill 为文本改动，可 revert。

## Open Questions

- **机器诊断方式**：D3 取 (i)；若日后切 (ii)「只读探」，只改 `references/`（spec 措辞不变）。
- **跨项目校验 owner**：本 change 不引入；readiness 为**项目内**诊断器，跨项目审计另议。
- **就绪度报告的持久化落点**（默认读面）。
- 机器诊断 / 项目实现诊断的**具体探测项**在实施期随 `references/` 细化。
