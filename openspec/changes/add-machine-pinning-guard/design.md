# Design

## Context

现状三块（动机见 proposal.md「Why」）：

- `norms/AGENTS-deploy.md` §九 已定义机器指针机制（`machines/active` → 消费方选目标机），但对其**消费面**（change 工件如何表述机器）零约束；
- `skills/_shared/worktree_merge_check.py` 已有 advisory 通道先例——机器指针降级 note 并入 notes、fail-open 非阻断（`_machine_pointer`，L1184 设计注记）；
- 准入准出的语义判定已有专职能力 `and-feature-assess`（消费机械事实 + gate-rubric 语义判据），merge_check 的职责边界是「出机械事实」而非「下语义结论」；
- 跨体系引用白名单（`openspec/config.yaml` context）：skills → norms 指针消费、[禁止] 复述规范正文。

myagent 现场锚点：分支上现存 4 处「历史事实 + 日期」表述（如「本轮记录：101 @ 2026-11-13」「目标机实测（101，2026-11-13）」）——它们是**合规形态**，任何检测规则不得将其报为违规。

## Goals / Non-Goals

**Goals:**

- 指针翻动不再使机器无关的在途 change 退化为过期指令（规范层立法 + 工具层信号 + 门禁层自查三通道）；
- 机械信号可复核：merge_check 报告机器取值疑似硬编码条目，判定留给人 / assess；
- 验证报告留当轮机器名快照，admit 复判可追溯。

**Non-Goals:**

- 不改机器指针机制本身（指针文件、消费方式、`machines/<machine>.env` 全不动）；
- 不做阻断（fail-open，advisory）；
- 不迁移目标项目存量 change 措辞（使用方行为）；
- 不处理 `machines/active` 文件格式（注释 vs 单行）——另立 change `align-machine-active-format`。

## Decisions

### D1 三态判定口径入 §九，禁「指定」非禁「提及」

规范措辞为「[禁止] 将具体机器名写成**未来动作**的参数」，而非「[禁止] change 工件出现机器名」。三态：未来动作写机制 / 历史事实保留名 + 日期 / 指针主题 change 豁免。

- 备选一：只改 skill 示例措辞——已核实 `skills/and-feature-qualify` 无「目标机 \<名>」示例（grep 零命中），无靶子；且 skill 随包标准不能承载跨项目规则（AGENTS.md §六.8 Q1）。
- 备选二：只做机械检查不改规范——治标，下游无判定口径可依，改写结果仍可能失真。

### D2 机械出信号、语义判定交 and-feature-assess

纯正则判「合规与否」不可行：判不了时态（提案原案的「同行关键词」规则既漏报改写前的「在 101 上探可达性」（无关键词），又误报现存 4 处合规历史事实）。因此：

- merge_check 只出**原始信号**：扫描携带 change 的 `proposal.md` / `design.md` / `tasks.md`，命中「行内机器式数字（`\b[12]\d\d\b`）∧ 行内含机器关键词（目标机 / 机器 / host / 部署机）」记为条目；行内带日期锚（`\d{4}-\d{2}-\d{2}`）的条目标注 `dated`（历史事实形态，供语义层从宽）；「机器式数字 + 机器关键词同行出现」本身即条目。
- 白名单豁免：change 名含 `machine` / `rebind` / `repoint`（指针主题），或文件路径在 `dev-notes/` 下（迭代快照层）。
- 合规结论（该条目是违规的将来时指令，还是合规的历史事实）由 and-feature-assess 按 gate-rubric 语义判定，merge_check 不下结论。

### D3 advisory 走 reasons / notes 通道，fail-open

与机器指针降级 note 同构：字段 / 条目进报告但不参与 `allowed` 判定、不新增阻断。理由：误报不可避免（数字语义多样，如「150 个 Job」），阻断代价大于收益；且本 change 立法初期需要观察误报率再收紧。

### D4 随包标准只写 skill 私有行为，判定口径指针消费 §九

`and-feature-qualify` 的改动限定为：① 前置门禁自查**动作**（调 merge_check 信号 / 自扫工件，命中提示改写、非阻断、指针主题豁免）；② 验证报告「环境」小节记录**动作**（当轮 `machines/active` 解析值 + 解析时间）。三态口径本身不进 verify-standards（跨体系引用白名单 [禁止] 复述规范正文），只留 `./norms/AGENTS-deploy.md` §九 指针。

### D5 验收负例锚定 myagent 现状

用 myagent 分支现存 4 处「历史事实 + 日期」表述作为**不被误报**的验收负例（dated 条目语义层从宽、不提示改写）；用 myagent 归档前的旧措辞（「目标机 = 101」式）作为**应报条目**的正例。避免自造玩具样例脱离真实分布。

## Risks / Trade-offs

- [机器式数字误报（数字另有语义，如行内「150 个 Job」）] → advisory 非阻断 + `dated`/白名单收窄 + 误报率经 assess 侧观察后再决定是否收紧规则。
- [下游 agent 仍照习惯写死机器名] → 双通道兜底：norms 立法（生成时约束）+ qualify 门禁自查（收口时拦截提示）。
- [新字段被下游消费方忽略（assess / admit 未透出）] → 本次落实 qualify 侧透出；assess / admit 的透出适配列为 tasks 低优先级项，字段本身 fail-open 不阻塞旧消费方。
- [`dated` 锚被滥用（往违规行贴日期绕过语义判定）] → 语义判定权在 assess / 人，机械层不做信任假设；gate-rubric 复核时可核日期真实性。

## Migration Plan

随包文件经 `and update` 分发到目标项目；norms 随仓库同步。回滚 = revert 本 change 提交（字段与条文一并消失，无持久状态）。无数据迁移。

## Open Questions

（无。）
