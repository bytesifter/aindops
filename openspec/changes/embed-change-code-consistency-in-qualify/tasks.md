# Tasks

## 1. `references/verify-standards.md`：核对步骤、判定与报告体例

- [x] 1.1 §三 验证闭环流程的步骤序列插入「change↔代码一致性核对」步，位置为**冲突解决之后、推送/部署之前**；验证：§三 序列中该步紧邻冲突解决之后，且明确晚于同步主干、早于部署
- [x] 1.2 §三 写明该步的**入参与三态**：入参 = 前置门禁已判定的 change 列表（宿主逐个喂入，不交互选择）；列表为空判「不适用（无关联 change）」并继续；验证：§三 出现入参来源与「不适用」判定，且与 §二 前置门禁的措辞无冲突
- [x] 1.3 §三 写明**判定规则**：仅引用具体 `<file>:<lines>` 的 CRITICAL 判停，其余 finding（含无位置 CRITICAL / WARNING / SUGGESTION）记账继续；验证：§三 含「按 `<file>:<lines>` 证据判定」的表述，且明确无位置 CRITICAL 不停下
- [x] 1.4 §六 报告体例新增第四份核对报告（文件名、落点 `dev-notes/test-reports/<feature>/`、须含结论字段），并声明其**不作为 `and-admit` G3 输入**；验证：§六 列出该报告且含「不进 G3」声明，三层报告的既有文件名未被改动
- [x] 1.5 档位（`profile`）表新增一行核对项：`delivery` = 按 §1.3 判定；`smoke` = 照跑核对、全部 finding 记账继续；验证：档位表新增行与 §1.3 判定一致，且未新增入参
- [x] 1.6 §七 停止纪律新增停下条件（带位置的 CRITICAL → 停 + 报告 + 不推分支 + 交人消解），并把「其余 finding」「无关联 change」归入记账区；验证：停下区含该条件、记账区含两条，二者不重叠
- [x] 1.7 更新文末元数据（「最后更新」/「版本」+0.1）；验证：两行成对、无重复行、版本号递增

## 2. `SKILL.md`：义务、停止与边界

- [x] 2.1 「需要做的事（义务）」新增条件性义务「change↔代码一致性核对」，措辞与 §三 步骤一致（含入参来源与判定按证据强度）；验证：义务区含该条，且与 `references/verify-standards.md` §三 无措辞冲突
- [x] 2.2 「停止（目标塌）」新增该停下条件；验证：停止区含「带位置的 CRITICAL」一条，且既有四类停下条件未被删改
- [x] 2.3 「反触发」保持指向 `and-admit` / `and-tidy` 不变，不新增入口歧义；验证：反触发区未出现与本核对冲突的归属声明
- [x] 2.4 更新 frontmatter `version`（递增 0.1）；验证：`version` 字段递增且格式与既有一致

## 3. `docs/ops-skills-manual.md`：运行者视角同步

- [x] 3.1 更新 and-qualify 步骤链示意图，在「冲突 → 推送分支」之间插入核对步；验证：链条中该步位置与 §1.1 一致
- [x] 3.2 `### and-qualify（feature 侧）` 小节补核对步的运行者说明（何时跑、停了怎么办、报告去哪）；验证：该节含核对步与「报告不进合并门禁」两点
- [x] 3.3 复核该文件对前置门禁的既有描述未被本 change 改动；验证：`git diff docs/ops-skills-manual.md` 仅含核对步相关行

## 4. 运行期副本同步

- [x] 4.1 同步 `.opencode/skills/and-qualify/` 使之与 `skills/and-qualify/` 一致（仓库根跑 `and update` 或等价同步）；验证：`python3 skills/_shared/tests/check_skill_copy_sync.py` 退出码 0

## 5. 集成验收

- [x] 5.1 运行 `openspec validate embed-change-code-consistency-in-qualify`；验证：无错误
- [x] 5.2 运行 skill 相关确定性检查 `check_base_definition.py` / `check_no_loose_defaults.py` / `check_no_action_verbs.py`；验证：三者退出码均为 0
- [x] 5.3 构造含 **REMOVED 需求且其行为仍在代码中**的样例 change，按 §1.3 判定走查；验证：核对判为「停下」并给出 `<file>:<lines>`，与 spec `Scenario: 带位置的 CRITICAL 停下` 一致
- [x] 5.4 在样例 change 上走查另两态：仅有无位置 finding → 记账继续；change 列表为空 → 「不适用」并继续；验证：两次结论分别与 spec 的 `Scenario: 无位置证据的 finding 记账继续` / `Scenario: 无关联 change 判不适用` 一致
- [x] 5.5 复核本 change 未修改任何 `norms/` 正文；验证：`git diff --stat norms/` 无输出
- [x] 5.6 复核核对报告落点与体例与 spec `Requirement: 一致性核对报告产物` 一致；验证：样例运行后 `dev-notes/test-reports/<feature>/` 下报告存在且含结论字段
