# change↔代码一致性核对报告 —— add-andops-install-registry-and-update-all

- **核对对象**：`add-andops-install-registry-and-update-all`
- **档位（profile）**：delivery
- **标准版本**：1.7
- **分支**：feature/add-andops-install-registry-and-update-all
- **提交**：`59e123b`（核对时 HEAD；报告随后提交）
- **核对时间**：2026-10-18
- **核对方式**：`openspec status` / `openspec instructions apply` / `openspec validate --strict` + 只读代码与测试检索
- **前置门禁**：`_shared/worktree_branch_changes.py` 判 `complete`；`_shared/worktree_merge_check.py --completeness-only` 判 50/50、0 待办
- **结论**：**可复核 CRITICAL 数：0**

> 本报告是 `and-feature-qualify` 步骤 4 的只读核对产物；按标准 §六，G3 测试完整性门禁**不消费**本报告。

## 一、Summary

| Dimension | Status |
|-----------|--------|
| Completeness | 50/50 tasks；19 个 requirement（16 ADDED + 3 MODIFIED）均已定位实现 |
| Correctness | 19/19 requirement 已映射；125 个 scenario 中已核对主要路径，发现 5 组 WARNING（均为实现/测试覆盖偏差，非需求整体缺失） |
| Coherence | 设计决策 D1–D11 与实现结构一致；未发现显著代码模式偏差 |

**核对范围说明**：本 change 的 delta spec 含 125 个 `#### Scenario`，数量较大；本次逐 requirement 检索实现与测试，对高风险路径（登记表、AGENTS 状态机、批量失败隔离、源解析、dry-run）做重点核对，对纯文案/提示类 scenario 以代码路径与既有测试存在性判定。未逐条运行 125 个 scenario。

## 二、Completeness

- 任务：`openspec instructions apply` 显示 `progress.total = 50`、`complete = 50`、`remaining = 0`；`tasks.md` 全部 50 项已勾选。
- 需求：delta spec 解析到 19 个 requirement（16 ADDED + 3 MODIFIED），无 REMOVED / RENAMED。
- 结论：**通过**。

## 三、Correctness

### 3.1 Requirement 映射（摘要）

| Requirement | 实现证据（文件:行） | 判定 |
|-------------|---------------------|------|
| 用户级安装登记表 | `cli/src/installs.ts:47-59`（位置）、`:76-148`（读取/校验/去重）、`:171-231`（锁+原子写）、`:270-300`（upsert）、`:310-332`（touch）、`:349-370`（remove）、`:373-386`（预检） | 已实现 |
| 已安装项目判定 | `cli/src/project.ts:10-29` | 已实现 |
| and update 自动登记 | `cli/src/commands.ts:412-441`（单项目）、`:698-708`（批量） | 已实现 |
| --no-register 语义 | `cli/src/commands.ts:305-318`、`:412`、`:698`；`cli/src/args.ts:51-70` | 已实现 |
| 源解析优先级 | `cli/src/commands.ts:209-234`（单项目）、`:540-544`（批量覆盖） | 已实现 |
| and update --all 批量遍历 | `cli/src/commands.ts:511-618`、`:764-766` | 已实现 |
| 批量计划与一次性确认 | `cli/src/commands.ts:619-669` | 已实现；人类输出有偏差（见 W1） |
| 批量状态、失败隔离与退出码 | `cli/src/commands.ts:671-738`、`:752-762` | 已实现 |
| 批量更新 JSON 输出 | `cli/src/commands.ts:621-635`、`:711-725` | 已实现 |
| and list | `cli/src/commands.ts:770-812` | 已实现 |
| and forget | `cli/src/commands.ts:816-836`；`cli/src/installs.ts:349-370` | 已实现 |
| and update --dry-run | `cli/src/commands.ts:362-375`、`:620-641` | 已实现；缺“将登记”报告（见 W2） |
| AGENTS.md 所有权标记与哈希 | `cli/templates/AGENTS.md.template:1`；`cli/src/agents.ts:7`、`:19-31`、`:104-225`；`cli/src/opencode.ts:266-288` | 已实现 |
| AGENTS.md 更新分类 | `cli/src/agents.ts:104-225`；`cli/src/opencode.ts:667-716` | 已实现 |
| 源仓库脏状态防护 | `cli/src/git.ts:16-42`；`cli/src/commands.ts:323-338`、`:489-509`、`:591-605` | 已实现 |
| 命令面参数校验 | `cli/src/args.ts:32-70`、`:212-235` | 已实现 |
| and update 幂等更新（MODIFIED） | `cli/src/opencode.ts:578-626`（plan）、`:667-789`（apply）、`:445-502`（prune） | 已实现 |
| 部署清单记录（MODIFIED） | `cli/src/opencode.ts:236-288`、`:770-778` | 已实现 |
| 写操作确认门禁（MODIFIED） | `cli/src/opencode.ts:57`、`:393`；`cli/src/commands.ts:392-408`、`:644-669` | 已实现；清理项展示有偏差（见 W3） |

### 3.2 Findings

#### WARNING

