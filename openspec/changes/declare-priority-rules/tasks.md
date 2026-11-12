# Tasks

> 四段按依赖排列：判据正文先立（正文与数值分离）→ 数值进默认值 → 两处加载入口 → 校准与静态自检。本轮不碰 skill、门禁、需求模板与台账既有行。

## 1. 判据正文（`norms/AGENTS-priority.md`）

- [x] 1.1 建 `norms/AGENTS-priority.md` 骨架：定位（对内工作项排序判据，不参与门禁）、适用范围（迭代需求 `R-x` 与问题台账 `F-xx`；[禁止] 用于审计发现分级）、**单源分发前提声明**（随规范体系单源分发，前提是目标机保留 andops 源仓检出；源仓被删/移动则指针失效），元数据（最后更新 / 版本），并补「相关文件」「参考规范」两行；验证：`python skills/_shared/tests/check_norms.py .` errors 0，且文件含「最后更新」「版本」两字段
- [x] 1.2 写「可执行块」四步（照抄即用）：五维权重（30/25/20/15/10）、每维 0–5 标签表（含证据锚）、`总分 = Σ(权重×标签/5)`、两条保底（D1=5 → ≥65；D3=5 → ≥60）、分带（≥68 / 50–67 / <50）、行内记法 `72 [5,5,3,4,2]`、排批次协议「按总分降序取前 N」；验证：四步在文档内连号出现且每步不超过 3 行，权重与 `agents-defaults.yaml` 的 `priority.weights` 逐项相等
- [x] 1.3 写双对象语义表与四条纪律：问题侧 `P0=阻断且无在途（该新开工）`、需求侧 `P0=本次必达`，执行统一走「取前 N」；纪律 = 标签带证据 / 只改当前行 / [禁止] 跨条目比较式打分 / 分数只答「多该做」而在途看状态字段；验证：表中两对象各一行且纪律条数 = 4（`grep -c` 命中）
- [x] 1.4 写 AI-native 弃用清单与局限：弃用「代码行数 / 人天 / 工时估算」作成本，注明理由所引事实（一次提交 418 行 `a2329bb4`；一轮验证约 12 分钟）；局限写明标签主观、无 checker 阶段的替代校验（登记时复核上一行记法）、权重半年校准；并写**判据不可达时的降级**（feature 侧只登记不定级、由 master 侧在源仓可达环境定级）；验证：`check_norms.py .` errors 0，且弃用清单三项齐全、替代校验 / 校准周期 / 降级各一句

## 2. 数值进默认值（`norms/agents-defaults.yaml`）

- [x] 2.1 增 `priority:` 段：`weights`（五维）、`floors`（两条保底）、`bands`（p0/p1 切线）、`pick_n`（问题侧默认 3）；标签分 0–5 属判据结构留在正文，正文其余数值只引用不写死；验证：`python skills/_shared/tests/check_norms.py .` errors 0，且读取该段后五个权重之和 = 100
- [x] 2.2 正文与数值一致性自检：`norms/AGENTS-priority.md` 中出现的权重、分带切线、默认 N 与该段逐一相等（逐项 grep 比对，不一致即改正文为引用式）；验证：比对脚本输出 0 处不一致（或人工逐项核对的记录入本迭代 test-reports）

## 3. 加载入口

- [x] 3.1 根 `AGENTS.md` §二 触发层加一行：`./norms/AGENTS-priority.md`｜触发条件「登记问题 / 定级需求 / 排批次时加载」；[禁止] 复制判据正文（§六.7 主题单一权威）；验证：`check_norms.py .` errors 0，`python skills/_shared/tests/check_skill_contracts.py .` 0 命中，且 §二 表格列数与该层其他行一致
- [x] 3.2 `dev-notes/issues.md` 头部加一行指针（「优先级判据见 `norms/AGENTS-priority.md`」），台账其余规则与数据不动；验证：`python skills/_shared/tests/check_issue_ledger.py .` rc=0，且 `git diff` 仅新增 1 行

## 4. 校准与自检

- [x] 4.1 校准表落地并抽查复算：`design.md` 的 24 条问题 + 5 条需求打分表，按正文标签表与公式复算 5 条抽样（建议 `F-22` / `F-21` / `F-28` / `F-32` / `R-3`），总分与分带必须与表中一致；验证：5 条复算结果与 design.md 表逐字相同，偏差记入本迭代验证报告
- [x] 4.2 静态自检：`python skills/_shared/tests/check_norms.py .` errors 0、`python skills/_shared/tests/check_skill_contracts.py .` 0 命中、`python -m pytest skills/_shared/tests -q` 全绿；验证：三条命令退出码均为 0，输出留痕本迭代 `test-reports/`

## Workflow follow-up

- 准出：`and-feature-qualify` 在本 worktree 按 `delivery` 三层取证并推送分支。
- 准入：`and-feature-admit` 合并、归档本 change；实施发现（若有）按单写者规则写验证报告「待登记清单」，不改台账。
- 后续 change（不在本 change 范围）：四处 skill 标准（`and-feature-qualify/references/verify-standards.md`、`and-feature-admit/references/integration-standards.md`、`and-env-tidy/references/governance-standards.md`、`and-feature-discard/references/discard-standards.md`）各加一行指针；`check_issue_ledger.py` 补四条机械断言（P0 ⇒ 待修 / 已派发 ⇒ change 存在 / P0 与 P1 行须含量化锚 / 已归档 change 的派发行须收口）；台账既有行按新记法重算。
