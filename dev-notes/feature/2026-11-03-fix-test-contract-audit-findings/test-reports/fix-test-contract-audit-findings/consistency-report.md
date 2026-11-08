# change↔代码一致性核对报告 —— feature/fix-test-contract-audit-findings

- 时间：2026-11-02
- 档位（profile）：delivery
- 核对方式：openspec-verify-change 能力（只读）；独立只读子代理核对（非实现者自核）；核对对象 = 前置门禁口径重取的 change 列表（source=branch，宿主逐个喂入）
- 重取列表：`fix-test-contract-audit-findings`（1 个）

## 执行链路留痕（验证闭环 §三）

| 步骤 | 结果 |
|------|------|
| 执行入口门禁 | allowed=true（游离态 HEAD，非 master） |
| change 完整性前置门禁 | `incomplete`（12/14）→ 人判放行：未完成 2 项（6.2 门禁自证 / 6.3 经入口分层测试）为本验证闭环自身的产物——6.3 由本 skill 步骤 7-9 执行、6.2 以其证据为输入，属验证阶段任务非 apply 未完成（调用方指令「按 and-feature-qualify 执行」即放行判定） |
| 本地镜像同步 | `local_copy_sync.py` mirrored=0（apply 阶段任务 6.1 已同步，SHA256 逐份一致；测试的 skill = 本轮改的 skill） |
| 1 固化 | 落分支 feature/fix-test-contract-audit-findings，提交 dd67780（14 文件） |
| 2 同步主干 | merge master → Already up to date（步骤 3 不适用） |
| 4 一致性核对 | 本报告；可复核 CRITICAL 数=0 → 继续闭环 |
| 5 推送 | push -u origin → `origin/feature/fix-test-contract-audit-findings` 建立跟踪 |
| 6 检出 | 目标机 101：base clone `~/.andops/repos/andops.git`（缺则 --bare 建仓）→ worktree add `~/.andops/worktrees/andops/feature/fix-test-contract-audit-findings` @ dd67780 → `cd <worktree>/deploy` |
| G0 就绪门 | `check --json` → `{"overall":"pass"}`（kubectl / runner 镜像 / registry 全就绪） |
| 7 unit | 经入口 `test --layer unit`：andops **pass**（174/174）、cli **pass**（98+2 有理由跳过/100），carrier=shared-runner，证据 ×2 |
| 8 build/up | `build` 零清单幂等成功（零镜像产出）；`up` 建 ns `andops-feature-fix-test-contract-audit-findings`；`warm` 未暴露→不适用 |
| 9 systest/e2e | systest/andops **pass**（17/17）；e2e **pass**（全动词演练 build→up→check→smoke→recycle×2 + entry-contract，自闭环 rc=0） |
| 10 证据归档 | 义务 4 份（两件套 ×4）scp 归档至本 worktree `dev-notes/test-reports/fix-test-contract-audit-findings/latest/`；同指纹 `c7bcaeef…`；unit/systest 携带 `carrier: shared-runner`、e2e 省略字段（§3.2 口径自证） |
| 11 提交推送 | 验证产物（测试计划 + 证据 4 份 + 本报告）提交并推送（见下方补记） |
| 重验轮（2026-11-02 晚） | 同步主干后代码面实质变化（master 带入 retire-gate-tier-residue 清档位改动，与本 feature gate 改动同文件叠加）→ 按 and-feature-qualify 重走验证闭环：镜像同步 mirrored=0、本地回归 149 passed、推送合并态 dc254a9、目标机 worktree ff 前移（git clean 清理上轮目标机侧证据副本，8 文件零损失核对后删除）、入口重跑三层全 pass、证据重绑指纹 87a2d5b、门禁自证 allowed=true（真 tip 同源）。背景：首轮证据指纹 c7bcaeef 因「测试计划 / 任务勾选入指纹域且晚于测试入库」漂移至 079bd72，admit 判过期不合并——属指纹绑定域结构问题，记账留待结构修复 change |

## 结论字段

**可复核 CRITICAL 数：0**（带 `<file>:<lines>` 证据的 CRITICAL 个数）

## finding 分组

### fix-test-contract-audit-findings

