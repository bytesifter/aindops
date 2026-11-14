# Proposal

## Why

机器取值是**运行时输入**——真值 = 机器声明面指针 `<宿主目录>/machines/active`（权威：`./norms/AGENTS-deploy.md` §九），但 §九 只定义了指针机制，未约束 change 工件的措辞。下游 agent 照「目标机 \<主机名>」的措辞习惯，把具体机器名写成**未来动作的参数**（myagent `feature/dissolve-toolplatform` 在途 change 现网发生）。指针一翻（myagent master 已执行 `4b58c9e` 翻至 115），在途 change 全部退化为过期指令；人工改写又污染已完成任务的描述语义，准出复判易误读「上轮证据可复用」。

## What Changes

- `norms/AGENTS-deploy.md` §九 新增「change 工件机器取值」三态判定口径：
  - **未来动作**：[必须] 写机制（「目标机取声明面 active」），[禁止] 将具体机器名写成未来动作的参数；
  - **历史事实**：[必须] 保留机器名并附日期（如「2026-11-13 在 101 上实测」）；
  - **指针主题 change**（change 主题即机器指针迁移，如 `rebind-machine-115`）：豁免——机器名是其主题本身。
- `skills/_shared/worktree_merge_check.py` 新增 advisory 字段 `machine_pinning`：机械层只出**信号**（扫描携带 change 的 proposal / design / tasks，命中行内机器式数字 + 机器关键词即记条目），**语义合规判定交 and-feature-assess**（gate-rubric）；fail-open 走 reasons / notes 通道，不新增阻断。
- `skills/and-feature-qualify` 两处随包标准更新（判定口径一律指针消费 §九，[禁止] 复述）：
  - 前置门禁新增自查项「change 工件机器名硬编码检查」：命中即提示改写为机制表述，非阻断（change 主题即指针迁移时豁免）；
  - 验证报告「环境」小节 [必须] 记当轮解析所得机器名（快照留痕，供 admit 复判）。

## Capabilities

### New Capabilities

（无——本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 为规范条文 + 共享工具 + 随包标准的纯文档与工具变更，无 spec 级行为变化；`.openspec.yaml` 已设 `skip_specs: true`。）

### Modified Capabilities

（无，理由同上。）

## Impact

- `norms/AGENTS-deploy.md`：§九 增三态判定口径条文（§六.8 Q1 跨项目通用收 norms；Q2 违反代价中等 → 机械检查 + 门禁自查承接）。
- `skills/_shared/worktree_merge_check.py` + `skills/_shared/tests/test_worktree_merge_check.py`：新字段 + 配套测试（正例：机制表述不报；负例：机器式数字 + 关键词报条目；豁免：日期锚行与指针主题 change 名）。
- `skills/and-feature-qualify/SKILL.md` + `references/verify-standards.md`：门禁自查项 + 报告环境快照字段；随包更新后经 `and update` 分发。
- 下游消费者（and-feature-assess / and-feature-admit / and-feature-qualify）需透出 `machine_pinning` 字段。
- myagent 等目标项目存量 change 的措辞迁移是使用方行为，不在本 change 任务内；本 change 验收以 myagent 现存 4 处「历史事实 + 日期」表述作为**不被误报**的负例锚点。
