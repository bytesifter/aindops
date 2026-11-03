# Proposal

## Why

2026-10-25 15:14，101 共享集群在测试会话中被 `kubeadm reset` 抹掉重建——当时 myagent 与 mynewapi 的工作负载正在运行（mynewapi 数据最后写入距重置仅 19 分钟）。机理：`provision` 全量 DAG 无子集执行能力，任何供给需求都会拉上 `ensure-k8s`；`configure-k8s` 是 init 型幂等（无条件 `mt_reset_k8s`）；该路径不经过 floor 护栏（G2「不可逆交人」只挂在 act.sh 路径），而 provision 级 `am_confirm` 文案声称「幂等」，不揭示重置后果。此缺陷在 `align-machine-component-image-names`（[高]，建议独立 change 讨论）与 `upgrade-buildkit-and-realign-gc-policy`（被迫手工绕行全量 DAG）中两次被记录、两次被推迟，雷至今在。需要一台**路径无关的机主闸门**：环境级破坏动作无论从哪条路来，都必须停下、亮出真实后果、经机主确认后才能执行。

## What Changes

- **新增机主闸门（Owner Gate）**：机器声明面新增 `OWNER_GATE` 开关（缺省 `on`，保守缺省；可显式 `off`）。置 on 时，**环境级破坏动作**在执行前必须产出「确认单」（操作、影响范围、**现场租户证据**——非基线 ns 与 PVC 占用的只读取证）并**拒绝执行**；机主看过确认单后，携绑定确认单内容的回执码二次调用方放行。一段式 `--yes` 不再足以通过该类动作。
- **分类注册表**：floor 新增 G7（机主闸门）判定类——环境级破坏（cluster reset / 重建、机器退役 / 软拆档）与普通破坏性（G4）分离；act.sh 的 `cluster:reset` 维持 G2 恒拒不变。经核实 `configure-monitor` 重跑为幂等 apply（`create ns || true`，无删除），**不**入环境级档。
- **provision 旁路封堵**：`capabilities.tsv` 增加风险档注记列，`ensure-k8s` 等环境级单元被标定；provision 在执行前按计划内的环境级单元触发闸门（先确认单、后回执），不再出现「补一个 runner 镜像却静默重置集群」的路径。
- **确认文案后果化**：`am_confirm` 与 provision 确认提示 [必须] 点名计划内环境级单元及其后果（如「将 kubeadm reset 并重建集群」），[禁止] 以「幂等」掩盖。
- **BREAKING**：`OWNER_GATE=on`（缺省）下，含环境级单元的 provision / act 流程从「一次确认即执行」变为「确认单 + 回执两段式」；无人值守自动化若含该类动作将停下等待机主。

## Capabilities

### New Capabilities

（无——闸门是 `and-machine-manage` 机器埧行为的延伸，归入既有能力，不另立新能力。）

### Modified Capabilities

- `and-machine-manage`：新增「环境级破坏动作机主闸门」requirement——机器声明面开关、分类注册表、确认单（含租户证据）、回执两段式、provision 能力单元风险注记与文案后果化。

## Impact

- **代码**：`skills/and-machine-manage/scripts/lib/floor.lib.sh`（G7 判定，纯函数）、`scripts/lib/common.sh`（确认单产出与回执校验、`am_confirm` 文案）、`scripts/provision/provision.sh`（计划预检 + 闸门触发）、`scripts/provision/capabilities.tsv`（第 4 列风险档注记）、`scripts/act/act.sh`（G2 维持 + 闸门接线）；`.opencode/skills/**` 部署副本同 change 同步（`check_skill_copy_sync.py` 守卫）。
- **声明面**：`.opencode/machines/101.env` 增加显式 `OWNER_GATE=on`（与缺省一致，落声明只为可发现）；键加入 `AM_MACHINE_ENV_KEYS` 转发链。
- **测试**：`tests/floor.test.sh`（G7 判定矩阵）、`tests/owner-coverage.test.sh`（闭集断言扩 G7 类）、`tests/provision-dag.test.sh`（TSV 四列格式兼容）、新增闸门两段式套件；既有 16 套件保持绿。
- **规范**：不改 `norms/` 正文——闸门是 skill 行为（契约入 spec），`AGENTS-deploy.md` §三 入口动词面不受影响。
- **边界**：入口 `deploy.sh recycle` 的 ns 级回收（项目前缀 + 归属断言 fail-closed）**不纳入**闸门（防闸门疲劳）；收敛型重构（init 型 → 收敛型）与专用测试机隔离为已知非目标，另立 change。

## 归档裁定（2026-11-03）

- **裁定**：delta 目标 capability 已退役，且 spec 机制整体退役 → **已被 `remove-specs` 取代**，delta **不应用**（`openspec archive --skip-specs` 归档）。
- **依据**：① 本 delta 目标 capability `and-machine-manage` 的 spec 已随已归档 change `remove-specs`（`openspec/changes/archive/2026-10-25-remove-specs`）整体退役，`openspec/specs/and-machine-manage/` 不复存在；② 本 change 的行为内容（G7 机主闸门：确认单 + 回执两段式、`OWNER_GATE` 声明面开关、provision 风险档注记与后果化文案）已落地实现——`skills/and-machine-manage/scripts/lib/floor.lib.sh` 的 `FL_ENV_DESTRUCTIVE_OPS` / `fl_g7_owner_gate` 与 `references/machine-standards.md` §五.2，`.opencode/skills/**` 副本同步（`check_skill_copy_sync.py` 0 处不一致）；③ 行为约束权威落点为 skill 内部 `references/`（`AGENTS.md` §六.9）。
- **禁止**：不改写本 delta 指向新建 capability（会把更旧正文写回现行 spec，造成降级）；不重建 `openspec/specs/`（`openspec/config.yaml` 禁止区）。
