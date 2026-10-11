# Tasks

## 1. 更名与 SKILL 重画

- [ ] 1.1 目录更名 `skills/and-doctor/` → `skills/and-readiness/`（含 `references/`、`scripts/`）。验证：`skills/and-doctor/` 不存在、`skills/and-readiness/SKILL.md` 存在
- [ ] 1.2 重写 `skills/and-readiness/SKILL.md`：`name: and-readiness`、description（五面诊断 + 修配置 + 整备 + 反触发）、作用对象 = 五面、能力 = 诊断宽 / 修复窄 / 不修能力、[禁止] 机器写 / 改实现。验证：SKILL 文本含五面、诊断宽/修复窄、整备与「不修能力」
- [ ] 1.3 重写 `skills/and-readiness/references/readiness-standards.md`（由 `doctor-standards.md` 演进）：五面诊断阶梯（配置/skill/机器/项目实现/制品）+ 修复白名单（含 `deploy/`）+ 整备（经入口 warm / 生成声明）+ 红线重画（允许只读诊断、禁止机器写与改实现）。验证：标准含五面阶梯、白名单、整备与叠画后的红线

## 2. 五面诊断实现（`scripts/checks/check.sh`）

- [ ] 2.1 扩面：在 L0–L4 之外增**项目层面配置面**（`deploy/envs/<env>.env` 齐/种类归位 · `deploy/project.yaml` 存在与键）、**制品面**（镜像清单齐备 / 命名合规）。验证：对含 `deploy/` 的样例 `--json` 输出含这两面
- [ ] 2.2 机器面：经**只读面**诊断目标机就绪（入口 `check --json` / `and-machine` 只读输出），[禁止] 自行写机器。验证：断网 / 未就绪机器上只读执行、非零并指明缺项，不尝试自愈
- [ ] 2.3 项目实现面：诊断**可观测形态**（入口存在 / 标准动词具备 / `check --json` 合法），[禁止] 判语义质量。验证：构造缺动词 / 非法 `check` 的样例 → 判红并说明；构造"实现语义不符但形态齐全"样例 → 只报告不判红
- [ ] 2.4 语义判定：适用性（读 `env`，[禁止] 存在性推断）、自洽（`active` ↔ `machines/<active>.env`）、机器键 schema（减 `REGISTRY_REPO`）。验证：构造不自洽样例分别判红

## 3. 修复与声明生成

- [ ] 3.1 修复白名单扩至**项目层面声明**：`deploy/project.yaml`、`deploy/envs/<env>.env`（仅配置问题：缺补 / 错正）。验证：缺键样例 → 补齐后复检为绿；[禁止] 覆盖已有值（哈希不变）
- [ ] 3.2 生成机器指针：缺失时生成 `.opencode/machines/active`。验证：空声明面样例 → `active` 生成、复检为绿
- [ ] 3.3 生成项目级声明：缺失时生成 `deploy/project.yaml`，其镜像命名空间由 **git remote** 派生（[禁止] 用工作目录名）。验证：worktree 目录名 ≠ 仓库名时仍取 remote 派生值（如 `proud-wizard` 目录 → `myagent`）
- [ ] 3.4 幂等与门禁：修复经确认 · 幂等 · 复检为绿 · [禁止] 覆盖项目已有值。验证：重复执行无副作用、项目值不被改写

## 4. 整备（经入口）

- [ ] 4.1 制品面红项 [必须] 经**入口**驱动 `warm`（或引导），[禁止] readiness 自行推送镜像 / 直连机器。验证：模拟 registry 缺镜像 → readiness 输出"经入口 warm 整备/引导"，未自行推送
- [ ] 4.2 就绪读面经入口 `check --json` 读取（不直连集群 / 机器）。验证：诊断输出与入口 `check` 一致
- [ ] 4.3 与 `and-tidy` 边界：readiness 只判制品缺口 + 驱动预热；清理经 `and-tidy` 的入口 `prune`（人工确认），本 skill 不引入清理动作。验证：readiness 输出无清理动作；清理路径指向 `and-tidy`

## 5. 文档与副本

- [ ] 5.1 更新 `docs/ops-skills-manual.md`（`and-doctor` → `and-readiness`，能力行 = 智能诊断器）与 `docs/process-vision.md` §五。验证：两文档无 `and-doctor` 残留、能力行与新定位一致
- [ ] 5.2 command wrapper 与 `.opencode/` 副本同步：`and update --yes --repo D:/code/andops`。验证：`check_skill_copy_sync.py` 退出码 0；`.opencode/skills/and-readiness/` 与 `.opencode/commands/and-readiness.md` 存在

## 6. 集成验证

- [ ] 6.1 两类型实跑：andops（`env: skip`）与 myagent（`env: auto`）分别执行 `check.sh`。验证：五面诊断输出、结论正确、`env` 被读取
- [ ] 6.2 生成闭环：空声明面 → 生成 `machines/active` + `deploy/project.yaml` → 复检为绿；重复执行幂等。验证：三步输出 + 文件哈希不变
- [ ] 6.3 `openspec validate recast-and-doctor-into-and-readiness --strict`。验证：退出码 0
- [ ] 6.4 `python skills/_shared/tests/check_norms.py` 与 `check_skill_copy_sync.py`。验证：均退出码 0
