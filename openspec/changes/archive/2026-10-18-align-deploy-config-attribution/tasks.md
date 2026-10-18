# Tasks

> **上游引用**：本 change 属**规范体系自我修订**（改 `norms/AGENTS-deploy.md`），不细化自愿景 / 架构 / 技术方案层；缺层显式标注为「不适用（规范正文修订）」。
> **文档影响**：本 change 的"实现"即规范正文修订本身，无独立的用户文档产出（消费方的 `deploy/README.md` 属跨仓 change `migrate-myagent-deploy-entry`）。
> **并入说明**：第 7 组来自 apply 阶段收口门禁（`check_skill_copy_sync.py`）的发现，经用户决定**并入本 change**（不另立变更）。

## 1. A1 §九 判据扩维（env 相关性 + 消费者）

- [x] 1.1 §九「配置归属判据」改为**两维**：第一刀 env 相关性（env 无关的项目级、非密常量 → `deploy/project.yaml`），第二刀消费者（仅机器域 skill → `.opencode/machines/<machine>.env`；仅应用入口 → `deploy/envs/<env>.env`；双方 → 两侧各自定义）；验证：§九 判据文本含「env 无关」与「`deploy/project.yaml`」两项，且原四条消费者档位仍完整
- [x] 1.2 密钥与个人项改标为**修饰**（随所在面进 `*.secrets.env.age` / `*.local.env`），不再与主分类并列；验证：§九 该条不再以并列项形式给出密钥 / 个人项
- [x] 1.3 `deploy/project.yaml`（首键 `namespace`）按新判据可被判出；验证：以 `namespace` 为样本走判据，落点为 `deploy/project.yaml`（推演结果记入验收记录）

## 2. A2 §10.1 收敛为指针

- [x] 2.1 §10.1 保留位置 / 名 / 格式 / 首键 / 消费者；**删除**其独立的归属表述，改为指向 §九；验证：§10.1 正文含指向 §九 的指针，且不再出现与 §九 重复的"归属 / 消费者"自有表述
- [x] 2.2 复核 §十 不再定义声明面归属；验证：§十 内除 §10.1 的指针外，无声明面归属的规则正文

## 3. A3 §九 个人项换例 + 判别线

- [x] 3.1 个人项示例由 `NS_PREFIX` 改为 `POSIX_SHELL`（`.opencode/exec-env.local.env`），并列 `<machine>.local.env` 的 per-person 覆盖作为第二例；验证：§九 个人项示例含 `POSIX_SHELL`，全文不再以 `NS_PREFIX` 作个人项示例
- [x] 3.2 补判别线：**个人项 [必须] 落在「消费者为执行机」的面；[禁止] 借目标机文件面交付个人值**；目标机上的差异只能来自入库声明或调用参数；验证：该句在 §九 成立，且与 A1 的两维判据不冲突
- [x] 3.3 复核示例与判别线**同时成立**；验证：手工推演两条样本（`POSIX_SHELL` 判为合法 / `NS_PREFIX` 判为非法），结果记入验收记录

## 4. A4 §四 前缀形态 + 可达性

- [x] 4.1 §四 明确前缀属项目部署配置、**由项目声明合成、可多段**；验证：§四 该条含「可多段 / 由项目声明合成」，且仍保留「[禁止] 消费方拼接 `ns`（消费方只传 `分支`）」
- [x] 4.2 补「`ns` 派生的**全部输入** [必须] 在目标机可得（入库声明或消费方传入的参数）；[禁止] 依赖 gitignored 面（`*.local.env` / `*.secrets.env` / `*.age`）」；验证：§四 含该约束，且与 §九 判别线口径一致（同一主题不得出现强度不一的重复正文）

## 5. A5 元数据

- [x] 5.1 更新 `norms/AGENTS-deploy.md` 的「最后更新」与「版本」；验证：两字段成对、无重复行，版本号按 0.1 递增

## 6. 集成验收

- [x] 6.1 运行 `python3 skills/_shared/tests/check_norms.py .`；验证：exit 0，且无 `norm-metadata` / `norm-anchor-resolves` / `norm-bold-modal` 类 error
- [x] 6.2 运行 `openspec validate align-deploy-config-attribution`；验证：无错误
- [x] 6.3 复核残留；验证：`norms/AGENTS-deploy.md` 无 §四 / §九 互斥表述、无 `NS_PREFIX` 作个人项示例、§10.1 无自有归属正文
- [x] 6.4 复核判据覆盖缺口闭合；验证：以「env 无关项目级常量」「仅入口消费」「密钥」「个人项」四类各举一键走判据，落点唯一且与 §10.1 / §四 一致（记入验收记录）

## 7. A6 既有副本漂移修正（并入：门禁发现）

> 发现于 apply 阶段：`check_skill_copy_sync.py` 报 `skills/` ↔ `.opencode/skills/` **6 处不一致**。经复核为**既有漂移**（本变更未改 `skills/**`），且 `.opencode/skills/` 侧为**上一代内容**（如 `worktree_branch_changes.py` 缺三态判定与「工作树未提交 / 未跟踪」识别来源；`and-feature-qualify/SKILL.md` 仍是旧门禁口径）。方向以 `skills/` 为**单一权威**（见 `cli/src/registry.ts`）。

- [x] 7.1 逐文件复核 6 处差异的**语义**：判定 `.opencode/skills/` 侧是「过时残留」还是「含需回灌源的独有增量」；验证：每处给出判定与依据（diff 摘要），结论记入验收记录
- [x] 7.2 以 `skills/` 为源同步 `.opencode/skills/` 的 6 处（`_shared/worktree_branch_changes.py`、`_shared/worktree_merge_check.py`、`_shared/tests/test_worktree_branch_changes.py`、`_shared/tests/test_worktree_merge_check.py`、`and-feature-qualify/SKILL.md`、`and-feature-qualify/references/verify-standards.md`）；验证：`python3 skills/_shared/tests/check_skill_copy_sync.py .` exit 0
- [x] 7.3 复核同步未改变 skill **声明面**；验证：两处 `SKILL.md` 的 metadata 段一致，且 `check_no_action_verbs.py` exit 0
- [x] 7.4 重跑规范侧验收并**更新验收记录**；验证：`check_norms.py` / `check_declaration_keys.py` / `check_base_definition.py` 均 exit 0；`dev-notes/test-reports/align-deploy-config-attribution/` 的 unit-report 更新（副本同步通过、既有漂移风险条目移除）
- [x] 7.5 复核 change 完整性与门禁；验证：`worktree_merge_check.py --change align-deploy-config-attribution --completeness-only` → complete，且 `check_skill_copy_sync.py` exit 0
