# Tasks

> 范围：乙（and-doctor 收敛到配置层 + 智能修复 + `env` 声明 + ops 最小读取）。规范正文本轮不动。

## 1. and-doctor 收敛诊断面（配置层）

- [x] 1.1 `skills/and-doctor/scripts/checks/check.sh`：移除原 L4（`deploy/deploy.sh` 审计）与 L5/L6；诊断面收敛为 **工具面/漂移、指针面、声明面（`active`+`env`）、机器声明面**。验证：在 andops 仓执行 `--json`，`surfaces` 仅含这四面且 JSON 合法
- [x] 1.2 `skills/and-doctor/references/doctor-standards.md` §二：阶梯收敛为 L0–L3；删除 L4/L5/L6 与"契约质量 C"（审实现）。验证：标准文本无 `deploy` 审计 / 前置 / 运行时条目
- [x] 1.3 `skills/and-doctor/SKILL.md`：更新执行入口 / 义务 / 边界为**配置层**，保留可分发；反触发写明"环境/机器归 ops 三件套 / `and-machine`"。验证：SKILL 描述与标准一致，`and update --yes` 后 `.opencode/` 副本同步

## 2. 智能修复（配置层）

- [x] 2.1 `doctor-standards.md` 增「智能修复」节：白名单（`.opencode/andops.yaml` 的 `active`/`env`、`.opencode/machines/<machine>.env`）、事实来源顺序（已有配置 > 项目 context > 机器 schema > 问用户）、只补缺/纠错、经确认、幂等、**[必须] 复检为绿**。验证：标准含白名单与复检义务
- [x] 2.2 `SKILL.md` 增智能修复指令（AI 生成/修正 → 确认 → 复检；[禁止] 覆盖已有值、[禁止] 机械安装、[禁止] 机器写）。验证：SKILL 含修复步骤且指针指向标准 §智能修复

## 3. 环境适用性声明 `env`

- [x] 3.1 `cli/templates/andops.yaml.template` 与 `.opencode/andops.yaml`：新增 `env`（注释 + 语义 `auto|skip`，缺省不带行 = `auto`）。验证：两文件含 `env` 说明；下游 `and init` 生成的模板仍以 `active: ""` 起手（`env` 缺省）
- [x] 3.2 `check.sh` 读 `env`：`skip` → 结论标「环境层：已声明 skip」；`auto` → 默认。验证：构造 `env: skip` 样例，自检输出含该标注
- [x] 3.3 `doctor-standards.md`：`env` 语义 + 诊/修 + 双读者（doctor 适用性 / ops 环境层）。验证：标准含 `env` 定义与读者链

## 4. ops 最小读取 `env`

- [x] 4.1 `skills/and-qualify/references/verify-standards.md` §五/§七：环境层适用判定先读 `env`；`skip` → 不适用（记「已声明」）。验证：文本含"读 `env`"与 `skip` 处置
- [x] 4.2 `skills/and-admit/references/integration-standards.md`：master 集成验证适用性先读 `env`。验证：含读取与 `skip` 处置
- [x] 4.3 `skills/and-tidy/references/governance-standards.md`：分支派生对象回收审计适用性先读 `env`。验证：含读取与 `skip` 处置

## 5. 文档与副本

- [x] 5.1 `docs/ops-skills-manual.md`：`and-doctor` 描述收敛为"配置层诊断 + 智能修复"并提及 `env`。验证：手册该行与收敛后一致
- [x] 5.2 `docs/process-vision.md` §五能力现状：更新 `and-doctor` 能力行（配置层诊断 + 智能修复；环境/机器归位）。验证：能力行与收敛后一致
- [x] 5.3 `and update --yes --repo D:/code/andops` 同步 `.opencode/skills/and-doctor/` 副本；验证：与 `skills/and-doctor/` 文件集一致

## 6. 集成验证

- [x] 6.1 两类型实跑：`andops`（声明 `env: skip`）与 `myagent`（`auto`）分别执行 `check.sh`。验证：诊断面为配置层、结论正确、`env` 被读取
- [x] 6.2 智能修复闭环：制造缺口（`active` 空 / `machines/<m>.env` 缺）→ 修复 → 复检为绿；重复执行无副作用、不覆盖已有值。验证：修复前后 `check.sh` 输出（红→绿）+ 文件哈希不变（幂等）
- [x] 6.3 `add-and-doctor` delta 对账：将其 `openspec/changes/add-and-doctor/specs/and-doctor/spec.md` 收为**指针式**（删枚举的 L0–L6），消除与收敛后行为的矛盾。验证：该 delta 不含 L0–L6 枚举、只留采用声明与指针
- [x] 6.4 `openspec validate refine-and-doctor` 通过（`skip_specs: true`）。验证：命令 exit 0
