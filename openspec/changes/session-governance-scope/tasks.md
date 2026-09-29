# Tasks

## 1. 共享引擎:盘点(inventory)

- [x] 1.1 扩展游离会话判定:`worktree_inventory.py` 的 `orphan_sessions` 纳入 directory 为空的会话;会话归一化增加 `category` 标记(`master` / `orphan` / `attached`,按 directory 归属判定)。验证:构造含 master 目录会话、空目录会话、feature worktree 会话的会话清单,运行 `python worktree_inventory.py --project <id> --master-dir <dir> --json`,输出 `sessions[].category` 正确且空目录会话进入 `correlations.orphans.sessions`
- [x] 1.2 同步盘点契约 `skills/_shared/references/inventory-contract.md`:会话结构新增 `category`、孤儿定义含空目录。验证:契约文档与会话字段、orphan 定义描述一致

## 2. 共享引擎:处置判定(classify)

- [x] 2.1 新增会话对象处置循环:`worktree_classify.py` 在 worktree 与 feature 分支循环之后,遍历未被非 master worktree 对象认领的会话——当前会话(读 `gate.current_session`)无条件 `keep`;master 目录非当前会话与游离会话按闲置判定 `recycle`(仅删会话)/`keep`,`object_type="session"`、reason 含类别标注。验证:构造含「当前会话(master)」「master 历史闲置会话」「空目录闲置会话」「活跃游离会话」的盘点,运行 classify 输出对应 disposal(keep/keep/recycle/keep)且 session 对象独立成行
- [x] 2.2 master worktree 对象不再吸收会话处置:is_master 对象保持 `keep` 但不再从 `session_by_dir` 挂接会话(会话独立成对象),解除 master 多会话 first-wins。验证:master 目录存在两个会话的盘点,classify 输出两个独立 session 对象而非仅第一个
- [x] 2.3 同步处置契约 `skills/_shared/references/classify-contract.md`:新增 `object_type="session"` 类型、判定规则(D1 豁免 / D2 会话 id 保护 / D3 分类)、输出结构示例。验证:契约文档与代码判定顺序一致

## 3. 共享引擎:门禁(gate)

- [x] 3.1 对齐门禁与执行链路:`worktree_gate.py` 确保 `gate.current_session` 在输出中透传并被 classify 消费(会话 id 级保护的数据源),自保护 `exclude_dirs` 元数据与新增 session 对象口径一致。验证:gate 输出 JSON 含 `gate.current_session`;classify 读同一 stdin 能识别当前会话
- [x] 3.2 同步门禁契约 `skills/_shared/references/gate-contract.md`(若行为有调整)。验证:契约文档描述与代码输出一致

## 4. 规范与 skill 定义

- [x] 4.1 更新治理规范 `norms/AGENTS-worktree-governance.md`:新增会话分类口径(master 非当前会话 / 游离会话纳入闲置驱动治理、当前会话会话 id 级保护),并在 §五划出纯会话回收的「先固化后回收」豁免(仅删会话无代码载体时豁免;删 worktree/分支的回收保留前提)。验证:规范文本含会话分类与豁免规则,与行为 spec delta 一致
- [x] 4.2 更新 `skills/and-worktree-governance/SKILL.md`:Step 6 新增纯会话回收动作(仅 `opencode session delete <id>`,无 R1),Step 4 总览支持 session 对象行,报告模板标注「master 会话 / 游离会话」类别。验证:SKILL Step 6 与报告模板含纯会话回收说明

## 5. 集成验证

- [x] 5.1 端到端验证:对真实项目盘点执行 inventory → gate → classify 完整链,确认 master 非当前闲置会话与游离闲置会话进入 `recycle`(仅删会话)、当前会话恒 `keep`、feature 会话处置不受影响;总览与报告格式含 session 对象行。验证:一次完整链输出与预期处置一致,且不产生对 master worktree/分支的误删动作