**W1 · 批量人类计划未报告每项的源与将执行部署面**
- **判定依据**：`openspec/changes/add-andops-install-registry-and-update-all/specs/andops-cli/spec.md:226` 要求计划报告每项“路径、源、状态与将执行的部署面”；`cli/src/commands.ts:637-639`（`--all --dry-run` 人类输出）与 `:645-646`（`--all` 交互计划）只输出 `status + path`。JSON 路径（`:626-633`、`:656-663`）含 `repoRoot` / `actions`，但默认人类路径不满足。
- **影响**：交互确认前用户看不到每项的源仓库与将写入的部署面，只能看到状态与路径；与单项目 `formatPlanLines`（`cli/src/commands.ts:157-188`）的信息量不一致。
- **建议**：在批量人类计划中为每个可写项补充 `repoRoot` 与 `formatPlanLines(item.plan)`（或至少输出 `actions` 摘要）。

**W2 · `and update --dry-run` 未报告“将登记”**
- **判定依据**：`spec.md:398-401` 明确要求已安装未登记项目的 dry-run 计划报告“将登记”；`cli/src/commands.ts:353-375` 构造 `ProjectResult` 时没有登记意图字段，`actionsOfPlan`（`:124-137`）也没有登记动作，人类 dry-run 仅输出“dry-run：未写入任何内容”（`:372`）。
- **影响**：用户无法从 dry-run 计划得知本次真实执行会自动登记；与 spec 的场景直接冲突。
- **建议**：在单项目与批量计划中增加 `willRegister`（或“将登记：是/否”）并在 dry-run 输出；JSON 可选增加同名字段。

**W3 · 清理确认未列出将删项**
- **判定依据**：`spec.md:588` 要求“清理动作 SHALL 遵守写操作确认门禁（无 `--yes` 时先列出将删项请求确认）”；`cli/src/commands.ts:167` 只输出 `清理：N 项`，`:351` 将该摘要交给确认前输出；`plan.stale` 的具体 `label` 未展示。
- **影响**：用户确认时只知道删除数量，不知道具体文件/目录；不满足“先列出将删项”。
- **建议**：在确认前逐项输出 `plan.stale[].label`（单项目与批量均适用）；如担心输出过长，可先列清单再请求一次确认。

**W4 · 失败路径场景缺自动化覆盖**
- **判定依据**：以下 scenario 在代码中有实现，但 `cli/test/cli.test.mjs` 未找到对应失败注入用例：
  - `spec.md:34`「init 登记失败不回滚部署」→ 实现 `cli/src/commands.ts:268-279`（部署后 upsert 失败返回 1，不回滚）。
  - `spec.md:92`「登记失败不回滚项目更新」→ 实现 `cli/src/commands.ts:412-441`（apply 后 touch/upsert 失败返回 1，不回滚）。
  - `spec.md:277`「登记表写入失败停止后续」→ 实现 `cli/src/commands.ts:698-708`、`:672-679`（置 `registrationFailed`，后续可写/unchanged 项标 skipped）。
  - `spec.md:311`「致命错误 JSON」→ 实现 `cli/src/index.ts:27`、`cli/src/commands.ts:63`；未测试 `update --all` 遇损坏登记表时的 JSON 致命错误。
  - `spec.md:389`「forget 遇损坏登记表」→ 实现 `cli/src/commands.ts:816-836`；未测试。
- **影响**：这些是“已更新但未记账”“半途停止”“错误输出不可解析”的高风险路径，当前仅靠代码审阅，缺少回归锁。
- **建议**：补充失败注入测试（不可写 `ANDOPS_HOME`、损坏 `installs.json`、模拟 touch 抛错），断言退出码、项目文件保留与后续项状态。

**W5 · dry-run 场景覆盖不完整**
- **判定依据**：
  - `spec.md:408-411`「dry-run 零登记写入」：`cli/src/commands.ts:620-641` 在 dry-run 下不预检、不 touch，但现有测试只覆盖单项目 dry-run（`cli/test/cli.test.mjs:131-147`），未覆盖 `--all --dry-run` 不创建 `ANDOPS_HOME`。
  - `spec.md:413-416`「dry-run 不确认」：代码路径无 `confirm`，但 `--all --dry-run` 未单独断言。
  - `spec.md:418-421`「dry-run 与真实执行一致」：现有测试分别覆盖 dry-run 零写入与真实 update，未对同一 fixture 比较 dry-run `actions` 与真实执行 `actions`。
- **影响**：dry-run 是自动化入口，缺少“计划=执行”的回归锁；当前实现看起来一致，但未被测试固定。
- **建议**：增加 `--all --dry-run --json` 的 home 不存在断言，以及同一状态下 dry-run 与真实执行 `actions` 集合比较。

#### SUGGESTION

无。

## 四、Coherence

- **Design Adherence**：D1 登记表位置/锁/原子写/损坏不重建、D2 命令面与 worktree、D3 四状态与 `--no-register`、D4 源优先级与重钉、D5 plan/apply 与一次确认、D6 AGENTS 状态机与哈希规则、D7 批量顺序/失败隔离、D8 脏源防护、D9 输出与退出码、D10 测试策略均能在代码与测试中找到对应实现。
- **Code Pattern Consistency**：新增 `args.ts` / `installs.ts` / `agents.ts` / `project.ts` / `git.ts` / `paths.ts` / `version.ts` / `commands.ts` 与既有 `opencode.ts` 分层一致；未发现显著命名、目录或风格偏差。
- **已知偏差**：W1（批量人类计划信息量）同时是 D5/D7“计划展示”与 D9“人类输出”之间的实现偏差；W3 是确认门禁展示偏差。两者均已记账，不构成目标塌。

## 五、Final Assessment

**可复核 CRITICAL 数：0**。

No critical issues. 5 warning(s) to consider. Ready for archive (with noted improvements).

**最后更新**：2026-10-18 ｜ **版本**：1.0
