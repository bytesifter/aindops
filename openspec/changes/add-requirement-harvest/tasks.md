# Tasks

## 1. 新 skill 骨架与单 mode

- [x] 1.1 新建 `skills/and-requirement-harvest/SKILL.md`：frontmatter（`name` / `version: 0.1.0` / `description` 含反触发 / `metadata.requires.bins: [python]`）；执行入口 = 项目根（只读）；模式表一行 `harvest`（能力 / 知识 / observe→assess / — / — / report）；验证：`check_skill_contracts.py` rc=0，mode 表含 `harvest`
- [x] 1.2 在 SKILL.md 写目的 / 输出 / 红线：五轮作为**推荐方法**（可合并 / 调整），义务是 D/F 候选 + 覆盖矩阵 + 证据 + 只读；验证：文件含五轮名与 `dev-notes/analysis/` 落点，`check_skill_contracts.py` rc=0
- [x] 1.3 加 `description` 的“是什么 / 输入 / 输出 / 反触发”：明确“只采 D/F 候选、不改 docs、不写台账、不替代 5 审计”；验证：`grep -c "D/F\|不改 docs\|不写台账\|and-design-audit"` 命中

## 2. 五轮采集标准

- [x] 2.1 新建 `skills/and-requirement-harvest/references/harvest-standards.md`：范围（charter / architecture / technical / contracts）、五轮（真实度 / 意图 / 现实 / 台账 / 变更映射）、每轮输入 / 动作 / 输出、证据要求（`<file>:<line>`）、不发明 / 不评分 / 不写台账；验证：`check_contracts.py` rc=0，文件含五轮与证据要求
- [x] 2.2 在标准里写“docs 是投影，不是事实”：真实度 pass 必须先跑；每条 D/F 必带 norms / code / 台账证据；docs 过期（如 getting-started 1.0、README 状态）只记 F，不直接变需求；验证：文件含“投影 / 真实度 / 证据”三关键词
- [x] 2.3 在标准里写“消费既有审计报告”的边界：有 `and-design-audit` / `and-norm-audit` / `and-implementation-audit` 报告则读；不调用其他 skill（保持 capability）；验证：文件含“消费 / 不调用”句

## 3. 报告结构示例

- [x] 3.1 新建 `skills/and-requirement-harvest/references/harvest-report.md`：结论 / 真实度 / 能力清单 / 现实差距 / 台账候选 / 变更覆盖矩阵 / 附录；不新增 `_shared/templates/reports/` 类型；验证：文件含七节，`check_docs.py` rc=0
- [x] 3.2 在报告示例里写“D/F 候选表”固定列：`候选 / 类型（D/F）/ 证据 / 现状 / 建议去向 / 台账状态`；验证：表头与台账列一致，`check_issue_ledger` / `check_demand_backlog` schema 不被误改

## 4. docs、计数与 D-06 记录

- [x] 4.1 改 `docs/reference/mode-matrix.md`：加 `and-requirement-harvest | harvest | 能力 | 知识 | —`；验证：`check_docs.py` rc=0，行存在
- [x] 4.2 只读核对：`norms/AGENTS-skill.md` 不再维护 skill 级计数 / 归类清单（W7 已收口）；本 change 不编辑它；验证：`git diff -- norms/AGENTS-skill.md` 为空
- [x] 4.3 在 `proposal.md` / `design.md` 固定 D-06 候选：证据（16/27、10/3/2/1、machine-manage 5）、选项（全拆 ≈27 / 子对象拆 ≈17 / mode 预算例外）、与 2.x D3 冲突、去向（master 侧 `and-workitem-ledger`）；验证：两文件含 D-06 与三选项，登记去向可读
- [x] 4.4 只读校验：本 feature worktree 未改 `dev-notes/backlog.md`；D-06 只作为待登记项；验证：`git diff --name-only -- dev-notes/backlog.md` 为空
- [x] 4.5（可选）在 `docs/user-guide/operator.md` 的规划段落加一句“需求采集走 `and-requirement-harvest`”；验证：`check_docs.py` rc=0

## 5. 检查器与测试

- [x] 5.1 运行 W7 已有的 `check_skill_contracts.py` 覆盖新 skill 的 mode 表（能力无终态 / 无门 / line=知识 / path=observe→assess / contracts=report）；不编辑 checker；验证：全仓 17 skill rc=0
- [x] 5.2 `check_docs.py` 检查 mode-matrix 新行与 docs 链接；验证：rc=0
- [x] 5.3 用一份样例 docs / 台账做只读演练：五轮报告能产出 D/F 候选且不改任何源文件；验证：演练报告留痕，`git status` 只含新 skill / docs / change 文件

## 6. 集成与收口

- [x] 6.1 跑 `check_skill_contracts.py` / `check_docs.py` / `check_norms.py` / `check_contracts.py`：全部 rc=0；验证：四条命令 rc=0
- [x] 6.2 同步运行期副本 `local_copy_sync.py` 后 `check_skill_copy_sync.py` rc=0；验证：副本一致
- [x] 6.3 本 change 的 A/B 两工作核对：A = 新 skill 齐备；B = D-06 证据与去向已在 proposal / design 固定；验证：两文件与 skill 目录存在，B 未写 backlog

## Workflow follow-up

- **B 的台账登记**：本 change 合并后，在 master worktree 用 `and-workitem-ledger` 的 `register` + `grade` 把 D-06 写入 `dev-notes/backlog.md`（编号、评分、优先级、去向）；本 feature worktree 不改台账。
- 本 change 使用独立迭代 `dev-notes/feature/2026.11.15-add-requirement-harvest/`；不再与 W1-W5 共享迭代。
- 归档前 `openspec validate` 通过；`skip_specs: true`，不创建 specs。
