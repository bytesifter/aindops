# Tasks

> 文档影响分析（`./norms/AGENTS-docs.md` §三）：本 change 的文档落点即任务 1.1（norms 立法）与 2.3（随包标准）；`docs/` 无涉及，豁免其余文档任务。上游引用完整性：本 change 上游为 `./norms/AGENTS-deploy.md` §九（机制权威）与 `AGENTS.md` §六.8（准入三问），已在 proposal / design 中逐条对齐，无更高层设计文档缺层。

## 1. 规范立法（§九 三态判定口径）

- [x] 1.1 在 `norms/AGENTS-deploy.md` §九 新增「change 工件机器取值」三态判定口径（未来动作 [必须] 写机制 / 历史事实 [必须] 带日期 / 指针主题 change 豁免，[禁止] 将机器名写成未来动作参数），模态用方括号，并更新文件尾「最后更新 / 版本」（4.8）。验证：`python skills/_shared/tests/check_norms.py` 对本仓运行无新增违规（errors=0）；新条文带 §九 内锚可被指针引用。

## 2. 机械信号与随包标准

- [x] 2.1 先在 `skills/_shared/tests/test_worktree_merge_check.py` 编写 `machine_pinning` 用例（先于实现）：① 机器式数字 + 机器关键词同行 → 报条目；② 行内含日期锚 → 条目标 `dated`；③ change 名含 `machine` / `rebind` / `repoint` 或工件在 `dev-notes/` 下 → 白名单不报；④ 纯机制表述（「目标机取声明面 active」）不报；⑤ 字段 fail-open，不改 `allowed`。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -k machine_pinning`（实现前应红：4 failed 全为 KeyError——字段未实现，红灯确认）。
- [x] 2.2 在 `skills/_shared/worktree_merge_check.py` 实现 `machine_pinning` advisory（信号规则 + `dated` 标注 + 白名单 + reasons / notes 通道，语义判定留 and-feature-assess），使 2.1 用例全绿且存量用例无回归。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py` 全量 109 passed（模块 docstring「输出」段已补 machine_pinning 契约，正则描述改文字形态消除 SyntaxWarning）。
- [x] 2.3 更新 `skills/and-feature-qualify/SKILL.md` 与 `references/verify-standards.md`：前置门禁自查项「change 工件机器名硬编码检查」（命中提示改写、非阻断、指针主题豁免）+ 验证报告「环境」小节 [必须] 记当轮 `machines/active` 解析值；三态口径 [禁止] 复述，仅留 `./norms/AGENTS-deploy.md` §九 指针。验证：`python skills/_shared/tests/check_skill_contracts.py` 通过（0 命中），且 verify-standards 内无三态口径复述文本（仅指针消费；报告结构落模板 `qualify-report.md` 门禁判定表「环境快照 / 机器名硬编码自查」两行，版本 2.8）。
- [x] 2.4 评估 `skills/and-feature-assess` 与 `skills/and-feature-admit` 的报告消费点，补 `machine_pinning` 字段透出义务或在对应 references 记录豁免声明。验证：所改文件通过 `check_skill_contracts.py`（0 命中）。落地：assess.py 机械映射条目 → `warning`（不入 disposition 闭集，fail-open）+ 新建 `tests/test_assess.py` 3 用例全绿；assessment-standards §三 读取清单 + §四 新增 `machine_pinning_judgment` 语义项（dated → pass 从宽 / 未 dated 指令式 → warning / 空 → 不产 finding，0.2.0）；admit integration-standards 补收口报告转录义务（3.0）。assess 冒烟：本仓在途 change `machine_pinning` 0 warning（两新 change 名含 machine 豁免），disposition 不受影响。

## 3. 验收（真实分布锚定）

- [x] 3.1 以 myagent 检出文本为夹具验证双向：现存 4 处「历史事实 + 日期」表述（`add-test-async-handles/design.md:83`、`tasks.md:4`、`tasks.md:41`、`close-qualify-gaps/tasks.md:16`）产出 `dated` 条目且语义层不提示改写（实测：2 条 dated=true + 2 条「101 轮」轮次指称 dated=false 交语义层）；「目标机 = 101」式旧措辞样例产出普通条目（实测命中，且提案原话漏报例「在 101 上探可达性」机械不越权不产条目）。验证：对两份夹具运行 merge_check，输出与 design D5 一致（输出全文记入 `verification-machine-pinning.md`）。

## Workflow follow-up

- 准出收口走 and-feature-qualify，master 准入合并归档走 and-feature-admit。
- 归档后确认 myagent 侧 `and update` 分发新随包标准（使用方节奏，非本 change 任务）。