- SUGGESTION 任务 2.2 验证判据「全文件 grep 无『记 null』残留」按字面未满足：deploy.sh:193 仍含「记 null」，但语境为 `unit` 字段（§3.2 对 unit 的口径即「端到端记 null」），注释援引正确；carrier 位「记 null」已清除，意图已达成（证据：deploy/deploy.sh:193-195、216；norms/AGENTS-test.md:117）。属任务判据措辞宽于意图，非实现缺陷。
- SUGGESTION 任务 4.3 验证判据「全仓 grep『唯一权威』零残留」按字面不可能满足：模板改口后 :5/:42 自身含指向性「唯一权威」（指向 §3.2 而非自称），意图（模板不再自称唯一权威）已达成（证据：skills/_shared/templates/test-report.md:5,42）。属任务判据措辞宽于意图，非实现缺陷。
- SUGGESTION change 产物基线数字失真：proposal/design 写「gate 侧守卫 39 用例」，实测 master 上 pytest 收集 46（HEAD 新增后 48）——「39」为核对报告历史时点的数字，工作台文档漂移；不影响实现（证据：openspec/changes/fix-test-contract-audit-findings/proposal.md:33、design.md:12,49；实测 46/48）。留后继 worktree 文档收口时顺手勘正，不在本核对轮回改（只读）。
- SUGGESTION 连带观察（既有差异，非本 change 引入）：`summary.json` 实际产出与模板形状均含 `timestamp`（deploy/deploy.sh:215、skills/_shared/templates/test-report.md:27），而 §3.2「必含字段」清单不含该字段（norms/AGENTS-test.md:117）。「必含」为下限语义不构成矛盾；字段口径权威已收敛 §3.2，`timestamp` 缺席可留待后继补录。

## 逐项抽验（Completeness，12/12 已勾任务全过）

| 任务 | 判定 | 关键证据 |
|------|------|---------|
| 1.1 | ✓ | worktree_merge_check.py:399-404 值位扩集（注释锚 §10.1）；单测断言 fail-closed 报行号 |
| 1.2 | ✓ | test_worktree_merge_check.py:334-336 三折叠用例；实跑 pytest 48 passed |
| 2.1 | ✓ | deploy.sh:77-82 同扩集 + 行号 + 同构互指；入口解析器纯内存实跑：折叠态 sys.exit 非零「声明不可解析……第 2/5 行」，合法 fixture exit 0 行为不变 |
| 2.2 | ✓ | deploy.sh:195 注释改述「省略字段，不写 null」与 :216 行为一致 |
| 3.1 | ✓ | gate :53-56 契约注释、:749-750 初始化、:785-790 双豁免写 notes、:795 返回结构；单测 allowed=true + notes 命中 |
| 3.2 | ✓ | 单测激活分支：tu_err 进 reasons、notes==[]，allowed=false |
| 4.1 | ✓ | AGENTS-test.md:117 carrier 入必含清单（唯一权威）；版本 2.7；check_norms 0 errors 0 warnings |
| 4.2 | ✓ | AGENTS-test.md:65 指针自足化；「消费契约见」全仓零残留 |
| 4.3 | ✓ | test-report.md:5 形状示例改口、:42 权威指 §3.2；verification-pipeline.md 本就一致（条件性未触发） |
| 5.1 | ✓ | 归档 design.md:85 Risks 行与决策 3 一致 + 勘误标记含本 change 名；diff 仅动此一行 |
| 5.2 | ✓ | 计划 README :33 与 :4 口径一致（义务 4 份） |
| 6.1 | ✓ | .opencode/skills/_shared/ 三份副本 SHA256 与源逐份一致 |

**决策一致性（D1-D7）**：全部一致——D1 单点判定确在原锚点检查位扩集；D2 notes 不进 allowed 判据（`len(reasons) == 0`）；D3 权威收敛 §3.2、实现面从属指向；D4 §1.3 自足化且声明面指针未动；D5 模板形状示例与 evidence_emit 产出逐字段一致；D6 归档仅改失真句；D7 测试权威在 gate 单测。

**Coherence**：规范（§3.2）↔ 门禁（契约注释 ↔ 返回结构）↔ 入口（注释 ↔ 行为）↔ 模板四面口径一致，无新引入矛盾；6.2 / 6.3 未勾且证据目录不存在，与任务账一致。

## 三态判定与继续依据

- 可复核 CRITICAL 数 = 0 → 按 verify-standards §三 判定（仅带 `<file>:<lines>` 证据的 CRITICAL 停下）**继续闭环**；4 条 SUGGESTION 全部记账于本报告。
- Completeness：12/12 已勾任务有实现证据；6.2 / 6.3 属验证闭环产物，随本轮步骤 7-10 兑现。
