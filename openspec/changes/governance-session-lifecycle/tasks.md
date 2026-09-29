# Tasks

## 1. 双信号判定引擎

- [x] 1.1 改造 `_shared/worktree_classify.py`：会话判定从"存在即活跃"改为"`time_updated` 距今 < `session_idle_days` 才活跃"（阈值参数化，默认 15）；处置增加 `recycle`（回收沙箱+会话、保留分支），`cleanup`（全删含分支）语义分离。验证：对活跃会话/过期会话/无会话对象的样例输入，处置与 spec 一致。
- [x] 1.2 `_shared/worktree_classify.py` 实现代码终端态分治：分支已合并 master + 干净 + change 非 in-progress（或孤儿已合并）→ 代码对象 cleanup（删 worktree+分支），不等会话闲置；脏先固化。验证：对"已合并+干净+in-progress change"（保留）与"已合并+干净+complete"（清理）输出区分正确。

## 2. 默认值与数据消费

- [x] 2.1 `norms/agents-defaults.yaml` 新增 `session_idle_days: 15`（语义=会话闲置阈值），确认 classify 运行时读取、不内嵌常量。验证：默认值文件含该键，classify 引用默认值权威源。
- [x] 2.2 确认 `worktree_inventory.py` 会话清单携带 `time_updated` 且 classify 消费；缺失时间戳的会话按"过期"处理（规范定义）。验证：对含/缺 time_updated 的会话输入，闲置判定结果正确。

## 3. 单 skill 修订

- [x] 3.1 修订 `skills/and-worktree-governance/SKILL.md`：流程加入 固化无条件（每次治理）→ 代码终端态清理 → 会话闲置回收（recycle）分层；总览含会话闲置状态列；声明双信号模型。验证：SKILL.md 步骤与 spec 十三条 requirement 逐一对应。
- [x] 3.2 修订 `skills/and-worktree-governance/references/`：规范抽取说明（新增会话闲置）与报告模板（动作结果含 recycle 回收、会话状态列）。验证：报告模板含「回收」「会话闲置」小节。

## 4. 规范修订

- [x] 4.1 修订 `norms/AGENTS-worktree-governance.md`：新增双信号模型（git 管代码、闲置管会话）、会话闲置回收标准（`session_idle_days`）、固化无条件、代码终端态清理。验证：文件含上述小节，模态用 [必须]/[禁止]。

## 5. 存量处置

- [x] 5.1 关闭 `project-governance-anchor` change 目录（不归档其 spec delta，避免与重定义 governance 冲突）。验证：目录不存在，`openspec list --json` 不再列出。
- [x] 5.2 同步 `.opencode/` 镜像（skills/_shared 引擎 + and-worktree-governance skill + command）到修订后实现。验证：镜像与 `skills/` 一致。

## 6. 集成验证（临时仓库）

- [x] 6.1 验证会话闲置判定：模拟会话 time_updated（阈值内/超阈值/缺失）→ classify 输出活跃 keep / 过期 recycle / 缺失按过期。验证：判定与 spec 一致。
- [x] 6.2 验证代码终端态分治：已合并+干净+complete→cleanup（不等会话）、已合并+干净+in-progress→keep 分支、脏→先固化。验证：处置与 spec 一致。
- [x] 6.3 验证固化无条件：活跃会话的游离脏 worktree → 固化执行（提交/落分支/推送），沙箱保留。验证：提交 hash 存在、沙箱未被回收。
- [x] 6.4 验证治理报告：报告含项目总览（会话闲置状态列）+ 动作结果（固化/清理/recycle/保留/卡死/异常/待合并），回收会话后报告仍可读。验证：报告文件存在、结构完整。
